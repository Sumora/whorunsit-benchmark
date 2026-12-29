"""python3 cost.py RUN      dollars of each tool in this run by the door's own book (model tokens, searches at half a cent), a company"""
import collections, json, os, sys
R = "$HOME/bench-company/out/" + sys.argv[1]; a, z = (float(open(f"{R}/{n}").read()) for n in ("began", "ended")); m, s = collections.Counter(), collections.Counter()
for l in open("$HOME/bench-company/log/calls.jsonl"):
    x = json.loads(l)
    if a <= x["t"] <= z + 5: m[x["tool"]] += x.get("usd", 0); s[x["tool"]] += x.get("usd_search", 0)
for door, t in (("crawl4ai", "crawl4ai"), ("scrapegraphai", "scrapegraphai"), ("fire-enrich", "fire-enrich"), ("model", "model-alone")):
    n = sum(1 for _ in open(f"{R}/{t}.jsonl")); print(t, n, "companies; a company: model", round(m[door] / n, 6), "search", round(s[door] / n, 6), "together", round((m[door] + s[door]) / n, 6))
