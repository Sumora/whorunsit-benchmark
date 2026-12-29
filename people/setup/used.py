"""How many of our 350 searches are used. Ends with 1 (stop) from 275 on. 57 went into the pilots."""
import json, os, sys
os.chdir("/mnt/swarm/tmp/bench-people")
L = lambda f: [json.loads(l) for l in open(f)] if os.path.exists(f) else []
n = 57 + sum(bool(x.get("search_usd")) for x in L("log/calls.jsonl")) + sum(x["answer"].get("searches", 0) for x in L("run/main/raw/sumora.jsonl"))
print("searches used:", n, flush=True); sys.exit(n >= 275)
