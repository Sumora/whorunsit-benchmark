#!/usr/bin/env python3
"""A search door on your own computer: it answers like SearXNG and asks Linkup. Standard library only.

    LINKUP_API_KEY=... python3 door.py            then give the tools SEARXNG_URL=http://127.0.0.1:9010

Many open-source tools can search with SearXNG and with nothing you have a key for. This lets them all use the same good search.
Do you run a SearXNG of your own? Then you do not need this: give the tools its address (it must allow `format: json`).
The same words are asked once, whoever asks. Every search is one line in door.jsonl, without the words. DOOR_MOST=100 stops after 100 paid searches."""
import json, os, re, threading, time, urllib.error, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT, MOST = int(os.environ.get("DOOR_PORT", "9010")), int(os.environ.get("DOOR_MOST", "100"))
kept, locks, paid, lock = {}, {}, [0], threading.Lock()


def linkup(words):
    """-> results in SearXNG's form. `site:acme.com` becomes Linkup's own filter."""
    sites = re.findall(r"(?:^|\s)site:([\w.-]+)", words)
    plain = re.sub(r"(?:^|\s)site:\S+", " ", words).strip() or words
    body = {"q": plain[:380], "depth": "standard", "outputType": "searchResults", "includeImages": False, "maxResults": 10, **({"includeDomains": sites} if sites else {})}
    ask = urllib.request.Request("https://api.linkup.so/v1/search", json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + os.environ["LINKUP_API_KEY"], "Content-Type": "application/json", "User-Agent": "bench/1.0"})
    with urllib.request.urlopen(ask, timeout=30) as said:
        return form(json.load(said).get("results") or [])


def form(rows):
    return [{"url": one["url"], "title": one.get("name") or "", "content": " ".join(str(one.get("content") or "").split())[:1800], "engine": "linkup", "engines": ["linkup"],
             "category": "general", "score": 1 / place, "parsed_url": list(urllib.parse.urlparse(one["url"]))} for place, one in enumerate(rows, 1) if one.get("url")]


def search(words, page=1, ask=linkup):
    """-> status, answer"""
    empty = {"query": words, "results": [], "answers": [], "corrections": [], "infoboxes": [], "suggestions": [], "unresponsive_engines": []}
    if page > 1 or not words:
        return 200, empty                                           # Linkup has no second page
    with lock:
        own = locks.setdefault(words, threading.Lock())
    with own:
        if words not in kept:
            with lock:
                if paid[0] >= MOST:
                    return 402, {"error": "DOOR_MOST searches are used up"}
                paid[0] += 1
            try:
                kept[words] = ask(words)
            except (OSError, ValueError) as error:
                paid[0] -= 1
                note(status=502)
                return 502, {"error": f"the search is out of order: {error}"}
            note(status=200, results=len(kept[words]))
        return 200, {**empty, "number_of_results": len(kept[words]), "results": kept[words]}


def note(**what):
    with lock, open("door.jsonl", "a", encoding="utf-8") as file:
        file.write(json.dumps({"at": round(time.time(), 1), **what}) + "\n")


class Door(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        where = urllib.parse.urlsplit(self.path)
        asked = {key: value[0] for key, value in urllib.parse.parse_qs(where.query).items()}
        status, said = search(" ".join(asked.get("q", "").split()), int(asked.get("pageno") or 1)) if where.path.endswith("/search") else (200, {})
        body = json.dumps(said).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    if not os.environ.get("LINKUP_API_KEY"):
        raise SystemExit(__doc__)
    print(f"http://127.0.0.1:{PORT}  at most {MOST} paid searches")
    ThreadingHTTPServer(("127.0.0.1", PORT), Door).serve_forever()
