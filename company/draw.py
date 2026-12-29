#!/usr/bin/env python3
"""Draws the 60 companies out of three open lists, so that anybody can repeat it (in words: RULE.md). Standard library only, Python 3.10 or newer, no account, no key.

  python3 draw.py pool 20260901 20261130 > pool.csv        asks the three lists (they change every day: the pool of the test is the file whose sha256 stands in RULE.md)
  python3 draw.py seed ROUND                               the randomness of one round of drand (public, default network)
  python3 draw.py pick SEED pool.csv used.txt > companies.csv        used.txt: one sha256 of a website a line, cut to 16 letters: every company of an earlier test

  osm       OpenStreetMap, offices of companies, works and industrial sites with a website (not craft=*: there the website is often the name of one person); ODbL 1.0, (c) OpenStreetMap contributors; asked through qlever.dev. Countries: Natural Earth 1:50m (public domain)
  tender    TED, winners of EU public tenders; European Commission reuse notice (Decision 2011/833/EU)
  wikidata  Wikidata, business, enterprise, company, public company, privately held company, technology company, software company, manufacturer; with a website, not closed; CC0; asked through qlever.dev"""
import collections, csv, hashlib, io, json, re, sys, time, urllib.parse, urllib.request
QUOTA = {"osm": dict.fromkeys("ABCDE", 6), "tender": {"C": 15}, "wikidata": dict.fromkeys("ABCDE", 3)}
COUNTRY_CAP = {"osm": 2, "tender": 2, "wikidata": 1}             # groups C D E: companies of one country in one list; A and B have too few countries for a lid
SIZE_QUOTA = {"small": 5, "middle": 5, "large": 5}               # only the tender list knows a size
A, B = {"US", "CA"}, {"GB", "IE", "AU", "NZ"}
C = set("AL AD AT BY BE BA BG HR CY CZ DK EE FO FI FR DE GI GR HU IS IT XK LV LI LT LU MT MD MC ME NL MK NO PL PT RO RU SM RS SK SI ES SE CH UA GG JE IM".split())
D = set("AF AM AZ BH BD BT BN KH CN GE HK IN ID IR IQ IL JP JO KZ KW KG LA LB MO MY MV MN MM NP KP OM PK PS PH QA SA SG KR LK SY TW TJ TH TL TR TM AE UZ VN YE".split())
group = lambda c: "A" if c in A else "B" if c in B else "C" if c in C else "D" if c in D else "E"
ISO3 = dict(p.split(":") for p in "AUT:AT BEL:BE BGR:BG HRV:HR CYP:CY CZE:CZ DNK:DK EST:EE FIN:FI FRA:FR DEU:DE GRC:GR HUN:HU ISL:IS ITA:IT LVA:LV LIE:LI LTU:LT LUX:LU MLT:MT MKD:MK MNE:ME NLD:NL NOR:NO POL:PL PRT:PT ROU:RO SRB:RS SVK:SK SVN:SI ESP:ES SWE:SE CHE:CH UKR:UA ALB:AL BIH:BA".split())
FREE_PAGES = re.compile(r"(^|\.)(facebook|fb|instagram|linkedin|twitter|x|youtube|youtu|tiktok|linktr|pinterest|vk|wa|whatsapp|t|telegram|bit|yelp|tripadvisor|booking|airbnb|etsy|ebay|amazon|alibaba|made-in-china|indiamart|tradeindia|wixsite|wix|wordpress|weebly|blogspot|blogger|webs|webflow|godaddysites|carrd|squarespace|jimdo|jimdofree|jimdosite|strikingly|shopify|myshopify|tumblr|medium|substack|github|gitlab|behance|fiverr|upwork|meetup|spotify|google|goo|apple|business|negocio|about|beacons|notion|calendly|vimeo|soundcloud|canva|gmail|yahoo|hotmail|outlook|discord|eventbrite|issuu|archive|wikipedia)\.(com|net|org|io|ee|me|be|co|site|gl|ly|page|app|cz|de|bio|to|gg|cn)(\.[a-z]{2})?$")
PUBLIC = re.compile(r"(^|\.)(go|ed|gov|gob|gouv|govt|gub|gv|mil|edu|ac|sch|k12|int|nhs|kommune|gmina|europa)(\.[a-z]{2,3})?$")
csv.field_size_limit(10**8)
AGENT = {"User-Agent": "company-facts-benchmark/1.0 (open test; see draw.py)"}
def clean(address):
    """The bare website, or None: no address, a page inside somebody else's website, a free page, a public body."""
    s = re.sub(r"^(https?:/*)+", "", (address or "").strip().lower()).split("#")[0].split("?")[0]
    host, _, path = s.partition("/"); host = re.sub(r"^www\.", "", host.split(":")[0])
    if path.strip("/") and not re.fullmatch(r"([a-z]{2}([-_][a-z]{2})?|index\.\w+|home(\.\w+)?)/?", path): return None
    if not re.fullmatch(r"[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)*\.[a-z][a-z0-9-]+", host) or FREE_PAGES.search(host) or PUBLIC.search(host): return None
    return host
def get(url, data=None, more={}):
    for n in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data, {**AGENT, **more}), timeout=300) as r: return r.read()
        except OSError as e: print(url[:60], repr(e)[:100], file=sys.stderr); time.sleep(10 * n + 5)
    sys.exit("gave up on " + url[:80])
def sparql(where, query):
    rows = list(csv.DictReader(io.StringIO(get(f"https://qlever.dev/api/{where}", urllib.parse.urlencode({"query": query}).encode(), {"Accept": "text/csv", "Content-Type": "application/x-www-form-urlencoded"}).decode())))
    print(where, len(rows), "rows", file=sys.stderr); return rows
def lands():
    """[(country, box, rings)] for a plain point-in-polygon"""
    out = []
    for f in json.loads(get("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_50m_admin_0_countries.geojson"))["features"]:
        g = f["geometry"]; code = f["properties"]["ISO_A2_EH"]
        for poly in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
            x, y = zip(*[p[:2] for p in poly[0]]); out.append((code, (min(x), min(y), max(x), max(y)), poly))
    return out
def inside(x, y, ring):
    hit = False; x1, y1 = ring[-1][:2]
    for p in ring:
        x2, y2 = p[:2]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: hit = not hit
        x1, y1 = x2, y2
    return hit
def land(x, y, L): return next((c for c, b, poly in L if b[0] <= x <= b[2] and b[1] <= y <= b[3] and inside(x, y, poly[0]) and not any(inside(x, y, r) for r in poly[1:])), None)
def osm():
    L, K = lands(), "https://www.openstreetmap.org/wiki/Key:"
    kinds = {'"office" company': f'?s <{K}office> ?k . VALUES ?k {{ "company" "it" "engineer" "architect" "logistics" "consulting" "construction_company" "energy_supplier" "telecommunication" "advertising_agency" "surveyor" }}',
             "works": f'?s <{K}man_made> ?k . VALUES ?k {{ "works" }}', "industrial": f"?s <{K}industrial> ?k ."}
    for kind, what in kinds.items():
        for r in sparql("osm-planet", f'SELECT ?s ?k ?w (SAMPLE(?g) AS ?at) WHERE {{ {what} ?s <{K}website> ?w . ?s <http://www.opengis.net/ont/geosparql#hasGeometry>/<http://www.opengis.net/ont/geosparql#asWKT> ?g }} GROUP BY ?s ?k ?w'):
            m = re.search(r"(-?\d+\.?\d*(?:e-?\d+)?) (-?\d+\.?\d*(?:e-?\d+)?)", r["at"], re.I); c = m and land(float(m[1]), float(m[2]), L)
            yield clean(r["w"]), c, kind.split()[0].strip('"') + "=" + r["k"], "", r["s"].split("openstreetmap.org/")[-1]
def wikidata():
    q = """PREFIX wdt: <http://www.wikidata.org/prop/direct/> PREFIX wd: <http://www.wikidata.org/entity/>
    SELECT ?s ?w ?c WHERE { ?s wdt:P31 ?k . VALUES ?k { wd:Q4830453 wd:Q6881511 wd:Q783794 wd:Q891723 wd:Q5621421 wd:Q18388277 wd:Q1058914 wd:Q13235160 } ?s wdt:P856 ?w . ?s wdt:P17/wdt:P297 ?c . MINUS { ?s wdt:P576 ?end } } GROUP BY ?s ?w ?c"""
    for r in sparql("wikidata", q): yield clean(r["w"]), r["c"], "business", "", r["s"].split("/")[-1]
def tender(a, b):
    ask = {"query": f"winner-internet-address=* AND winner-size IN (micro small medium large) AND publication-date>={a} AND publication-date<={b}", "limit": 250, "scope": "ALL", "paginationMode": "ITERATION",
           "fields": ["publication-number", "winner-name", "winner-size", "winner-country", "winner-internet-address", "winner-identifier"]}
    while True:
        d = json.loads(get("https://api.ted.europa.eu/v3/notices/search", json.dumps(ask).encode(), {"Content-Type": "application/json"}))
        for x in d["notices"]:
            one = lambda f: len(set(x.get(f) or [])) == 1
            if len({v.strip() for l in x["winner-name"].values() for v in l}) != 1 or len(x["winner-size"]) != 1 or not one("winner-country") or not one("winner-internet-address") or len(set(x.get("winner-identifier") or [])) > 1: continue
            c = ISO3.get(x["winner-country"][0]); size = {"micro": "small", "small": "small", "medium": "middle", "large": "large"}[x["winner-size"][0]]
            yield clean(x["winner-internet-address"][0]), c if c in C else None, "winner", size, x["publication-number"]
        ask["iterationNextToken"] = d.get("iterationNextToken")
        if not d["notices"] or not ask["iterationNextToken"]: return
        time.sleep(1.2)
def pool(a, b):
    out, many = {}, collections.Counter()
    for name, rows in (("tender", tender(a, b)), ("wikidata", wikidata()), ("osm", osm())):         # a website in two lists counts in the first one
        for site, country, trade, size, source in rows:
            if not site or not country or not re.fullmatch(r"[A-Z]{2}", country): continue
            many[site] += 1
            if site not in out: out[site] = [name, group(country), country, site, size, trade, source]
    big = {s for s, n in many.items() if n > 20}; print(len(big), "websites stand there more than 20 times (portals, chains): left out", file=sys.stderr)
    w = csv.writer(sys.stdout, lineterminator="\n"); w.writerow(["list", "group", "country", "website", "size", "kind", "source_id"]); w.writerows(sorted(r for s, r in out.items() if s not in big))
    print(collections.Counter((r[0], r[1]) for s, r in out.items() if s not in big), file=sys.stderr)
def seed(number):
    """sha256 of the signature of one round. The round is named before it exists."""
    d = json.loads(get(f"https://api.drand.sh/public/{int(number)}"))
    if d["round"] != int(number) or hashlib.sha256(bytes.fromhex(d["signature"])).hexdigest() != d["randomness"]: sys.exit("not the round that was named")
    print(d["randomness"])
def pick(seed, path, used):
    key = lambda s: hashlib.sha256((seed + "|" + s).encode()).hexdigest(); used = set(open(used).read().split())
    got, country, size, out = collections.Counter(), collections.Counter(), collections.Counter(), []
    for r in sorted(csv.DictReader(open(path, encoding="utf-8")), key=lambda r: key(r["website"])):
        l, g, c, s = r["list"], r["group"], r["country"], r["website"]
        if hashlib.sha256(s.encode()).hexdigest()[:16] in used or got[l, g] >= QUOTA[l].get(g, 0) or g in "CDE" and country[l, c] >= COUNTRY_CAP[l] or l == "tender" and size[r["size"]] >= SIZE_QUOTA[r["size"]]: continue
        got[l, g] += 1; country[l, c] += 1; size[r["size"]] += 1; out.append(r)
    want = sum(sum(q.values()) for q in QUOTA.values()); print(len(out), "of", want, "drawn", file=sys.stderr)
    w = csv.writer(sys.stdout, lineterminator="\n"); w.writerow(["n", "website", "country", "group", "list", "size", "kind", "source_id"])
    for n, r in enumerate(sorted(out, key=lambda r: key("order|" + r["website"])), 1): w.writerow([n, *(r[k] for k in ("website", "country", "group", "list", "size", "kind", "source_id"))])
if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    {"pool": pool, "seed": seed, "pick": pick}[sys.argv[1]](*sys.argv[2:])
