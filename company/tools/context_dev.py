"""context.dev, Retrieve Brand by domain (10 credits a call; the free plan has 1,000 credits once = 100 calls, or $0.02 a call). NOT TRIED: needs an account.
Its terms allow a published test in so many words, if one says when, which endpoint, which parameters and which plan (context.dev/term, section 5).
  CONTEXT_DEV_API_KEY=...      python3 context_dev.py companies.csv out.jsonl"""
import json, os, urllib.error, urllib.parse, urllib.request
from common import Technical, run
def ask(website):
    q = urllib.request.Request("https://api.context.dev/v1/brand/retrieve?" + urllib.parse.urlencode({"domain": website}), headers={"Authorization": "Bearer " + os.environ["CONTEXT_DEV_API_KEY"], "User-Agent": "bench/1.0"})
    try:
        with urllib.request.urlopen(q, timeout=120) as r: b = (json.loads(r.read()) or {}).get("brand") or {}
    except urllib.error.HTTPError as e:
        if e.code in (400, 404, 422): return {"_why": f"answered {e.code}"}
        raise Technical(f"{e.code} {e.read()[:200]!r}")
    a, trades = b.get("address") or {}, (b.get("industries") or {}).get("eic") or []
    return {"what": b.get("description"), "industry": "; ".join(filter(None, (trades[0].get("industry"), trades[0].get("subindustry")))) if trades else None, "country": a.get("country"), "town": a.get("city"), "size": b.get("employees") or b.get("headcount"), "_keys": sorted(b)}
if __name__ == "__main__": run("context-dev", ask)
