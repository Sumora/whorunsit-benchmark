"""ScrapeGraphAI: SearchGraph, its pipeline that searches the web for an answer and reads the pages it finds (three, its default). It looks for SearXNG on this computer, port 8080, only."""
import http.client, json, os, re, socketserver, sys, threading, urllib.parse
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from adapter import serve, question, form, read_answer
from http.server import BaseHTTPRequestHandler
from scrapegraphai.graphs import SearchGraph
CONFIG = {"llm": {"model": "openai/" + os.environ["BENCH_MODEL"], "api_key": os.environ["OPENAI_API_KEY"], "base_url": os.environ["OPENAI_BASE_URL"], "model_tokens": 128_000},
          "search_engine": "searxng", "verbose": False, "headless": True}

SHUT = re.compile(r"(^|\.)(linkedin|x|twitter|facebook|instagram|reddit|g2|capterra|trustpilot)\.com$")


class Door(BaseHTTPRequestHandler):
    """http://localhost:8080 leads to SEARXNG_URL."""
    def do_GET(self):
        to = urllib.parse.urlsplit(os.environ["SEARXNG_URL"].rstrip("/") + self.path)
        line = http.client.HTTPConnection(to.netloc, timeout=300); line.request("GET", to.path + "?" + to.query); said = line.getresponse(); body = said.read()
        if said.status == 200:              # one page that cannot be opened ends the whole graph, so websites that let no program in are left out and the next result moves up
            found = json.loads(body); found["results"] = [one for one in found["results"] if not SHUT.search(urllib.parse.urlsplit(one["url"]).netloc)]; body = json.dumps(found).encode()
        self.send_response(said.status); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(body)
    def log_message(self, *words): pass


if "localhost:8080" not in os.environ["SEARXNG_URL"]:
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    try: door = socketserver.ThreadingTCPServer(("127.0.0.1", 8080), Door)
    except OSError: door = None                 # one is open already
    if door: threading.Thread(target=door.serve_forever, daemon=True).start()


def ask(kind, website):
    it = SearchGraph(prompt=question(kind, website) + " " + form(kind), config=CONFIG)
    said = it.run()
    return dict(read_answer(said), pages=len(it.get_considered_urls() or []))


serve(ask)
