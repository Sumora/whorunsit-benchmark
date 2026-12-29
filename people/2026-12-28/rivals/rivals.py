"""One question per company to one service. Writes only: name, title, employer, employer's website, provider, cost, seconds. No contact data, no profile addresses.
   python3 rivals.py treg|monid companies.csv out.jsonl"""
import csv, json, os, sys, time
from api import http, treg, monid
from pick import TITLES, SECOND, pick
STOP = {"treg": 0.02, "monid": 0.15}        # dollars left at which we stop, so that no call can end in a debt
SHORT = ", ".join(t for t in TITLES if t not in ("Chief Executive Officer", "Co-Founder", "Director General", "Toimitusjohtaja", "Algemeen directeur", "Zaakvoerder", "Verkställande direktör", "Daglig leder", "Titolare"))       # this endpoint takes 255 letters
assert len(SHORT) <= 255
TECH = lambda s: s == 0 or s in (408, 409, 425, 429) or s >= 500
def usd_left(who):
    return treg("GET", "/billing")[2]["balance_micro"] / 1e6 if who == "treg" else monid("/v1/wallet/balance")[2]["balance"]["value"]
def retry(call):
    """At most two more tries, only after a technical error."""
    for n, wait in enumerate((0, 5, 20)):
        time.sleep(wait); x = call()
        if not x.pop("technical"): break
    return dict(x, tries=n + 1)
def ask_treg(site, titles):
    s, h, d, sec = treg("POST", "/call/treg.people.search:flash", {"company_domain": site, "title": titles, "limit": 5}, {"X-Treg-Route-Max-Cost": "0.06", "X-Treg-Route-Strict-Filters": "1", "X-Treg-Route-Exclude": "leadmagic"})
    people = ((d.get("output") or {}).get("people") or []) if isinstance(d, dict) else []
    g = d.get("_treg") or {}
    return dict(step="people.search:flash", status=s, usd=int(h.get("x-treg-cost-micro") or 0) / 1e6, provider=h.get("x-treg-served-by"), tried=[(t.get("provider"), t.get("outcome")) for t in g.get("tried") or [] if isinstance(t, dict)],
                rows=[dict(name=p.get("name"), title=p.get("title"), company=p.get("company"), domain=p.get("company_domain")) for p in people], error=None if s == 200 else str(d.get("detail") or d)[:200], technical=TECH(s) or bool(g.get("incomplete")))
def ask_monid(provider, endpoint, body, rows):
    s, h, d, sec = monid("/v1/run", {"provider": provider, "endpoint": endpoint, "input": body})
    for _ in range(60):
        if d.get("status") not in ("RUNNING", "READY", "PENDING", "QUEUED"): break
        time.sleep(1); s, h, d, sec = monid("/v1/runs/" + d["runId"])
    up = (d.get("providerResponse") or {}).get("httpStatus") or s
    bad = d.get("outcome") != "SUCCEEDED"
    return dict(step=provider + endpoint, status=up, usd=(d.get("cost") or {}).get("value") or 0, provider=provider, rows=rows(d.get("output") or {}) if not bad else [],
                error=str((d.get("providerResponse") or {}).get("error") or d.get("message") or d.get("status"))[:200] if bad else None, technical=bad and (TECH(up) or d.get("status") in ("FAILED", "TIMED_OUT")))
fuse = lambda site, f: lambda: ask_monid("fuseai", "/people/search", {"filters": {"job_company_website": [site], **f}, "size": 5},
    lambda o: [dict(name=p.get("full_name"), title=p.get("job_title"), company=p.get("job_company_name"), domain=p.get("job_company_website")) for p in o.get("profiles") or []])
quick = lambda site: lambda: ask_monid("anyapi", "/people_search.quickenrich_company", {"companyDomain": site, "title": SHORT},
    lambda o: [dict(name=f"{p.get('firstName') or ''} {p.get('lastName') or ''}".strip(), title=p.get("title"), company=p.get("companyName"), domain=p.get("companyDomain")) for p in (o.get("data") or {}).get("people") or []])
def steps(who, site):
    if who == "treg": return [lambda: ask_treg(site, TITLES), lambda: ask_treg(site, SECOND)]
    return [fuse(site, {"keywords": TITLES, "excludedKeywords": ["vice president", "assistant to"]}), quick(site), fuse(site, {"job_title": SECOND})]
def one(who, site):
    began, used, got = time.monotonic(), [], None
    for call in steps(who, site):
        x = retry(call); used.append(x); got = pick(x["rows"], site)
        if got: break
    return dict(system=who, website=site, name=got and got["name"], title=got and got["title"], tier=got and got["tier"], provider=got and used[-1]["provider"], usd=round(sum(x["usd"] for x in used), 6), sec=round(time.monotonic() - began, 2),
                failed=any(x["error"] for x in used), steps=used, at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
if __name__ == "__main__":
    who, table, path = sys.argv[1:]
    done = {json.loads(l)["website"] for l in open(path)} if os.path.exists(path) else set()
    print(who, "left at the start", usd_left(who))
    with open(path, "a") as out:
        for r in csv.DictReader(open(table)):
            if r["website"] in done: continue
            left = usd_left(who)
            if left < STOP[who]: print("STOP: credit", left, "at", r["website"]); break
            x = one(who, r["website"]); out.write(json.dumps(x, ensure_ascii=False) + "\n"); out.flush()
            if "-v" in os.environ.get("V", ""): print(x["website"], x["name"], "|", x["title"], x["tier"], x["provider"], x["usd"], x["sec"], [(s["step"][-22:], len(s["rows"]), s["usd"], s["error"]) for s in x["steps"]])
    print(who, "left at the end", usd_left(who))
