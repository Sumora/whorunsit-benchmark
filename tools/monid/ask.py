"""Monid has no single people search, so a user chains three calls and stops at the first that names somebody: fuseai, anyapi, fuseai with a second list of titles.
It lets few questions through at a time: we wait as long as it says, and that waiting does not count. `own_seconds` is Monid's own clock. tools/pick.py takes one person out of the rows."""
import json, os, sys, time, urllib.request, urllib.error
from datetime import datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from adapter import serve
from pick import TITLES, SECOND, pick
STOP = float(os.environ.get("MONID_STOP_AT", "0.15"))
SHORT = ", ".join(t for t in TITLES if t not in ("Chief Executive Officer", "Co-Founder", "Director General", "Toimitusjohtaja", "Algemeen directeur", "Zaakvoerder", "Verkställande direktör", "Daglig leder", "Titolare"))      # this one takes 255 letters


def call(path, body=None):
    asked = urllib.request.Request("https://api.monid.ai" + path, body and json.dumps(body).encode(), {"Content-Type": "application/json", "User-Agent": "bench/1.0", "Authorization": "Bearer " + os.environ["MONID_KEY"]})
    while True:
        try:
            with urllib.request.urlopen(asked, timeout=90) as said: return json.load(said)
        except urllib.error.HTTPError as error:
            if error.code != 429: raise
            time.sleep(float(error.headers.get("retry-after") or error.headers.get("ratelimit-reset") or 30) + 1)


def one(provider, endpoint, body, bill):
    said = call("/v1/run", {"provider": provider, "endpoint": endpoint, "input": body})
    while said.get("status") in ("RUNNING", "READY", "PENDING", "QUEUED"):
        time.sleep(4); said = call("/v1/runs/" + said["runId"])
    if said.get("outcome") != "SUCCEEDED": raise RuntimeError(f"Monid says: {said.get('status')} {said.get('outcome')}")
    clock = lambda key: datetime.fromisoformat(said[key].replace("Z", "+00:00"))
    bill["usd"] += (said.get("cost") or {}).get("value") or 0; bill["own_seconds"] += (clock("completedAt") - clock("createdAt")).total_seconds()
    return said.get("output") or {}


def ask(question, website):
    if call("/v1/wallet/balance")["balance"]["value"] < STOP: return {"stop": "the credit is used up"}
    bill = dict(usd=0.0, own_seconds=0.0)
    fuse = lambda wish: [dict(name=p.get("full_name"), title=p.get("job_title"), company=p.get("job_company_name"), domain=p.get("job_company_website")) for p in one("fuseai", "/people/search", {"filters": {"job_company_website": [website], **wish}, "size": 5}, bill).get("profiles") or []]
    quick = lambda: [dict(name=f"{p.get('firstName') or ''} {p.get('lastName') or ''}".strip(), title=p.get("title"), company=p.get("companyName"), domain=p.get("companyDomain")) for p in (one("anyapi", "/people_search.quickenrich_company", {"companyDomain": website, "title": SHORT}, bill).get("data") or {}).get("people") or []]
    for step in (lambda: fuse({"keywords": TITLES, "excludedKeywords": ["vice president", "assistant to"]}), quick, lambda: fuse({"job_title": SECOND})):
        if found := pick(step(), website): return dict(name=found["name"], job=found["title"], source="", **bill)
    return bill


serve(ask)
