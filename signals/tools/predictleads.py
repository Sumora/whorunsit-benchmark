"""PredictLeads (predictleads.com, API v3): the specialist for this question. NOT RUN: needs a free account (500 credits; this takes 3 for a company).
Set-up: news events found in the window, financing events first seen in the window, and the number of job openings found in the window. It gives events, so no picker.
Its terms: "You may still quote statistics or a few data points in public content [...] if you name PredictLeads as the source"; counts are "Derived Data"."""
import json, os
import common as c

API = "https://predictleads.com/api/v3/companies"
KIND = [("fund", "funding"), ("financ", "funding"), ("invest", "funding"), ("acqui", "acquisition"), ("merg", "acquisition"), ("sells_assets", "acquisition"), ("launch", "launch"), ("releas", "launch"), ("client", "customer"), ("customer", "customer"), ("contract", "customer"), ("partner", "partnership"), ("integrat", "partnership"),
        ("hires", "leadership"), ("promot", "leadership"), ("leaves", "leadership"), ("retire", "leadership"), ("expand", "expansion"), ("open", "expansion"), ("facilit", "expansion"), ("headcount", "hiring"), ("award", "award"), ("recogn", "award"), ("lawsuit", "trouble"), ("sues", "trouble"), ("issues_with", "trouble"), ("layoff", "trouble"), ("decreas", "trouble")]
def get(path):
    s, raw, _ = c.http(f"{API}/{path}", None, {"X-Api-Key": os.environ["PREDICTLEADS_KEY"], "X-Api-Token": os.environ["PREDICTLEADS_TOKEN"]}, 60)
    try: return s, json.loads(raw)
    except ValueError: return s, {}
def ask(website, w, line):
    span = f"found_at_from={w.since}&found_at_until={w.until}"
    s, news = get(f"{website}/news_events?{span}&limit=100"); s2, money = get(f"{website}/financing_events?first_seen_at_from={w.since}&first_seen_at_until={w.until}"); s3, jobs = get(f"{website}/job_openings?{span}&limit=1000")
    raw = {"news": news, "money": money, "jobs": len(jobs.get("data", []))}
    if bad := [x for x in (s, s2, s3) if x not in (200, 404)]: return {"events": [], "raw": raw, "error": f"HTTP {bad}"}
    pages = {x["id"]: x["attributes"].get("url", "") for x in news.get("included", []) if x["type"] == "news_article"}
    ev = []
    for x in news.get("data", []):
        a = x["attributes"]; src = ((x["relationships"].get("most_relevant_source") or {}).get("data") or {}).get("id")
        ev.append({"date": str(c.a_day(a["found_at"])), "kind": next((k for p, k in KIND if p in a["category"]), "other"), "what": a["summary"] or a["headline"], "source": pages.get(src, ""), "said": a.get("confidence")})
    for x in money.get("data", []):
        a = x["attributes"]
        ev.append({"date": str(c.a_day(a.get("effective_date") or a["found_at"])), "kind": "funding", "what": f"{website} raised {a.get('amount') or 'an unnamed sum'} ({a.get('financing_type') or 'round'}).", "source": (a.get("source_urls") or [""])[0]})
    ev = [e for e in ev if w.has(e["date"])][:c.MOST]
    if raw["jobs"]: ev.append({"date": str(w.until), "kind": "hiring", "what": f"{website} published {raw['jobs']} jobs from {w}.", "source": "", "jobs_count": True})
    return {"events": ev, "raw": raw, "error": "", "usd": 0.06}
