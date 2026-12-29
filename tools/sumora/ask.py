"""Sumora Free API's finder, from its public repository. The same program with another search is tools/sumora-searxng."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from adapter import serve
from people_finder import Finder
finder = Finder.from_env()              # GEMINI_API_KEY or GOOGLE_SERVICE_ACCOUNT, and one search: LINKUP_API_KEY, SEARXNG_URL, ...


def ask(question, website):
    said = finder.find(website)
    if said.trouble and not said.name: raise RuntimeError(said.trouble)
    return dict(name=said.name, job=said.job, source=said.source, sure=said.level, searches=said.searches, usd=said.cost_usd) if said else dict(searches=said.searches, usd=said.cost_usd, why=said.why)


serve(ask)
