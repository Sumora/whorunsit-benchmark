"""Makes pool.csv out of three public lists. Needs h.zip and wikidata.json (get_lists.py) and pool.csv of github.com/Sumora/whorunsit-benchmark.   python3 make_pool.py <folder> <old pool.csv> <used.txt>
young     small and middle-sized firms in EU research projects (CORDIS, Horizon Europe, organization.csv: SME, private company, with a website). Reuse allowed, CC BY 4.0.
known     companies in Wikidata with a website and a number of employees (from 10 on), not dissolved. CC0.
ordinary  winners of EU public tenders (Tenders Electronic Daily), the "europe" part of the pool of our People test.
used.txt: every company of an earlier test of ours or that we used for building, taken out here. The list is private; its hash is in FROZEN.sha256."""
import csv, io, json, re, sys, urllib.parse, zipfile
folder, old, used = sys.argv[1:4]; csv.field_size_limit(10**9)
TYPES = set("Q4830453 Q6881511 Q891723 Q783794 Q1058914 Q18388277 Q22687 Q740752 Q46970 Q786820 Q219577 Q10689397 Q1762059 Q507619 Q1980274 Q1331793 Q2085381 Q658255 Q270791 Q161726 Q778575 Q210167 Q1631129 Q5621421 Q19967801 Q187652 Q2401749 Q35127 Q19861951 Q726870 Q6500733 Q2538889 Q4539 Q1589009 Q12540664 Q166280 Q1341478 Q1664720 Q3539533".split()) - {"Q35127", "Q1664720"}
PART = {c: p for p, cs in {"north america": "US CA", "europe": "GB IE DE FR NL BE AT CH ES PT IT SE NO DK FI PL CZ HU RO GR EE LT LV SK SI HR BG", "asia and pacific": "IN SG MY ID TH VN PH JP KR TW HK AU NZ", "elsewhere": "TR IL AE SA BR MX AR CL CO PE ZA NG KE EG MA GH"}.items() for c in cs.split()}
SHUT = re.compile(r"(?:^|\.)(?:facebook|linkedin|instagram|twitter|x|youtube|wikipedia|google|blogspot|wordpress|wixsite|weebly|github|archive|web|europa|business)\.(?:com|org|site|eu|io)$")
TWO = re.compile(r"\.(?:co|com|org|net|gov|ac|edu|or|ne|go|gob|gov)\.[a-z]{2}$")
def site(x):
    u = urllib.parse.urlsplit(x.strip() if "//" in x else "http://" + x.strip()); h = (u.hostname or "").removeprefix("www.")
    if not re.fullmatch(r"[a-z0-9-]+(\.[a-z0-9-]+)+", h) or SHUT.search(h) or len(u.path.strip("/")) > 6 or TWO.search("." + h) and h.count(".") < 2: return ""
    return h if h.count(".") <= (2 if TWO.search(h) else 1) else ""       # a part of a bigger website is not a company's own
rows, taken = [], {l.strip() for l in open(used)}
def add(lst, w, land, size, part):
    if w and w not in taken: taken.add(w); rows.append([lst, w, land, size, part])
firms = {}
for r in csv.DictReader(io.TextIOWrapper(zipfile.ZipFile(f"{folder}/h.zip").open("organization.csv"), "utf-8-sig"), delimiter=";"):
    if r["activityType"] == "PRC" and r["SME"].lower() == "true" and r["organizationURL"]: firms[r["organisationID"]] = (site(r["organizationURL"]), {"UK": "GB", "EL": "GR"}.get(r["country"], r["country"]))
for k, v in sorted(json.load(open(f"{folder}/wikidata.json")).items()):
    n = max(v["e"])
    if n >= 10 and TYPES & set(v["t"]) and v["iso"] in PART and len({site(w) for w in v["w"]}) == 1: add("known", site(v["w"][0]), v["iso"], "small" if n < 250 else "middle" if n < 5000 else "large", PART[v["iso"]])
for k, (w, land) in sorted(firms.items()): add("young", w, land, "small", "europe")
for r in csv.DictReader(open(old, encoding="utf-8")):
    if r["list"] == "europe": add("ordinary", r["website"], r["country"], r["class"], "europe")
with open("pool.csv", "w", newline="", encoding="utf-8") as f: o = csv.writer(f); o.writerow(["list", "website", "country", "size", "part"]); o.writerows(rows)
import collections; print(len(rows), collections.Counter(r[0] for r in rows), collections.Counter((r[4], r[3]) for r in rows if r[0] == "known"))
