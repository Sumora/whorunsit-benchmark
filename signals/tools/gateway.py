"""The one place that has the keys. The tools under test get no key: they ask here, and here is counted.

    GET  /<tool>/<website>/search?query=...            Linkup, only pages of the window; at most LIMIT[tool] different searches for a company
    POST /<tool>/<website>/v1/chat/completions         the small model, for everybody the same one
    GET  /<tool>/<website>/start                       a new try: its searches are counted from nought
    GET  /<tool>/<website>/bill                        searches, dollars, tokens

Settings: BENCH_UNTIL, BENCH_DAYS, BENCH_LINKUP_MOST (all searches together), BENCH_LEDGER (a file), LINKUP_API_KEY, GOOGLE_SERVICE_ACCOUNT or GEMINI_API_KEY."""
import collections, http.server, json, os, sys, threading, time, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c

W = c.Window(os.environ["BENCH_UNTIL"], int(os.environ.get("BENCH_DAYS", 30)))
LIMIT = {"plain": 1, "gpt-researcher": int(os.environ.get("BENCH_GPTR_SEARCHES", 4)), "smolagents": 2}
ALL, LEDGER = int(os.environ.get("BENCH_LINKUP_MOST", 0)), os.environ["BENCH_LEDGER"]
bills, cache, lock, spent = collections.defaultdict(lambda: {"searches": 0, "read": 0, "written": 0, "calls": 0, "try": 0, "failed": 0, "empty": 0}), {}, threading.Lock(), [0]
if os.path.exists(LEDGER): spent[0] = sum(json.loads(l).get("searches", 0) for l in open(LEDGER))


def signer():
    if key := os.environ.get("GEMINI_API_KEY"):
        return "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", "", lambda: {"Authorization": f"Bearer {key}"}
    from google.auth.transport.requests import Request
    from google.oauth2.service_account import Credentials
    a = os.environ["GOOGLE_SERVICE_ACCOUNT"]; info = json.loads(a if a.startswith("{") else open(a).read())
    cred, l = Credentials.from_service_account_info(info, scopes=["https://www.googleapis.com/auth/cloud-platform"]), threading.Lock()
    def sign():
        with l:
            if not cred.valid: cred.refresh(Request())
        return {"Authorization": f"Bearer {cred.token}"}
    return f"https://aiplatform.googleapis.com/v1/projects/{info['project_id']}/locations/global/endpoints/openapi/chat/completions", "google/", sign
URL, PREFIX, SIGN = signer()


def note(**x):
    with lock, open(LEDGER, "a") as f: f.write(json.dumps({"at": time.strftime("%FT%TZ", time.gmtime()), **x}) + "\n")


def search(tool, site, q):
    line, q = f"{tool}/{site}", " ".join(q.split())[:380]
    if (line, q) in cache: return 200, cache[line, q]
    with lock:
        if bills[line]["try"] >= LIMIT.get(tool, 0): return 429, {"error": "the search budget for this question is used up"}
        if spent[0] >= ALL:
            bills[line]["empty"] = 1; return 402, {"error": "the search budget of the whole test is used up"}
        bills[line]["searches"] += 1; bills[line]["try"] += 1; spent[0] += 1
    s, raw, _ = c.http("https://api.linkup.so/v1/search", {"q": q, "depth": "fast", "outputType": "searchResults", "includeImages": False, "maxResults": 15, "fromDate": str(W.since), "toDate": str(W.until)},
                       {"Authorization": f"Bearer {os.environ['LINKUP_API_KEY']}"}, 30)
    note(tool=tool, website=site, searches=1, status=s)
    if s != 200:
        with lock: bills[line]["searches"] -= 1; bills[line]["try"] -= 1; bills[line]["failed"] += 1
        return 503, {"error": f"search {s}"}
    rows = [{"url": r.get("url", ""), "title": r.get("name", ""), "date": str(c.a_day(r.get("publishedAt")) or ""), "text": " ".join(str(r.get("content") or "").split())[:4000]} for r in json.loads(raw).get("results", [])]
    cache[line, q] = rows
    return 200, rows


def chat(line, body):
    body = {k: v for k, v in body.items() if k in ("messages", "temperature", "max_tokens", "max_completion_tokens", "response_format", "tools", "tool_choice", "stop", "top_p", "stream", "stream_options")}
    stream = body.pop("stream", False); body.pop("stream_options", None)
    if "max_completion_tokens" in body: body["max_tokens"] = body.pop("max_completion_tokens")
    body |= {"model": PREFIX + c.MODEL, "reasoning_effort": "minimal"}
    for turn in range(5):
        s, raw, _ = c.http(URL, body, SIGN(), 120)
        if s not in (0, 429, 500, 502, 503, 504): break
        time.sleep(2 ** turn)
    d = json.loads(raw) if s == 200 else {"error": {"message": raw.decode("utf-8", "replace")[:600]}}
    u = d.get("usage") or {}; read, written = u.get("prompt_tokens", 0), max(0, u.get("total_tokens", 0) - u.get("prompt_tokens", 0))
    with lock: b = bills[line]; b["read"] += read; b["written"] += written; b["calls"] += 1; b["failed"] += s in (0, 429, 500, 502, 503, 504)
    note(line=line, read=read, written=written, status=s)
    return s or 502, d, stream


class Gate(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *_): pass
    def say(self, status, x, kind="application/json"):
        raw = x if isinstance(x, bytes) else json.dumps(x).encode()
        self.send_response(status); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        u = urllib.parse.urlsplit(self.path); tool, site, what = (u.path.strip("/").split("/") + ["", "", ""])[:3]
        if what == "search":
            s, rows = search(tool, site, urllib.parse.parse_qs(u.query).get("query", [""])[0])
            if tool == "gpt-researcher":        # its "custom" search wants a list of {url, raw_content}
                rows = [{"url": r["url"], "raw_content": f"{r['title']}\nPublished: {r['date']}\n{r['text']}"} for r in rows] if s == 200 else []; s = 200
            return self.say(s, rows)
        b = bills[f"{tool}/{site}"]
        if what == "start":
            with lock: b["try"] = b["failed"] = 0
        self.say(200, {**b, "usd_model": round((b["read"] * c.PRICE[0] + b["written"] * c.PRICE[1]) / 1e6, 6), "usd_search": round(b["searches"] * c.SEARCH_USD, 4), "all_searches": spent[0]})
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); tool, site = self.path.strip("/").split("/")[:2]
        s, d, stream = chat(f"{tool}/{site}", body)
        if stream and s == 200:                 # some tools only read streams: the whole answer as one piece
            ch = d["choices"][0]; m = ch["message"]; delta = {"role": "assistant", "content": m.get("content") or ""}
            if m.get("tool_calls"): delta["tool_calls"] = [{**t, "index": i} for i, t in enumerate(m["tool_calls"])]
            one = {**d, "object": "chat.completion.chunk", "choices": [{"index": 0, "delta": delta, "finish_reason": ch.get("finish_reason") or "stop"}]}
            return self.say(200, b"data: " + json.dumps(one).encode() + b"\n\ndata: [DONE]\n\n", "text/event-stream")
        self.say(s, d)


if __name__ == "__main__":
    print("gateway up, window", W, "searches so far", spent[0], flush=True)
    http.server.ThreadingHTTPServer(("127.0.0.1", int(c.GATE.rsplit(":", 1)[1])), Gate).serve_forever()
