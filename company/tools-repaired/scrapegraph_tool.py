"""ScrapeGraphAI 2.3.1 (MIT), set up from its own examples: SmartScraperMultiGraph asks our question of several pages and merges the answers.
It wants to be told the pages: we give it the front page and the five links there whose addresses hold the words of common.WORDS."""
import re, urllib.parse
from common import GATE, PAGES, QUESTION, WORDS, front, model, run
from scrapegraphai.graphs import SmartScraperGraph, SmartScraperMultiGraph
CONFIG = {"llm": {"model": "openai/gemini-3.5-flash-lite", "api_key": "x", "base_url": GATE + "/scrapegraphai/v1", "model_tokens": 200000, "temperature": 0}, "verbose": False, "headless": True}
def links(website):
    start = front(website)
    if not start: return None, []
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(ignore_https_errors=True)          # as its own loader does
        try: g.goto(start, timeout=30000, wait_until="domcontentloaded"); here, all_ = g.url, g.eval_on_selector_all("a[href]", "x => x.map(a => a.href)")
        except Exception: return start, []          # its own loader shall try the front page
        finally: b.close()
    host = urllib.parse.urlsplit(here).netloc.removeprefix("www."); seen, out = {here.split("#")[0].rstrip("/")}, []
    for u in all_:
        u = u.split("#")[0]; s = urllib.parse.urlsplit(u)
        if s.scheme not in ("http", "https") or s.netloc.removeprefix("www.") != host or u.rstrip("/") in seen or re.search(r"\.(pdf|jpe?g|png|zip|docx?)$", s.path, re.I): continue
        n = sum(w in s.path.lower() for w in WORDS)
        if n: seen.add(u.rstrip("/")); out.append((-n, len(out), u))
    return here, [u for _, _, u in sorted(out)][:PAGES - 1]
def ask(website):
    here, more = links(website)
    if not here: return {"_pages": 0}
    question = f"The website is {website}. {QUESTION}"
    if more: got = SmartScraperMultiGraph(prompt=question, source=[here, *more], config=CONFIG, schema=model()).run()
    else: got = SmartScraperGraph(prompt=question, source=here, config=CONFIG, schema=model()).run()
    if hasattr(got, "model_dump"): got = got.model_dump()
    if isinstance(got, dict) and isinstance(got.get("content"), dict): got = got["content"]
    return {**(got if isinstance(got, dict) else {}), "_pages": 1 + len(more)}
if __name__ == "__main__": run("scrapegraphai", ask)
