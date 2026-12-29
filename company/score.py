"""Counts everything again and writes result.json.   python3 score.py        Standard library only; reads companies.csv, answers.csv, votes.csv, runs.csv, tools/tools.json, costs.json (what model and search cost each tool by the door's book), words.json (we_lose, limits)."""
import collections, csv, json, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__)); table = lambda f: list(csv.DictReader(open(os.path.join(HERE, f), encoding="utf-8")))
FIELDS = ["what", "industry", "country", "town", "founded", "size", "legal_name"]; OURS = "sumora"
CARDS = {c["id"]: c for c in json.load(open(HERE + "/tools/tools.json", encoding="utf-8"))}; COST = json.load(open(HERE + "/costs.json")) if os.path.exists(HERE + "/costs.json") else {}; SITES = [c["website"] for c in table("companies.csv")]
def verdict(v):
    x = [v["reader1"], v["reader2"]] + ([v["reader3"]] if v["reader3"] else [])
    return "right" if x.count("yes") >= 2 else "wrong" if x.count("no") >= 2 else "unsettled"
V = {v["q"]: v for v in table("votes.csv")}; S = collections.defaultdict(dict); RUN = {(r["website"], r["tool"]): r for r in table("runs.csv")}
for a in table("answers.csv"): S[a["tool"]][a["website"], a["field"]] = verdict(V[a["q"]]) if a["q"] else "nothing"
TOOLS = [t for t in CARDS if t in S]
def wilson(x, n, z=1.96):
    if not n: return [0, 0]
    p = x / n; d = 1 + z * z / n; m = (p + z * z / 2 / n) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d; return [round(m - h, 3), round(m + h, 3)]
def by_company(t, good=("right",), fields=FIELDS): return {w: sum(S[t][w, f] in good for f in fields) for w in SITES if (w, "what") in S[t]}
def spread(t):
    """95% range of the share that is right, when whole companies are drawn again and again: facts of one company hang together"""
    x = list(by_company(t).values()); r = random.Random(1); m = sorted(sum(r.choices(x, k=len(x))) for _ in range(10000)); return [round(m[250] / len(x) / 7, 3), round(m[9750] / len(x) / 7, 3)]
def mcnemar(x, y): n = x + y; return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(x, y) + 1)) / 2 ** n) if n else 1.0
def turned(d):
    """Exact test over companies: how often is the sum of the differences at least as far from nothing when each company's difference may as well have the other sign?"""
    d = [abs(x) for x in d if x], abs(sum(d)); ways = {0: 1}
    for x in d[0]:
        new = collections.Counter()
        for s, n in ways.items(): new[s + x] += n; new[s - x] += n
        ways = new
    return sum(n for s, n in ways.items() if abs(s) >= d[1]) / 2 ** len(d[0])
def pair(a, b, fields=FIELDS, good=("right",)):
    """good: what counts as right for b; a is always counted strictly"""
    A, B = by_company(a, fields=fields), by_company(b, good, fields); both = [w for w in A if w in B]
    x = sum(S[a][w, f] == "right" and S[b][w, f] not in good for w in both for f in fields); y = sum(S[a][w, f] != "right" and S[b][w, f] in good for w in both for f in fields)
    return x, y, turned([A[w] - B[w] for w in both]), mcnemar(x, y), len(both)
r3 = lambda p: float(f"{p:.3g}")
tools = []
for t in TOOLS:
    c, sites = CARDS[t], [w for w in SITES if (w, "what") in S[t]]; k = collections.Counter(S[t].values()); n = len(sites) * 7; sec = sorted(float(RUN[w, t]["seconds"]) for w in sites if RUN[w, t]["seconds"]); offers = c["offers"]; o = len(sites) * len(offers); usd = [float(RUN[w, t]["usd"]) for w in sites if RUN[w, t]["usd"]]
    e = lambda f: collections.Counter(S[t][w, f] for w in sites)
    tools.append({**{x: c[x] for x in ("id", "name", "version", "kind", "licence", "url", "setup")}, "right": k["right"], "wrong": k["wrong"], "unsettled": k["unsettled"], "nothing": k["nothing"], "median_s": sec[len(sec) // 2] if sec else None, "p90_s": sec[int(len(sec) * .9)] if sec else None,
        "usd_per_company": round(sum(usd) / len(sites), 6) if usd else COST.get(t, c["usd_per_company"]), "usd_kind": c["usd_kind"], "by_company": {f: "".join({"right": "r", "wrong": "w", "unsettled": "u", "nothing": "n"}[S[t][w, f]] if (w, f) in S[t] else "-" for w in SITES) for f in FIELDS},
        "companies_asked": len(sites), "share_right": round(k["right"] / n, 3), "range_facts": wilson(k["right"], n), "range_companies": spread(t), "offers": offers, "share_right_of_offered": round(k["right"] / o, 3) if o else None,
        "share_of_its_answers_right": round(k["right"] / (n - k["nothing"]), 3) if n > k["nothing"] else None, "range_answers_right": wilson(k["right"], n - k["nothing"]), "by_field": {f: {x: e(f)[x] for x in ("right", "wrong", "unsettled", "nothing")} for f in FIELDS}, "broke": sum(RUN[w, t]["broke"] == "yes" for w in sites)})
pairs = []
for t in TOOLS:
    if t == OURS: continue
    x, y, p, m, n = pair(OURS, t); hx, hy, hp, hm, _ = pair(OURS, t, good=("right", "unsettled"))
    both = [f for f in FIELDS if f in CARDS[t]["offers"]]; ox, oy, op, om, _ = pair(OURS, t, both) if both else (0, 0, 1, 1, 0)
    pairs.append({"a": OURS, "b": t, "only_a": x, "only_b": y, "p": r3(p), "hardest_p": r3(hp), "companies": n, "hardest_only_a": hx, "hardest_only_b": hy, "mcnemar_p": r3(m), "offered_only_a": ox, "offered_only_b": oy, "offered_p": r3(op),
                  "by_field": {f: dict(zip(("only_a", "only_b", "mcnemar_p"), (q[0], q[1], r3(q[3])))) for f in both for q in [pair(OURS, t, [f])]}})
kinds = collections.defaultdict(collections.Counter)
for v in V.values(): kinds[v["kind"]][verdict(v)] += 1
readers = {"planted_wrong": sum(kinds["planted wrong"].values()), "caught": kinds["planted wrong"]["wrong"], "known_right": sum(kinds["known right"].values()), "confirmed": kinds["known right"]["right"], "agree": sum(v["reader1"] == v["reader2"] for v in V.values()), "of": len(V)}
words = json.load(open(HERE + "/words.json", encoding="utf-8")) if os.path.exists(HERE + "/words.json") else {"we_lose": [], "limits": []}
result = {"question": "company", "asked_on": min(r["asked_at"] for r in RUN.values())[:10] if RUN else "", "companies": len(SITES), "unit": "one of seven facts about one company; right + wrong + unsettled + nothing = 7 x companies_asked", "tools": sorted(tools, key=lambda t: -t["share_right"]), "pairs": pairs, "readers": readers, **words,
          "extra_fields": "by_company has one string for each fact ('-': not asked about this company). p and hardest_p: exact test over companies (signs turned), because facts of one company hang together; mcnemar_p: the same over single facts. hardest: unsettled answers of the other tool count as right, ours do not. offered_*: only the facts the other tool offers. range_facts: Wilson 95%; range_companies: 95% when companies are drawn again."}
json.dump(result, open(HERE + "/result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(SITES), "companies,", len(SITES) * 7, "facts\n")
for t in result["tools"]: print(f"{t['name'][:34]:34} asked {t['companies_asked']:2} | right {t['right']:3} ({100*t['share_right']:.0f}%, {100*t['range_companies'][0]:.0f} to {100*t['range_companies'][1]:.0f}) | wrong {t['wrong']:3} | unsettled {t['unsettled']:3} | nothing {t['nothing']:3} | of its answers right {100*(t['share_of_its_answers_right'] or 0):.0f}% | half under {t['median_s']} s | {100*(t['usd_per_company'] or 0):.2f} cents ({t['usd_kind']})")
print("\nright by fact:", " ".join(f"{f:>10}" for f in FIELDS))
for t in result["tools"]: print(f"{t['id'][:14]:14}", " ".join(f"{(str(t['by_field'][f]['right']) + '/' + str(t['by_field'][f]['wrong'])) if f in t['offers'] else '-':>10}" for f in FIELDS), "  (right/wrong)")
print(f"\nPairs, {OURS} against each"); [print(f"  {p['b']:15} only we {p['only_a']}, only they {p['only_b']}, p {p['p']}, hardest case p {p['hardest_p']}; only the facts it offers: {p['offered_only_a']} to {p['offered_only_b']}, p {p['offered_p']}") for p in pairs]
print("\nReaders:", readers)
