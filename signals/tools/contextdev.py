"""Context.dev, news search for one company by its website (POST /news/search, docs.context.dev), called through Monid, which resells it at the same price.
Set-up: entity = domain, the date window, newest first (its default), 20 articles; then the picker of common.py, because it gives articles and the question is about events.
Time: Monid's own clock for the question (created to completed) and our picker, without our waiting between looks.
Its terms, section 5: "You may test, evaluate, and benchmark the Services [...] and you may publish or share the results"."""
import datetime as dt, json, os, time
import common as c

API, LIMIT = "https://api.monid.ai", int(os.environ.get("BENCH_CONTEXT_ARTICLES", 20))
def monid(path, body=None):
    h = {"Authorization": f"Bearer {os.environ['MONID_KEY']}"}
    for turn in range(6):
        s, raw, _ = c.http(API + path, body, h, 60)
        if s != 429: break
        time.sleep(15)
    try: return s, json.loads(raw)
    except ValueError: return s, {"error": raw[:200].decode("utf-8", "replace")}
def ms(day): return int(dt.datetime(day.year, day.month, day.day, tzinfo=dt.timezone.utc).timestamp() * 1000)
def clock(d):
    try: return (dt.datetime.fromisoformat(d["completedAt"]) - dt.datetime.fromisoformat(d["createdAt"])).total_seconds()
    except (KeyError, TypeError, ValueError): return 0
def ask(website, w, line):
    body = {"searchBy": {"type": "entity", "entity": {"type": "domain", "domain": website}}, "filterBy": {"date": {"from": ms(w.since), "to": ms(w.until) + 86_399_999}}, "limit": LIMIT}
    began = time.monotonic(); s, d = monid("/v1/run", {"provider": "context.dev", "endpoint": "/news/search", "input": {"body": body}})
    t = time.monotonic(); wait = 1.5
    while d.get("status") in ("READY", "RUNNING", "PENDING", "QUEUED") and time.monotonic() - t < 120:
        time.sleep(wait); wait = min(6, wait * 1.4); s, d = monid(f"/v1/runs/{d.get('runId') or d.get('id')}")
    asked = time.monotonic() - began; its = clock(d)
    out = d.get("output") or d.get("result") or {}
    out = out.get("body", out) if isinstance(out, dict) else {}
    rows = next((out[k] for k in ("articles", "results", "data", "news") if isinstance(out.get(k), list)), None) if isinstance(out, dict) else None
    if rows is None: return {"events": [], "raw": d, "error": f"HTTP {s} {str(d.get('error') or d.get('message') or d.get('status'))[:200]}"}
    arts = [{"title": r.get("headline") or r.get("title") or "", "text": r.get("description") or "", "url": r.get("url") or "", "date": r.get("published_at") or r.get("publishedAt") or r.get("date") or ""} for r in rows]
    ev = c.pick(line, website, w, {**c.who(line, website)}, arts) if arts else []
    return {"events": ev, "raw": d, "articles": len(arts), "error": "", "usd": (d.get("cost") or {}).get("value", 0), "own_seconds": its, "waited": max(0, asked - its) if its else 0}
