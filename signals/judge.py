"""From the answers of the tools to the questions of the readers, and from the readers' answers to votes.csv.
    python3 judge.py build <answers folder> <extra.json> <judging folder> <parts>     extra.json = events found by hand, planted wrong and known right ones
    python3 judge.py third <judging folder>                                            what goes to the third readers
    python3 judge.py collect <answers folder> <judging folder>                         votes.csv and answers.csv (no names, no texts)
The judging folder stays private: it has the texts of all tools."""
import collections, csv, glob, hashlib, itertools, json, os, sys
CHECKS = ("company", "happened", "event", "in_window", "date_ok")
mix = lambda *x: hashlib.sha256("|".join(map(str, x)).encode()).hexdigest()
lines = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
COMPANIES = os.environ.get("BENCH_COMPANIES", "companies.csv")
sites = lambda: [r["website"] for r in csv.DictReader(open(COMPANIES, encoding="utf-8"))]
def answers(folder): return {(a["tool"], a["website"]): a for p in glob.glob(f"{folder}/*.jsonl") for a in lines(p)}

def build(folder, extra, out, parts):
    rows, order = [], sites()
    for (tool, w), a in answers(folder).items():
        if w in order: rows += [{"by": tool, "website": w, **e} for e in a["events"][:10 + (tool in ("sumora", "predictleads"))]]
    rows += json.load(open(extra))                                             # {"by": "hand|planted|known", "website", "date", "kind", "what", "source"}
    for r in rows: r["mix"] = mix("bench", r["website"], r["by"], r["what"])
    rows.sort(key=lambda r: r["mix"]); block = collections.defaultdict(list)
    for r in rows: block[r["website"]].append(r)
    load, files, key, n = [0] * parts, [[] for _ in range(parts)], {}, 0
    for w in sorted(block, key=lambda w: -len(block[w])):
        at = load.index(min(load)); load[at] += len(block[w]) + 2; files[at].append(w)
    os.makedirs(out, exist_ok=True)
    for at, some in enumerate(files):
        q = []
        for w in sorted(some, key=lambda w: mix("order", w)):
            for r in block[w]: n += 1; key[n] = {k: r.get(k) for k in ("by", "website", "date", "kind", "what", "source", "said")} | {"part": at + 1}; q.append({"q": n, "website": w, "date": r["date"], "what": r["what"], "source": r["source"]})
        with open(f"{out}/questions-{at + 1}.jsonl", "w", encoding="utf-8") as f: f.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in q)
    json.dump(key, open(f"{out}/key.json", "w"), ensure_ascii=False, indent=0); print(n, "claims in", parts, "parts", load)

def verdict(a):
    said = [str(a.get(c, "cannot")).lower() for c in CHECKS]
    if "no" in said: return "wrong", CHECKS[said.index("no")]
    return ("right", "") if all(s == "yes" for s in said) else ("cannot", CHECKS[[s != "yes" for s in said].index(True)])
def read(out):
    key = {int(k): v for k, v in json.load(open(f"{out}/key.json")).items()}; by = {"a": {}, "b": {}, "c": {}}
    for r in by:
        for p in glob.glob(f"{out}/{r}-*.jsonl"): by[r] |= {x["q"]: x for x in lines(p) if "q" in x}
    pairs = {tuple(x["pair"]): x["same"] for p in glob.glob(f"{out}/c-*.jsonl") for x in lines(p) if "pair" in x}
    votes = {q: [verdict(by[r][q]) if q in by[r] else None for r in "abc"] for q in key}
    return key, by, votes, pairs
def final(v):
    a = [x[0] for x in v if x]
    if len(a) > 1 and a[0] == a[1] and a[0] != "cannot": return a[0]
    return next((k for k in ("right", "wrong") if a.count(k) >= 2), "unsettled")
def same(by, r, x, y):
    """Did this reader say that both tell the same event?"""
    def root(q):
        seen = set()
        while q not in seen and (by[r].get(q) or {}).get("same_as"): seen.add(q); q = by[r][q]["same_as"]
        return q
    return root(x) == root(y)
def third(out):
    key, by, votes, _ = read(out); ask = [{"q": q, "website": key[q]["website"], "date": key[q]["date"], "what": key[q]["what"], "source": key[q]["source"]} for q, v in votes.items() if v[0] and v[1] and (v[0][0] != v[1][0] or v[0][0] == "cannot")]
    open_ = {x["q"] for x in ask}; good = [q for q, v in votes.items() if q in open_ or final(v) == "right"]
    pairs = [{"pair": [x, y], "website": key[x]["website"], "one": key[x]["what"], "other": key[y]["what"]} for x, y in itertools.combinations(good, 2) if key[x]["website"] == key[y]["website"] and same(by, "a", x, y) != same(by, "b", x, y)]
    agreed = sorted((q for q in votes if q not in open_), key=lambda q: mix("third", q))[:max(6, len(ask) // 6)]             # some that are settled, so that the third reader cannot guess
    ask += [{"q": q, "website": key[q]["website"], "date": key[q]["date"], "what": key[q]["what"], "source": key[q]["source"]} for q in agreed]
    with open(f"{out}/questions-third.jsonl", "w", encoding="utf-8") as f: f.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in sorted(ask, key=lambda x: mix("third order", x["website"], x["q"])) + pairs)
    print(len(open_), "split or open,", len(agreed), "settled ones among them,", len(pairs), "pairs")
def collect(folder, out):
    key, by, votes, pairs = read(out); A = answers(folder)
    for q, v in votes.items():
        if v[0] and v[1] and v[0][0] == v[1][0] != "cannot": v[2] = None                    # the third reader does not count where the first two agree
    parent = {q: q for q in key}
    def top(q):
        while parent[q] != q: q = parent[q]
        return q
    good = [q for q in key if final(votes[q]) == "right"]
    for x, y in itertools.combinations(good, 2):
        if key[x]["website"] != key[y]["website"]: continue
        a, b = same(by, "a", x, y), same(by, "b", x, y)
        if (a and b) or (a != b and str(pairs.get((x, y), "no")).lower() == "yes"): parent[top(max(x, y))] = top(min(x, y))
    with open("votes.csv", "w", newline="", encoding="utf-8") as f:
        o = csv.writer(f); o.writerow("claim website by hiring said reader1 why1 reader2 why2 reader3 why3 page event".split())
        for q in sorted(key):
            k, v = key[q], votes[q]; page = [str((by[r].get(q) or {}).get("page", "")).lower() for r in "ab"]
            o.writerow([q, k["website"], k["by"], int(k["kind"] == "hiring"), k.get("said") or "", *[z for x in v for z in (x or ("", ""))], "yes" if page == ["yes", "yes"] else "no" if page == ["no", "no"] else "not settled", top(q) if q in good else ""])
    with open("answers.csv", "w", newline="", encoding="utf-8") as f:
        o = csv.writer(f); o.writerow("website tool claims seconds usd_service usd_own searches tries error".split())
        for w in sites():
            for t in sorted({t for t, _ in A}):
                if a := A.get((t, w)): o.writerow([w, t, len(a["events"]), a["seconds"], a["usd_service"], a["usd_own"], a["searches"], a["tries"], int(bool(a["error"]))])
if __name__ == "__main__":
    what, *more = sys.argv[1:]
    if what == "build": build(more[0], more[1], more[2], int(more[3]))
    elif what == "third": third(*more)
    else: collect(*more)
