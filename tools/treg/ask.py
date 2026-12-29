"""Treg, people search: website and a list of titles, 5 rows, strict filters, at most 6 cents a call; when that names nobody, once more with a second list.
Three of its sources are left out: LeadMagic forbids benchmarks, QuickEnrich forbids programs, and of GetLeads.io we found no terms. tools/pick.py takes one person out of the rows."""
import json, os, sys, urllib.request, urllib.error
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from adapter import serve
from pick import TITLES, SECOND, pick
STOP = float(os.environ.get("TREG_STOP_AT", "0.02"))            # dollars: with less credit than this it asks nothing more


def call(path, body=None, **headers):
    asked = urllib.request.Request("https://treg.to" + path, body and json.dumps(body).encode(), {"Content-Type": "application/json", "User-Agent": "bench/1.0", "X-Treg-Token": os.environ["TREG_TOKEN"], **headers})
    try:
        with urllib.request.urlopen(asked, timeout=90) as said: return said.status, dict((k.lower(), v) for k, v in said.headers.items()), json.load(said)
    except urllib.error.HTTPError as error:
        if error.code in (408, 409, 425, 429) or error.code >= 500: raise
        return error.code, dict((k.lower(), v) for k, v in error.headers.items()), {}


def ask(question, website):
    if call("/billing")[2]["balance_micro"] / 1e6 < STOP: return {"stop": "the credit is used up"}
    usd = 0.0
    for titles in (TITLES, SECOND):
        status, headers, said = call("/call/treg.people.search:flash", {"company_domain": website, "title": titles, "limit": 5}, **{"X-Treg-Route-Max-Cost": "0.06", "X-Treg-Route-Strict-Filters": "1", "X-Treg-Route-Exclude": "leadmagic,quickenrich,getleadsio"})
        usd += int(headers.get("x-treg-cost-micro") or 0) / 1e6
        if (said.get("_treg") or {}).get("incomplete"): raise RuntimeError("Treg says: incomplete")
        rows = [dict(name=p.get("name"), title=p.get("title"), company=p.get("company"), domain=p.get("company_domain")) for p in (said.get("output") or {}).get("people") or []]
        if found := pick(rows, website): return dict(name=found["name"], job=found["title"], source="", usd=round(usd, 6))
    return dict(usd=round(usd, 6))


serve(ask)
