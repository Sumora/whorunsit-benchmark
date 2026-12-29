"""The GDELT Project, open data: the world's online news, about 100 languages. https://www.gdeltproject.org/ ("available for unlimited and unrestricted use"; to be cited with a link)
Set-up: its Article List files (data.gdeltproject.org/gdeltv3/gal), every article of the window with title and description, about 5 GB for 30 days, read once for all companies
and not kept. Its search interface (DOC 2.0) answered 2 of 25 questions on the evening before ("too many requests"), and GDELT itself sends bigger users to files.
Files cannot be asked by website, so the company's name is read from the front page by the small model. An article counts when title or description has that name (or the
website); where the name is an ordinary word, a word of the trade has to be there too. The best 30 (name in the title first, then the newest) go to the picker of common.py.

    python gdelt.py companies.csv index.json --until 2026-12-30         reads the files; then run.py uses BENCH_GDELT=index.json"""
import argparse, concurrent.futures, csv, datetime as dt, gzip, json, os, re, time
import common as c

BASE = "https://data.gdeltproject.org/gdeltv3/gal/"
def rules(site, firm):
    name = " ".join(firm["name"].split())
    named = re.compile(rf"(?<!\w){re.escape(name)}(?!\w)", 0 if firm["common_word"] or len(name) < 5 else re.I)
    trade = [re.compile(rf"\b{re.escape(x[:6])}", re.I) for x in re.findall(r"[A-Za-z]{4,}", firm["does"])]
    return named, trade if firm["common_word"] or len(name) < 4 else [], site
def fits(rule, title, text):
    named, trade, site = rule; both = f"{title} {text}"
    return site in both.lower() or bool(named.search(both) and (not trade or any(t.search(both) for t in trade)))
def one_file(job):
    """One file of the list: the rows that have one of the names. Plain text first, JSON only for the hits."""
    name, ruled = job
    for turn in range(4):
        s, raw, _ = c.http(BASE + name, timeout=90)
        if s in (200, 404): break
        time.sleep(2 + 3 * turn)
    if s != 200: return name, s, 0, 0, []
    text = gzip.decompress(raw).decode("utf-8", "replace"); low, hits = text.lower(), {}
    if len(low) != len(text): text = low                       # a few letters change their length; then the small ones have to do
    for site, (words, _) in ruled.items():
        for word in words:
            at = low.find(word)
            while at >= 0:
                start, end = text.rfind("\n", 0, at) + 1, text.find("\n", at); end = len(text) if end < 0 else end
                hits.setdefault((start, end), set()).add(site); at = low.find(word, end)
    found = []
    for (start, end), sites in hits.items():
        try: a = json.loads(text[start:end], strict=False)
        except ValueError: continue
        title, desc = a.get("title") or "", a.get("desc") or ""
        for site in sites:
            rule = rules(site, ruled[site][1])
            if fits(rule, title, desc): found.append((site, {"title": title, "text": desc, "url": a["url"], "date": a["date"][:10], "in_title": bool(rule[0].search(title))}))
    return name, 200, len(raw), text.count("\n") + 1, found
def prepare(sites, w, out):
    with concurrent.futures.ThreadPoolExecutor(6) as p: firms = dict(zip(sites, p.map(lambda s: c.who(f"gdelt/{s}", s), sites)))
    ruled = {s: (sorted({x.lower() for x in (" ".join(f["name"].split()), json.dumps(" ".join(f["name"].split()))[1:-1], s) if len(x) > 1}), f) for s, f in firms.items()}
    found, count = {s: {} for s in sites}, {"files": 0, "bytes": 0, "articles": 0, "not_there": 0, "failed": 0}
    day, names = w.since, []
    while day <= w.until: names += [f"{day:%Y%m%d}{h:02}{q + m:02}00.gal.json.gz" for h in range(24) for q in (0, 15, 30, 45) for m in (1, 2)]; day += dt.timedelta(days=1)
    began = time.time()
    with concurrent.futures.ProcessPoolExecutor(8) as p:
        for n, (name, s, size, rows, some) in enumerate(p.map(one_file, [(x, ruled) for x in names], chunksize=4), 1):
            if s == 200: count["files"] += 1; count["bytes"] += size; count["articles"] += rows
            else: count["not_there" if s == 404 else "failed"] += 1
            for site, a in some: found[site].setdefault(a["url"], a)
            if n % 500 == 0: print(n, "of", len(names), count, round(time.time() - began), "s", flush=True)
    json.dump({"window": str(w), "read": count, "seconds": round(time.time() - began), "firms": firms, "found": {s: list(v.values()) for s, v in found.items()}}, open(out, "w"), ensure_ascii=False)
    print(count, round(time.time() - began), "s", {s: len(v) for s, v in found.items()})
_index = {}
def ask(website, w, line):
    if not _index: _index.update(json.load(open(os.environ["BENCH_GDELT"])))
    if _index["window"] != str(w): return {"events": [], "raw": "", "error": "the index is of another window"}
    rows = sorted(_index["found"][website], key=lambda a: (a["in_title"], a["date"]), reverse=True)
    titles, arts = set(), []
    for a in rows:                                                                # the same agency text on fifty websites is one article
        if (k := " ".join(re.findall(r"\w+", a["title"].lower()))[:60]) not in titles: titles.add(k); arts.append(a)
    return {"events": c.pick(line, website, w, _index["firms"][website], arts[:30]), "raw": arts[:30], "articles": len(rows), "error": "", "usd": 0}
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("companies"); p.add_argument("out"); p.add_argument("--until", required=True); p.add_argument("--days", type=int, default=30); o = p.parse_args()
    prepare([r["website"] for r in csv.DictReader(open(o.companies, encoding="utf-8"))], c.Window(o.until, o.days), o.out)
