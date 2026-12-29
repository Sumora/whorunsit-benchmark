"""What every tool of the test shares: the seven facts, the words of the question, and one loop that asks a tool about one website after the other.
A tool is a function  ask(website) -> dict with some of the seven facts, as the tool says them. Nothing is corrected here."""
import json, os, sys, time, traceback
FACTS = {
    "what": "What the company makes, sells or does, in one English sentence of at most 150 letters",
    "industry": "The industry of the company, in a few English words",
    "country": "The country where the company has its head office",
    "town": "The town or city where the company has its head office",
    "founded": "The year in which the company was founded, four digits",
    "size": "How many people work for the company: a number or a range",
    "legal_name": "The full legal name of the company with its legal form, such as GmbH, Ltd, LLC, Inc, S.r.l.",
}
QUESTION = ("Find these facts about the company that this website belongs to (not about its customers, partners or the agency that made the website). "
            "Leave a fact empty when nothing says it; do not guess.")
SHAPE = {"type": "object", "properties": {k: {"type": "string", "description": v} for k, v in FACTS.items()}, "required": list(FACTS)}
#: Words in the addresses of the pages that usually hold such facts. Given to the tools that need to be told which pages to read.
WORDS = ["about", "contact", "impressum", "imprint", "legal", "company", "kontakt", "ueber-uns", "uber-uns", "unternehmen", "a-propos", "qui-sommes-nous", "mentions-legales", "contatti", "chi-siamo", "azienda", "contacto", "empresa", "quienes-somos", "aviso-legal", "contato", "sobre", "over-ons", "om-oss", "om-os", "o-nas", "o-firmie", "terms", "privacy", "history", "team"]
PAGES = 6                                   # the front page and five more, as many as our own tool reads
GATE = os.environ.get("GATE", "http://172.29.78.90:9000")
def front(website):
    """The address under which the front page answers: many small sites answer only with www, or only without https. A person's browser tries these too. None: no answer anywhere."""
    import socket, ssl, urllib.error, urllib.request, urllib.parse
    loose = ssl.create_default_context(); loose.check_hostname = False; loose.verify_mode = ssl.CERT_NONE
    for u in (f"https://{website}", f"https://www.{website}", f"http://{website}", f"http://www.{website}"):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (compatible; bench/1.0)"}), timeout=15, context=loose): return u
        except urllib.error.HTTPError: return u          # it answers, even if it does not like us: the tool shall try
        except Exception: pass
    for u in (f"https://{website}", f"https://www.{website}"):      # there is a computer with this name, but it did not answer us: the tool shall try with its browser
        try: socket.getaddrinfo(urllib.parse.urlsplit(u).hostname, 443); return u
        except OSError: pass
    return None
def model():
    """for tools written with pydantic"""
    from typing import Optional
    from pydantic import Field, create_model
    return create_model("Company", **{k: (Optional[str], Field(default=None, description=v)) for k, v in FACTS.items()})
def tidy(d):
    d = d if isinstance(d, dict) else {}
    out = {}
    for k in FACTS:
        v = d.get(k)
        if isinstance(v, (list, tuple)): v = ", ".join(map(str, v))
        v = "" if v is None else " ".join(str(v).split())
        if v and v.lower().strip(" .") not in ("na", "n/a", "none", "null", "unknown", "not found", "not available", "not specified", "not mentioned", "not provided", "not stated", "empty", "-"): out[k] = v
    return out
class Technical(Exception):
    """the tool itself broke: asked once more. A website that cannot be read is no such thing."""
def run(tool, ask):
    """python3 <tool>.py companies.csv out.jsonl      companies.csv has a column website"""
    import csv
    table, path = sys.argv[1:3]
    done = {json.loads(l)["website"] for l in open(path)} if os.path.exists(path) else set()
    with open(path, "a", encoding="utf-8") as out:
        for r in csv.DictReader(open(table, encoding="utf-8")):
            w = r["website"]
            if w in done: continue
            at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            for n in (1, 2):
                began, error, got = time.monotonic(), "", {}
                try: got = ask(w) or {}
                except Technical as e: error = "technical: " + str(e)[:300]
                except Exception as e: error = type(e).__name__ + ": " + str(e)[:300]; traceback.print_exc()
                if not error: break
            extra = {k: v for k, v in got.items() if k.startswith("_")}
            x = dict(tool=tool, website=w, at=at, seconds=round(time.monotonic() - began, 2), tries=n, error=error, facts=tidy(got), **extra)
            out.write(json.dumps(x, ensure_ascii=False) + "\n"); out.flush(); print(tool, w, x["seconds"], error[:80], json.dumps(x["facts"], ensure_ascii=False)[:300], flush=True)
