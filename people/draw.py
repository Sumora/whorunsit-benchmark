"""Draws the companies again from pool.csv and compares them with companies.csv.   python3 draw.py
The seed is the "randomness" of the drand round in seed.json: a public random number (https://api.drand.sh/public/<round>) that did not exist when the rule was frozen."""
import collections, csv, hashlib, json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SEED = json.load(open("seed.json"))["randomness"]
QUOTA = {"world": {"small": 5, "middle": 2, "large": 1}, "europe": {"small": 11, "middle": 5, "large": 4}}      # world: for each of five groups of countries. 60 in all
TRADE_CAP, COUNTRY_CAP, COUNTRY_CAP_EUROPE = {"world": 1, "europe": 3}, {"small": 2, "middle": 1, "large": 1}, 3
key = lambda words: hashlib.sha256((SEED + "|" + words).encode()).hexdigest()
rows, out, taken = list(csv.DictReader(open("pool.csv", encoding="utf-8"))), [], set()
for lst in ("europe", "world"):
    got, trade, land = collections.Counter(), collections.Counter(), collections.Counter()
    for r in sorted((r for r in rows if r["list"] == lst), key=lambda r: key(r["website"])):
        w, c, g = r["website"], r["class"], r["group"]
        place = (g, r["country"]) + ((c,) if lst == "world" else ())
        if w in taken or got[c, g] >= QUOTA[lst][c] or trade[c, r["trade"]] >= TRADE_CAP[lst]: continue
        if (g in "CDE" and land[place] >= COUNTRY_CAP[c]) if lst == "world" else land[place] >= COUNTRY_CAP_EUROPE: continue
        got[c, g] += 1; trade[c, r["trade"]] += 1; land[place] += 1; taken.add(w); out.append(w)
out.sort(key=lambda w: key("order|" + w))
if __name__ == "__main__":
    if "--print" in sys.argv: print("\n".join(out)); sys.exit()
    there = [r["website"] for r in csv.DictReader(open("companies.csv", encoding="utf-8"))]
    print(len(out), "drawn;", "the same companies in the same order" if out[:len(there)] == there else "NOT THE SAME", f"({len(there)} of them were asked)")
