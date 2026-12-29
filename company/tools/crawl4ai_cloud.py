"""Crawl4AI Cloud, company enrichment by domain, bought through Treg (crawl4ai.companies.enrich, 0.074 cents for a company found, nothing for one that is not there).
Its people_count is "how many of its people are on record, not its headcount" (its own words), so it is not read as the size. Only our own fields leave this file; the answer is not kept.
  TREG_TOKEN in ~/.sumora-secrets/treg.env      python3 crawl4ai_cloud.py companies.csv out.jsonl"""
import json, os, ssl, urllib.error, urllib.parse, urllib.request
from common import Technical, run
KEY = next(l.strip().removeprefix("export ").partition("=")[2].strip("'\"") for l in open(os.path.expanduser("~/.sumora-secrets/treg.env")) if l.strip().removeprefix("export ").startswith("TREG_TOKEN="))
CTX = ssl.create_default_context(cafile="/etc/ssl/cert.pem") if os.path.exists("/etc/ssl/cert.pem") else None
def ask(website):
    q = urllib.request.Request("https://treg.to/call/crawl4ai.companies.enrich?" + urllib.parse.urlencode({"domain": website}), headers={"X-Treg-Token": KEY, "User-Agent": "bench/1.0"})
    try:
        with urllib.request.urlopen(q, timeout=60, context=CTX) as r: d, h = json.loads(r.read()), r.headers
    except urllib.error.HTTPError as e:
        if e.code == 404: return {"_why": "not on record", "_usd": 0}
        raise Technical(f"{e.code} {e.read()[:200]!r}")
    x = d.get("company") or d.get("data") or d.get("result") or d
    pick = lambda *k: next((x[i] for i in k if x.get(i)), None)
    return {"what": pick("description"), "industry": pick("industry"), "country": pick("country"), "town": pick("city"), "founded": pick("founded", "founded_year"), "size": pick("employee_count", "headcount"),
            "legal_name": pick("legal_name"), "_usd": 0.00074, "_keys": sorted(x), "_left": h.get("x-treg-balance") or h.get("X-Treg-Credits-Remaining")}
if __name__ == "__main__": run("crawl4ai-cloud", ask)
