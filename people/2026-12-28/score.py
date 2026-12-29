"""Counts everything again from votes.csv and answers.csv. Nothing to install.   python3 score.py"""
import collections, csv, math
# Online: the version behind the Sumora Free API, open to all (29 December). Sumora: a test build of the product (28 December).
TOOLS = ("Online", "Sumora", "Treg", "Monid", "whorunsit"); R = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
SITES = [r["website"] for r in R("companies.csv")]; votes = R("votes.csv"); A = {(r["website"], r["tool"]): r for r in R("answers.csv")}
def verdict(q):
    v = [q["reader1"], q["reader2"]]
    if v[0] != v[1] or v[0] == "cannot": v.append(q["reader3"])
    return "right" if v.count("yes") >= 2 else "wrong" if v.count("no") >= 2 else "undecided"
V = {t: {} for t in TOOLS}
for q in votes:
    for t in q["named_by"].split(): V[t][q["website"]] = verdict(q)
for t in TOOLS: assert set(V[t]) == {w for w in SITES if A[w, t]["named_somebody"] == "yes"}, t
def wilson(x, n, z=1.96):
    p = x / n; d = 1 + z * z / n; m = (p + z * z / 2 / n) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d; return f"{100*(m-h):.0f} to {100*(m+h):.0f}%"
def mcnemar(ours, theirs):
    x, y = sum(a and not b for a, b in zip(ours, theirs)), sum(b and not a for a, b in zip(ours, theirs)); m = x + y
    return f"only first {x}, only second {y}, p = {min(1, 2 * sum(math.comb(m, i) for i in range(min(x, y) + 1)) / 2 ** m):.2g}" if m else "no difference"
n = len(SITES); is_ = lambda t, *kinds: [V[t].get(w) in kinds for w in SITES]
print(n, "companies\n")
for t in TOOLS:
    c = collections.Counter(V[t].get(w, "nobody") for w in SITES); named = n - c["nobody"]; s = sorted(float(A[w, t]["seconds"]) for w in SITES); usd = sum(float(A[w, t]["usd"]) for w in SITES)
    print(f"{t:10} right {c['right']} ({100*c['right']/n:.0f}%, {wilson(c['right'], n)}) | wrong {c['wrong']} | undecided {c['undecided']} | nobody {c['nobody']} | of its names right {100*c['right']/named:.0f}% ({wilson(c['right'], named)}) | seconds: half under {s[n//2]:.1f}, nine of ten under {s[int(n*.9)]:.1f} | {100*usd/n:.2f} cents a company")
for t in TOOLS[:2]: print(f"\n{t} by its own word:", dict(collections.Counter((A[w, t]["said"], V[t].get(w, "nobody")) for w in SITES)))
print("\nPairs (exact McNemar test)")
for a, b in (("Online", "Treg"), ("Online", "Monid"), ("Online", "whorunsit"), ("Online", "Sumora"), ("Sumora", "Treg"), ("Sumora", "Monid"), ("Sumora", "whorunsit"), ("Treg", "Monid"), ("Treg", "whorunsit"), ("Monid", "whorunsit")): print(f"  {a} and {b}:", mcnemar(is_(a, "right"), is_(b, "right")))
for a in TOOLS[:2]:
    for b in ("Treg", "Monid"):
        print(f"  {a}, hardest case, {b}'s undecided names count as right:", mcnemar(is_(a, "right"), is_(b, "right", "undecided")))
        print(f"  {a}, every name {b} gave counts as right ({sum(is_(b, 'right', 'undecided', 'wrong'))}):", mcnemar(is_(a, "right"), is_(b, "right", "undecided", "wrong")))
print("\nReaders:", {k: dict(collections.Counter(verdict(q) for q in votes if q["kind"] == k)) for k in ("planted", "known right")}, "| the first two agreed at once on", sum(q["reader1"] == q["reader2"] != "cannot" for q in votes), "of", len(votes))
print("No tool was right on", sum(all(V[t].get(w) != "right" for t in TOOLS) for w in SITES), "companies")
