"""One door to the model for every tool of the test: speaks OpenAI's API on this side and Google Cloud (Vertex) on the other, so that
no tool ever sees our key, all get the same model with the same thinking setting, and what each one spends is counted.
    POST /<tool>/v1/chat/completions     POST /<tool>/v1/embeddings     GET /<tool>/search?q=...  (answers like SearXNG, asks Linkup, and counts)
Every call is one line in /log/calls.jsonl: time, tool, kind, tokens, dollars, status. No text is kept."""
import json, os, threading, time, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from google.auth.transport.requests import Request
from google.oauth2.service_account import Credentials
C = Credentials.from_service_account_file("/key.json", scopes=["https://www.googleapis.com/auth/cloud-platform"])
P, MODEL = C.project_id, "google/gemini-3.5-flash-lite"; READ, WRITTEN, EMBED = .30e-6, 2.50e-6, .15e-6
BASE = f"https://aiplatform.googleapis.com/v1/projects/{P}/locations/global/"
import collections, re, urllib.parse
ONE, KEPT, HIS, FOUND, MOST = {}, {}, collections.defaultdict(set), collections.Counter(), json.loads(os.environ.get("MOST") or "{}")        # MOST: how many searches each tool may use
open("/log/calls.jsonl", "a").close()
for l in open("/log/calls.jsonl"):
    if json.loads(l).get("search_usd"): FOUND[json.loads(l)["tool"]] += 1
L, LOG = threading.Lock(), open("/log/calls.jsonl", "a", buffering=1); CAP = float(os.environ.get("CAP", "4.5")); SPENT = [0.0]
for l in open("/log/calls.jsonl"): SPENT[0] += json.loads(l).get("usd", 0)
def token():
    with L:
        if not C.valid: C.refresh(Request())
        return C.token
def note(**k):
    with L: SPENT[0] += k.get("usd", 0); LOG.write(json.dumps(dict(t=round(time.time(), 2), **k)) + "\n")
def signed(m):
    """Gemini 3 wants its own thought signature back with every tool call; clients made for OpenAI drop it. Google's documented stand-in goes in where it is missing."""
    for x in m:
        for n, c in enumerate(x.get("tool_calls") or []):
            if n == 0 and not ((c.get("extra_content") or {}).get("google") or {}).get("thought_signature"): c["extra_content"] = {"google": {"thought_signature": "skip_thought_signature_validator"}}
class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"
    def log_message(self, *a): pass
    def out(self, s, b, kind="application/json"):
        self.send_response(s); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        tool, _, rest = self.path.lstrip("/").partition("/")
        if self.server.server_port != 9000: tool, rest = OWN[self.server.server_port], self.path.lstrip("/")
        if rest.startswith("v1/models"): return self.out(200, json.dumps({"object": "list", "data": [{"id": MODEL, "object": "model"}, {"id": "gemini-embedding-001", "object": "model"}]}).encode())
        if rest and not rest.startswith(("search", "config", "healthz")): return self.out(404, b"{}")
        if not rest.startswith("search"): return self.out(200, b"{}")
        f = {k: v[0] for k, v in urllib.parse.parse_qs(urllib.parse.urlsplit(rest).query).items()}; words = " ".join(f.get("q", "").split())
        if int(f.get("pageno") or 1) > 1: note(tool=tool, kind="search", status=200, results=0, page=f["pageno"]); return self.out(200, json.dumps({"query": words, "results": []}).encode())      # Linkup has no second page
        key = words
        with ONE.setdefault(key, threading.Lock()):         # the same words are sent out and paid once, whoever asks: everybody gets the same results
            if key not in KEPT:
                if FOUND[tool] >= MOST.get(tool, 0): note(tool=tool, kind="search", status=402); return self.out(402, b'{"error": "the searches of this tool are used up"}')
                FOUND[tool] += 1; sites = re.findall(r"(?:^|\s)site:([\w.-]+)", words); plain = re.sub(r"(?:^|\s)site:\S+", " ", words).strip() or words
                body = {"q": plain[:380], "depth": "standard", "outputType": "searchResults", "includeImages": False, "maxResults": 10, **({"includeDomains": sites} if sites else {})}; t = time.time()
                for w in (0, 2, 6):
                    time.sleep(w)
                    try:
                        with urllib.request.urlopen(urllib.request.Request("https://api.linkup.so/v1/search", json.dumps(body).encode(), {"Authorization": "Bearer " + os.environ["LINKUP_API_KEY"], "Content-Type": "application/json", "User-Agent": "bench/1.0"}), timeout=30) as r: s, d = 200, json.load(r); break
                    except urllib.error.HTTPError as e: s, d = e.code, {}
                    except Exception as e: s, d = 502, {}
                    if s in (400, 401, 402, 403): break
                R = [{"url": x["url"], "title": x.get("name") or "", "content": " ".join(str(x.get("content") or "").split())[:1800], "engine": "linkup", "engines": ["linkup"], "category": "general", "score": 1.0 / n, "parsed_url": list(urllib.parse.urlparse(x["url"]))} for n, x in enumerate(d.get("results") or [], 1) if x.get("url")]
                note(tool=tool, kind="search", status=s, results=len(R), search_usd=.005 if s == 200 else 0, took=round(time.time() - t, 2))
                if s != 200: FOUND[tool] -= 1; return self.out(502, b'{"error": "the search is out of order"}')
                KEPT[key] = json.dumps({"query": words, "number_of_results": len(R), "results": R, "answers": [], "corrections": [], "infoboxes": [], "suggestions": [], "unresponsive_engines": []}).encode()
            else: note(tool=tool, kind="again", status=200, shared=key not in HIS[tool])
            HIS[tool].add(key)
        self.out(200, KEPT[key])
    def do_POST(self):
        tool, _, rest = self.path.lstrip("/").partition("/"); q = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        if SPENT[0] > CAP: return self.out(402, b'{"error":{"message":"the money of this test is spent"}}')
        if rest.endswith("embeddings"):
            T = q["input"] if isinstance(q["input"], list) else [q["input"]]; V = [None] * len(T); used = [0]
            def one(i):
                b = {"instances": [{"content": T[i] if isinstance(T[i], str) else str(T[i])}], "parameters": {"outputDimensionality": q.get("dimensions") or 768}}
                for w in (0, 2, 6):
                    time.sleep(w)
                    try:
                        with urllib.request.urlopen(urllib.request.Request(BASE + "publishers/google/models/gemini-embedding-001:predict", json.dumps(b).encode(), {"Authorization": "Bearer " + token(), "Content-Type": "application/json"}), timeout=60) as r: e = json.load(r)["predictions"][0]["embeddings"]
                        V[i] = e["values"]; used[0] += int(e.get("statistics", {}).get("token_count", 0)); return
                    except Exception as x: last[0] = str(x)
            last = [""]; from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(8) as p: list(p.map(one, range(len(T))))
            if None in V: note(tool=tool, kind="embed", status=502, why=last[0][:100]); return self.out(502, json.dumps({"error": {"message": last[0]}}).encode())
            if q.get("encoding_format") == "base64":
                import base64, struct; V = [base64.b64encode(struct.pack(f"<{len(v)}f", *v)).decode() for v in V]
            note(tool=tool, kind="embed", status=200, read=used[0], usd=used[0] * EMBED)
            return self.out(200, json.dumps({"object": "list", "model": q.get("model"), "data": [{"object": "embedding", "index": i, "embedding": v} for i, v in enumerate(V)], "usage": {"prompt_tokens": used[0], "total_tokens": used[0]}}).encode())
        q["model"] = MODEL; q["reasoning_effort"] = "minimal"; signed(q.get("messages") or [])
        for k in ("parallel_tool_calls", "store", "metadata", "user", "service_tier", "verbosity", "prompt_cache_key"): q.pop(k, None)
        wanted = (q.get("stream_options") or {}).get("include_usage")
        if q.get("stream"): q["stream_options"] = {"include_usage": True}
        for w in (0, 3, 10):                # only when Google is busy
            time.sleep(w)
            try: r = urllib.request.urlopen(urllib.request.Request(BASE + "endpoints/openapi/chat/completions", json.dumps(q).encode(), {"Authorization": "Bearer " + token(), "Content-Type": "application/json"}), timeout=180); s = 200; break
            except urllib.error.HTTPError as e: s, b = e.code, e.read()
            except Exception as e: s, b = 502, json.dumps({"error": {"message": str(e)}}).encode()
            if s not in (429, 500, 502, 503, 504): break
        if s != 200: note(tool=tool, kind="chat", status=s, why=b[:300].decode("utf8", "replace")); return self.out(s, b)
        def bill(u): u = u or {}; a, z = u.get("prompt_tokens", 0), max(u.get("completion_tokens", 0), u.get("total_tokens", 0) - u.get("prompt_tokens", 0)); note(tool=tool, kind="chat", status=200, read=a, written=z, usd=a * READ + z * WRITTEN)
        if not q.get("stream"): b = r.read(); bill(json.loads(b).get("usage")); return self.out(200, b)
        self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.end_headers(); use = {}
        try:
            for line in r:
                if line.startswith(b"data: {"):
                    try: d = json.loads(line[6:]); use = d.get("usage") or use
                    except ValueError: d = {"choices": 1}
                    if not d.get("choices") and not wanted: continue        # the bill at the end, which this tool did not ask for
                self.wfile.write(line); self.wfile.flush()
        finally: bill(use)
OWN = {9010: "local-deep-research"}         # this one looks for SearXNG at the root of an address, so it gets a door of its own
for port in OWN: threading.Thread(target=ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever, daemon=True).start()
ThreadingHTTPServer(("0.0.0.0", 9000), H).serve_forever()
