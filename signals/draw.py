"""Draws the companies from pool.csv.    python3 draw.py <randomness of the drand round> [how many of the 60, 36]
Order: sha256(seed | website). Nobody looks at a website first, dead ones stay in. The order of companies.csv is random too, so its first 36 are a fair draw."""
import collections, csv, hashlib, sys
seed, many = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 36
QUOTA = {("young", "europe", "small"): 15, ("ordinary", "europe", "small"): 9, ("ordinary", "europe", "middle"): 4, ("ordinary", "europe", "large"): 2}
for part, (s, m, l) in {"north america": (3, 4, 3), "europe": (2, 3, 3), "asia and pacific": (2, 3, 2), "elsewhere": (1, 2, 2)}.items(): QUOTA |= {("known", part, "small"): s, ("known", part, "middle"): m, ("known", part, "large"): l}
CAP = 4                                                                              # companies of one country in one list; the United States: 8
key = lambda x: hashlib.sha256(f"{seed}|{x}".encode()).hexdigest()
got, land, out = collections.Counter(), collections.Counter(), []
for r in sorted(csv.DictReader(open("pool.csv", encoding="utf-8")), key=lambda r: key(r["website"])):
    cell, place = (r["list"], r["part"], r["size"]), (r["list"], r["country"])
    if got[cell] < QUOTA.get(cell, 0) and land[place] < (8 if r["country"] == "US" else CAP): got[cell] += 1; land[place] += 1; out.append(r)
out = sorted(out, key=lambda r: key("order|" + r["website"]))[:many]
with open("companies.csv", "w", newline="", encoding="utf-8") as f: o = csv.writer(f); o.writerow(["n", "website", "list", "country", "size", "part"]); o.writerows([n, r["website"], r["list"], r["country"], r["size"], r["part"]] for n, r in enumerate(out, 1))
print(len(out), "drawn", dict(collections.Counter(r["list"] for r in out)))
