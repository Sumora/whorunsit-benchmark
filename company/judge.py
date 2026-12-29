"""Puts the answers of all tools into blind lists for the readers, and takes the readers' files back in. Standard library only.
  python3 judge.py make  ANSWERS_FOLDER companies.csv SEED JUDGE_FOLDER         -> part1.json part2.json part3.json (for the readers) and key.json (never shown to a reader)
  python3 judge.py third JUDGE_FOLDER                                            -> third1.json ... : what the first two did not agree on
  python3 judge.py take  ANSWERS_FOLDER companies.csv JUDGE_FOLDER PUBLIC_FOLDER -> answers.csv, votes.csv, runs.csv   without a single value in them"""
import collections, csv, glob, hashlib, json, os, sys
from values import FIELDS, same, written
PARTS, HERE = 3, os.path.dirname(os.path.abspath(__file__))
table = lambda f: list(csv.DictReader(open(f, encoding="utf-8"))); lines = lambda f: [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()]
def answers(folder): return {os.path.basename(f)[:-6]: {x["website"]: x for x in lines(f)} for f in sorted(glob.glob(folder + "/*.jsonl"))}
def make(folder, companies, seed, out):
    A, key, C = answers(folder), {}, table(companies); h = lambda *x: hashlib.sha256("|".join((seed, *x)).encode()).hexdigest(); ask = collections.defaultdict(dict)
    for c in C:
        for tool, a in A.items():
            for f in FIELDS:
                v = written(f, a.get(c["website"], {}).get("facts", {}).get(f))
                if v: q = ask[c["website"]].setdefault((f, same(f, v)), dict(field=f, value=v, kind="answer", tools=[])); q["tools"].append(tool)
    for i, c in enumerate(C):                       # every second company gets one value of another company: planted wrong
        if i % 2: continue
        f = ("what", "town", "legal_name")[i // 2 % 3]
        for d in C[i + 1:] + C[:i]:
            v = next((q["value"] for (g, _), q in ask[d["website"]].items() if g == f and q["kind"] == "answer"), None)
            if v and d["country"] != c["country"] and (f, same(f, v)) not in ask[c["website"]]: ask[c["website"]][f, same(f, v)] = dict(field=f, value=v, kind="planted wrong", tools=[]); break
    for r in table(HERE + "/controls.csv"): ask[r["website"]][r["field"], same(r["field"], r["value"])] = dict(field=r["field"], value=r["value"], kind="planted wrong" if r["truth"] == "wrong" else "known right", tools=[])
    drawn = {c["website"] for c in C}; assert not drawn & {r["website"] for r in table(HERE + "/controls.csv")}
    place = {c["website"]: i * PARTS // len(C) for i, c in enumerate(C)}; place.update({w: i % PARTS for i, w in enumerate(sorted({r["website"] for r in table(HERE + "/controls.csv")}))})
    os.makedirs(out, exist_ok=True)
    for p in range(PARTS):
        rows = []
        for w in sorted((w for w in place if place[w] == p), key=lambda w: h("company", w)):
            values = []
            for (f, s), q in sorted(ask[w].items(), key=lambda x: (FIELDS.index(x[0][0]), h(w, *x[0]))): n = h(w, f, s)[:8]; assert n not in key; key[n] = dict(website=w, **q); values.append(dict(q=n, field=f, value=q["value"]))
            if values: rows.append(dict(website=w, values=values))
        json.dump(rows, open(f"{out}/part{p + 1}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("part", p + 1, len(rows), "companies", sum(len(r["values"]) for r in rows), "values")
    json.dump(key, open(out + "/key.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(collections.Counter(q["kind"] for q in key.values()))
def votes(out, n): return {x["q"]: x["answer"] for f in sorted(glob.glob(f"{out}/reader{n}.part*.jsonl")) for r in lines(f) for x in r["votes"]}
def third(out):
    a, b = votes(out, 1), votes(out, 2)
    for p in range(PARTS):
        rows = [dict(website=r["website"], values=[v for v in r["values"] if a[v["q"]] != b[v["q"]] or a[v["q"]] == "cannot"]) for r in json.load(open(f"{out}/part{p + 1}.json", encoding="utf-8"))]; rows = [r for r in rows if r["values"]]
        json.dump(rows, open(f"{out}/third{p + 1}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("part", p + 1, sum(len(r["values"]) for r in rows), "values for a third reader")
def take(folder, companies, out, public):
    A, key, C = answers(folder), json.load(open(out + "/key.json", encoding="utf-8")), table(companies); one, two, three = (votes(out, n) for n in (1, 2, 3)); at = {(q["website"], t, q["field"]): n for n, q in key.items() for t in q["tools"]}
    with open(public + "/votes.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["q", "website", "field", "kind", "reader1", "reader2", "reader3"])
        for n, q in sorted(key.items()): w.writerow([n, q["website"], q["field"], q["kind"], one[n], two[n], three.get(n, "")])
    with open(public + "/answers.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["website", "tool", "field", "q"])          # q empty: the tool said nothing
        for c in C:
            for t in A:
                if c["website"] in A[t]:
                    for g in FIELDS: w.writerow([c["website"], t, g, at.get((c["website"], t, g), "")])
    with open(public + "/runs.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["website", "tool", "asked_at", "seconds", "tries", "broke", "usd"])
        for c in C:
            for t in A:
                x = A[t].get(c["website"])
                if x: w.writerow([c["website"], t, x["at"], "" if x["seconds"] is None else x["seconds"], x["tries"], "yes" if x["error"] else "", x.get("_usd", "")])
if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    {"make": make, "third": third, "take": take}[sys.argv[1]](*sys.argv[2:])
