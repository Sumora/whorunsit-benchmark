"""Draws the 79 companies again from pool.csv and compares them with companies.csv.   python3 draw.py
Seed: the "randomness" of drand round 6768088, https://api.drand.sh/public/6768088 (made public at 16:01 UTC on 28 December 2026, after the rule was frozen)."""
import collections, csv, hashlib
SEED = "6a9e9f53c95183752c0576a63d48a53934d6df777ae44d6b1c5c2c58491bb4fe"
QUOTA = {"world": {"small": 6, "middle": 3, "large": 2}, "europe": {"small": 13, "middle": 7, "large": 5}}      # world: for each of five groups of countries
TRADE_CAP, COUNTRY_CAP, COUNTRY_CAP_EUROPE = {"world": 1, "europe": 3}, {"small": 2, "middle": 1, "large": 1}, 3
key = lambda w: hashlib.sha256((SEED + "|" + w).encode()).hexdigest()
rows, out, taken = list(csv.DictReader(open("pool.csv", encoding="utf-8"))), [], set()
for lst in ("europe", "world"):
    got, trade, land = collections.Counter(), collections.Counter(), collections.Counter()
    for r in sorted((r for r in rows if r["list"] == lst), key=lambda r: key(r["website"])):
        w, c, g = r["website"], r["class"], r["group"]; place = (g, r["country"]) + ((c,) if lst == "world" else ())
        if w in taken or got[c, g] >= QUOTA[lst][c] or trade[c, r["trade"]] >= TRADE_CAP[lst]: continue
        if (g in "CDE" and land[place] >= COUNTRY_CAP[c]) if lst == "world" else land[place] >= COUNTRY_CAP_EUROPE: continue
        got[c, g] += 1; trade[c, r["trade"]] += 1; land[place] += 1; taken.add(w); out.append(w)
out.sort(key=lambda w: key("order|" + w)); there = [r["website"] for r in csv.DictReader(open("companies.csv", encoding="utf-8"))]
print(len(out), "drawn;", "the same companies in the same order" if out == there else "NOT THE SAME")
