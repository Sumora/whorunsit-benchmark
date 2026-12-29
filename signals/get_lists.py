"""Fetches the two big public lists into a folder: h.zip (CORDIS) and wikidata.json.   python3 get_lists.py <folder>"""
import json, sys, time, urllib.parse, urllib.request
folder = sys.argv[1]
urllib.request.urlretrieve("https://cordis.europa.eu/data/cordis-HORIZONprojects-csv.zip", f"{folder}/h.zip")
def ask(q):
    r = urllib.request.Request("https://query.wikidata.org/sparql", urllib.parse.urlencode({"query": q}).encode(), {"Accept": "application/sparql-results+json", "User-Agent": "open-benchmark/1.0"})
    return json.load(urllib.request.urlopen(r, timeout=70))["results"]["bindings"]
C = dict(x.split(":") for x in "US:Q30 CA:Q16 GB:Q145 IE:Q27 DE:Q183 FR:Q142 NL:Q55 BE:Q31 AT:Q40 CH:Q39 ES:Q29 PT:Q45 IT:Q38 SE:Q34 NO:Q20 DK:Q35 FI:Q33 PL:Q36 CZ:Q213 HU:Q28 RO:Q218 GR:Q41 EE:Q191 LT:Q37 LV:Q211 SK:Q214 SI:Q215 HR:Q224 BG:Q219 TR:Q43 IL:Q801 AE:Q878 SA:Q851 IN:Q668 SG:Q334 MY:Q833 ID:Q252 TH:Q869 VN:Q881 PH:Q928 JP:Q17 KR:Q884 TW:Q865 HK:Q8646 AU:Q408 NZ:Q664 BR:Q155 MX:Q96 AR:Q414 CL:Q298 CO:Q739 PE:Q419 ZA:Q258 NG:Q1033 KE:Q114 EG:Q79 MA:Q1028 GH:Q117".split())
out = {}
for iso, q in C.items():
    for x in ask(f"SELECT ?c ?w ?e ?t WHERE {{ ?c wdt:P17 wd:{q}; wdt:P1128 ?e; wdt:P856 ?w; wdt:P31 ?t. FILTER NOT EXISTS {{ ?c wdt:P576 ?d }} }}"):
        try: n = float(x["e"]["value"])
        except ValueError: continue
        o = out.setdefault(x["c"]["value"].rsplit("/", 1)[1], {"iso": iso, "w": set(), "e": [], "t": set()}); o["w"].add(x["w"]["value"]); o["e"].append(n); o["t"].add(x["t"]["value"].rsplit("/", 1)[1])
    time.sleep(2)
json.dump({k: {**v, "w": sorted(v["w"]), "t": sorted(v["t"])} for k, v in out.items()}, open(f"{folder}/wikidata.json", "w"))
