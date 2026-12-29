"""The smallest tool there is, to copy: it takes the first name in schema.org data on the front page that is called a founder."""
import os, re, sys, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from adapter import serve


def ask(question, website):
    if question != "people":
        return {}
    url = f"https://{website}/"
    page = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=15).read(500_000).decode("utf-8", "replace")
    found = re.search(r'"founder"\s*:\s*\[?\s*\{[^}]*?"name"\s*:\s*"([^"]{3,60})"', page)
    return {"name": found[1], "job": "founder", "source": url} if found else {}


serve(ask)
