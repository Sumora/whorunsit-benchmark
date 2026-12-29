"""What anybody could write in an afternoon: one web search (Linkup, only pages of the window, 15 results with their text), then the picker of common.py. No other page is read."""
import json, urllib.parse
import common as c

def ask(website, w, line):
    firm = c.who(line, website)
    s, raw, _ = c.http(c.gate(line, "search?") + urllib.parse.urlencode({"query": f"{firm['name']} {website} news announcement"}), timeout=60)
    rows = json.loads(raw)
    if s != 200: return {"events": [], "raw": rows, "error": f"search {s}"}
    return {"events": c.pick(line, website, w, firm, rows), "raw": rows, "articles": len(rows), "error": ""}
