"""Two open data sets are asked by website: whoever wants the facts can look them up for nothing.
  python3 open_data.py pdl      companies.csv out.jsonl     People Data Labs, Free Company Dataset (CC BY 4.0), the copy of 28 July 2025 that can be had without an account
  python3 open_data.py overture companies.csv out.jsonl     Overture Maps, places, release 2026-12-16.0 (CDLA Permissive 2.0 / Apache 2.0)
A website that stands in the data more than once: PDL, the row with the most employees; Overture, the place with the highest confidence."""
import csv, gzip, io, json, re, sys, time, urllib.request
from common import tidy
PDL = "https://huggingface.co/datasets/andreaaltomani/company-dataset/resolve/0689a4c96cd3156b43d298860d5b6f29e82432bd/free_company_dataset.json.gz"
RELEASE = "2026-12-16.0"
bare = lambda u: re.sub(r"^(https?:/*)?(www\.)?", "", (u or "").strip().lower()).split("/")[0].split(":")[0]
def pdl(sites):
    size = lambda x: int(re.sub(r"\D.*", "", x.get("size") or "0") or 0)
    got = {}
    with urllib.request.urlopen(urllib.request.Request(PDL, headers={"User-Agent": "bench/1.0"}), timeout=120) as r:
        for line in gzip.GzipFile(fileobj=io.BufferedReader(r, 1 << 20)):
            m = re.search(rb'"website": "([^"]+)"', line)
            if m and bare(m[1].decode("utf-8", "replace")) in sites:
                x = json.loads(line); w = bare(x["website"])
                if w not in got or size(x) > size(got[w]): got[w] = x
    return {w: {"industry": x["industry"], "country": x["country"], "town": x["locality"], "founded": x["founded"], "size": x["size"]} for w, x in got.items()}
def overture(sites):
    import duckdb
    c = duckdb.connect(); c.execute("INSTALL httpfs; LOAD httpfs; SET s3_region='us-west-2'; SET threads=8; SET memory_limit='6GB'")
    c.execute("CREATE TABLE s(w VARCHAR)"); c.executemany("INSERT INTO s VALUES (?)", [(w,) for w in sites])
    rows = c.execute(f"""SELECT * FROM (SELECT regexp_extract(lower(u), '^(?:https?:/*)?(?:www\\.)?([^/:?#]+)', 1) AS w, confidence, names.primary AS name, coalesce(taxonomy.primary, basic_category) AS trade, addresses[1].locality AS town, addresses[1].country AS country
        FROM (SELECT unnest(websites) AS u, * FROM read_parquet('s3://overturemaps-us-west-2/release/{RELEASE}/theme=places/type=place/*', hive_partitioning=0) WHERE websites IS NOT NULL)) WHERE w IN (SELECT w FROM s) ORDER BY confidence DESC NULLS LAST""").fetchall()
    got = {}
    for w, sure, name, trade, town, country in rows: got.setdefault(w, {"industry": (trade or "").replace("_", " "), "country": country, "town": town, "_places": sum(r[0] == w for r in rows)})
    return got
if __name__ == "__main__":
    which, table, path = sys.argv[1:4]; sites = [r["website"] for r in csv.DictReader(open(table, encoding="utf-8"))]; began = time.monotonic(); at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    got = {"pdl": pdl, "overture": overture}[which](set(sites)); print(which, "read in", round(time.monotonic() - began), "s;", len(got), "of", len(sites), "websites are in it")
    with open(path, "w", encoding="utf-8") as f:
        for w in sites: x = got.get(w, {}); f.write(json.dumps({"tool": which, "website": w, "at": at, "seconds": None, "tries": 1, "error": "", "facts": tidy(x), **{k: v for k, v in x.items() if k[0] == "_"}}, ensure_ascii=False) + "\n")
