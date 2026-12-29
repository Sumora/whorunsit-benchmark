"""Diffbot, Knowledge Graph Enhance by website (25 credits a company; the free plan has 10,000 credits a month and asks for no card). NOT TRIED: needs an account.
  DIFFBOT_TOKEN=...      python3 diffbot.py companies.csv out.jsonl"""
import json, os, urllib.error, urllib.parse, urllib.request
from common import Technical, run
def ask(website):
    q = urllib.request.Request("https://kg.diffbot.com/kg/v3/enhance?" + urllib.parse.urlencode({"type": "Organization", "url": website, "size": 1, "token": os.environ["DIFFBOT_TOKEN"]}), headers={"User-Agent": "bench/1.0", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=120) as r: d = json.loads(r.read())
    except urllib.error.HTTPError as e:
        if e.code == 404: return {"_why": "not there"}
        raise Technical(f"{e.code}")
    x = ((d.get("data") or [{}])[0]).get("entity") or {}; a = x.get("location") or {}; name = lambda v: v.get("name") if isinstance(v, dict) else v
    low, high = x.get("nbEmployeesMin"), x.get("nbEmployeesMax"); trades = [name(t) for t in x.get("industries") or x.get("categories") or []]
    return {"what": x.get("description") or x.get("summary"), "industry": "; ".join(filter(None, trades[:2])), "country": name(a.get("country")), "town": name(a.get("city")), "founded": (x.get("foundingDate") or {}).get("str"),
            "size": x.get("nbEmployees") or (f"{low}-{high}" if low and high else None), "legal_name": x.get("fullName"), "_keys": sorted(x)}
if __name__ == "__main__": run("diffbot", ask)
