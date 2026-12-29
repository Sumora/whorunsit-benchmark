"""How would the score be without the second asking (DEVIATIONS.md, point 1)?   python3 score_first.py      after score.py; puts the field without_second_asking into result.json.
In their first asking these companies got no answer at all from the tool (first-asking.csv), so each of their facts counts as nothing."""
import csv, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); result = json.load(open(HERE + "/result.json", encoding="utf-8")); sites = [r["website"] for r in csv.DictReader(open(HERE + "/companies.csv"))]
again = {}
for r in csv.DictReader(open(HERE + "/first-asking.csv")): again.setdefault(r["tool"], set()).add(sites.index(r["website"]))
out = []
for t in result["tools"]:
    if t["id"] not in again: continue
    k = {"r": 0, "w": 0, "u": 0, "n": 0}
    for f in t["by_company"].values():
        for i, x in enumerate(f):
            if x != "-": k["n" if i in again[t["id"]] else x] += 1
    out.append({"id": t["id"], "right": k["r"], "wrong": k["w"], "unsettled": k["u"], "nothing": k["n"], "companies_asked_again": len(again[t["id"]]), "right_with_second_asking": t["right"]}); print(out[-1])
result["without_second_asking"] = out; json.dump(result, open(HERE + "/result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
