"""Where does the lead over the two crawlers come from? Looked at after the result was known, so it is an explanation and no proof.
python3 where.py      after score.py; reads reached.csv; puts the field where_the_lead_comes_from into result.json"""
import contextlib, csv, io, json, os
with contextlib.redirect_stdout(io.StringIO()): import score as s
R = {(r["website"], r["tool"]): r for r in csv.DictReader(open(s.HERE + "/reached.csv"))}; A = s.by_company("sumora"); out = []
for t in ("crawl4ai", "scrapegraphai"):
    B = s.by_company(t); gave = lambda w: any(s.S[t][w, f] != "nothing" for f in s.FIELDS)
    for name, sites in ((f"companies whose website {t} could open", [w for w in s.SITES if R[w, t]["pages_read"] not in ("", "0")]), (f"companies where {t} gave at least one fact", [w for w in s.SITES if gave(w)]), (f"companies where {t} gave no fact", [w for w in s.SITES if not gave(w)])):
        out.append({"what": name, "companies": len(sites), "facts": 7 * len(sites), "right_sumora": sum(A[w] for w in sites), "right_other": sum(B[w] for w in sites), "p": s.r3(s.turned([A[w] - B[w] for w in sites]))}); print(out[-1])
s.result["extra_fields"] += " where_the_lead_comes_from (where.py) was looked at after the result was known; without_second_asking (score_first.py): see DEVIATIONS.md, point 1."; s.result["where_the_lead_comes_from"] = out; json.dump(s.result, open(s.HERE + "/result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
