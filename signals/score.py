"""Counts everything again from companies.csv, votes.csv and answers.csv and writes result.json. Nothing to install.   python3 score.py"""
import collections, csv, json, math, random
R = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
META = json.load(open("tools.json", encoding="utf-8")); US = "sumora"
SITES, votes, A = [r["website"] for r in R("companies.csv")], R("votes.csv"), {(r["tool"], r["website"]): r for r in R("answers.csv")}
TOOLS = [t for t in META["tools"] if any(k[0] == t for k in A)]
def final(v):
    a = [v[f"reader{i}"] for i in (1, 2, 3) if v[f"reader{i}"]]
    if len(a) > 1 and a[0] == a[1] and a[0] != "cannot": return a[0]
    return next((k for k in ("right", "wrong") if a.count(k) >= 2), "unsettled")
for v in votes: v["final"] = final(v)
def why(v):
    c = collections.Counter(v[f"why{i}"] for i in (1, 2, 3) if v[f"reader{i}"] == "wrong"); return c.most_common(1)[0][0] if c else ""
def wilson(x, n, z=1.96):
    if not n: return [0, 0]
    p = x / n; d = 1 + z * z / n; m = (p + z * z / 2 / n) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d; return [round(100 * (m - h), 1), round(100 * (m + h), 1)]
def mcnemar(x, y): m = x + y; return min(1, 2 * sum(math.comb(m, i) for i in range(min(x, y) + 1)) / 2 ** m) if m else 1.0
def flip(d, times=20000):
    """Paired test over companies: how often is the sum so far from nought when every company's difference gets a random sign?"""
    d = [x for x in d if x]; rnd = random.Random(1); far = abs(sum(d))
    return round((1 + sum(abs(sum(x if rnd.random() < .5 else -x for x in d)) >= far for _ in range(times))) / (times + 1), 5) if d else 1.0
def middle(x, q): x = sorted(x); return round(x[min(len(x) - 1, math.ceil(q * len(x)) - 1)], 2) if x else 0

def count(hiring):
    """hiring False: without the claims about open jobs (the main table); True: with them."""
    V = [v for v in votes if hiring or v["hiring"] == "0"]
    real = {v["event"]: v["website"] for v in V if v["final"] == "right" and v["by"] in [*TOOLS, "hand"]}                  # every true event that anybody found
    byhand = {v["event"] for v in V if v["final"] == "right" and v["by"] == "hand"}
    out, per = {}, {}
    for t in [*TOOLS, "hand"]:
        c, seen, sure, reasons = collections.Counter(), {}, collections.Counter(), collections.Counter()
        per[t] = {w: collections.Counter() for w in SITES}
        for v in (v for v in V if v["by"] == t):
            f = v["final"]
            if f == "right" and v["event"] in seen: c["repeat"] += 1; continue
            if f == "right": seen[v["event"]] = 1; c["page_" + v["page"]] += 1
            if f == "wrong": reasons[why(v)] += 1
            c[f] += 1; per[t][v["website"]][f] += 1
            if v["said"]: sure[v["said"], f] += 1
        named = c["right"] + c["wrong"] + c["unsettled"]
        boot, rnd = [], random.Random(2); total = collections.Counter(real.values())
        for _ in range(4000):
            s = rnd.choices(SITES, k=len(SITES)); n = sum(total[w] for w in s); boot.append(100 * sum(per[t][w]["right"] for w in s) / n if n else 0)
        boot.sort()
        out[t] = {"right": c["right"], "wrong": c["wrong"], "unsettled": c["unsettled"], "nothing": sum(not sum(per[t][w].values()) for w in SITES), "repeats": c["repeat"], "companies_right": sum(per[t][w]["right"] > 0 for w in SITES), "companies_with_an_event": len(total),
                  "coverage": round(100 * c["right"] / len(real), 1) if real else 0, "coverage_range": [round(boot[100], 1), round(boot[3899], 1)], "coverage_mean_company": round(100 * sum(per[t][w]["right"] / total[w] for w in total) / len(total), 1) if total else 0, "of_those_found_by_hand": [len(byhand & set(seen)), len(byhand)],
                  "precision": round(100 * c["right"] / named, 1) if named else 0, "precision_range": wilson(c["right"], named), "wrong_because": dict(reasons), "its_page_proves_it": [c["page_yes"], c["right"]],
                  "false_alarm": sum(per[t][w]["wrong"] > 0 and not total[w] for w in SITES), "by_company": "".join("r" if per[t][w]["right"] else "w" if per[t][w]["wrong"] else "u" if per[t][w]["unsettled"] else "n" for w in SITES)}
        if sure: out[t]["by_its_own_word"] = {f"{a} -> {b}": n for (a, b), n in sorted(sure.items())}
    pairs = []
    for a in TOOLS:
        for b in TOOLS[TOOLS.index(a) + 1:]:
            x, y = ([bool(per[t][w]["right"]) for w in SITES] for t in (a, b)); hard = [bool(per[b][w]["right"] + per[b][w]["unsettled"]) for w in SITES]
            one, two = sum(i and not j for i, j in zip(x, y)), sum(j and not i for i, j in zip(x, y)); h1, h2 = sum(i and not j for i, j in zip(x, hard)), sum(j and not i for i, j in zip(x, hard))
            pairs.append({"a": a, "b": b, "only_a": one, "only_b": two, "p": round(mcnemar(one, two), 5), "hardest_only_a": h1, "hardest_only_b": h2, "hardest_p": round(mcnemar(h1, h2), 5),
                          "events_a": out[a]["right"], "events_b": out[b]["right"], "events_p": flip([per[a][w]["right"] - per[b][w]["right"] for w in SITES]), "events_hardest_p": flip([per[a][w]["right"] - per[b][w]["right"] - per[b][w]["unsettled"] for w in SITES])})
    return out, pairs, {"events": len(real), "companies_with_an_event": len(set(real.values())), "found_by_one_tool_only": dict(collections.Counter(next(iter(s)) for s in ({v["by"] for v in V if v["event"] == e and v["final"] == "right"} for e in real) if len(s) == 1)), "found_by_hand_only_or_too": len(byhand)}

main, pairs, whole = count(False); every, _, whole2 = count(True)
seconds = {t: [float(A[t, w]["seconds"]) for w in SITES if (t, w) in A] for t in TOOLS}; usd = {t: sum(float(A[t, w]["usd_service"]) + float(A[t, w]["usd_own"]) for w in SITES if (t, w) in A) / len(SITES) for t in TOOLS}
test = {k: collections.Counter(v["final"] for v in votes if v["by"] == k) for k in ("planted", "known")}
mine = [v for v in votes if v["reader1"] and v["reader2"]]
result = {"question": "signals", "asked_on": META["asked_on"], "window": META["window"], "companies": len(SITES), "unit": "one event that a tool reports for a company: right only if it is this company, it happened, it is an event by the rule, it became public inside the window, and its day is right (3 days either way); the same event told twice by a tool counts once; claims about open jobs are counted apart. nothing = companies for which the tool named no event. by_company: r = at least one right event, w = none right and one wrong, u = only unsettled ones, n = nothing",
    "pool": whole, "tools": [{"id": t, **{k: META["tools"][t][k] for k in ("name", "version", "kind", "licence", "url", "setup", "usd_kind")}, **main[t], "median_s": middle(seconds[t], .5), "p90_s": middle(seconds[t], .9), "usd_per_company": round(usd[t], 5), "asked_about": len(seconds[t]), "failed": sum(int(A[t, w]["error"]) for w in SITES if (t, w) in A)} for t in TOOLS],
    "search_by_hand": {k: main["hand"][k] for k in ("right", "wrong", "unsettled", "nothing", "companies_right", "coverage", "coverage_mean_company", "precision", "by_company")}, "pairs": pairs,
    "with_open_jobs": {"pool": whole2, "tools": {t: {k: every[t][k] for k in ("right", "wrong", "unsettled", "nothing", "coverage", "precision")} for t in TOOLS}},
    "readers": {"planted_wrong": sum(test["planted"].values()), "caught": test["planted"]["wrong"], "planted_called_right": test["planted"]["right"], "known_right": sum(test["known"].values()), "confirmed": test["known"]["right"], "agree": sum(v["reader1"] == v["reader2"] for v in mine), "of": len(mine)},
    "we_lose": META.get("we_lose", []), "limits": META.get("limits", [])}
json.dump(result, open("result.json", "w"), ensure_ascii=False, indent=1)
print(len(SITES), "companies,", whole["events"], "true events at", whole["companies_with_an_event"], "of them (without open jobs)\n")
for t in TOOLS:
    m = main[t]; print(f"{META['tools'][t]['name']:28} right {m['right']:3} wrong {m['wrong']:3} unsettled {m['unsettled']:3} | nothing for {m['nothing']:2} | right at {m['companies_right']:2} of {m['companies_with_an_event']} companies | found {m['coverage']:5.1f}% {m['coverage_range']}, mean company {m['coverage_mean_company']}% | right of what it says {m['precision']:5.1f}% {m['precision_range']} | {middle(seconds[t], .5)} s, {100*usd[t]:.2f} cents")
print("by hand:", result["search_by_hand"]); print("\nPairs"); [print(" ", p) for p in pairs if US in (p["a"], p["b"])]; print("\nReaders", result["readers"])
