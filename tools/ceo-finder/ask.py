"""CEO Finder: a folder with its standalone_ceo_finder.py in CEO_FINDER. It takes a website, asks SearXNG up to seven questions and lets a model read the name out of the results. It names no page."""
import json, os, sys
sys.path[:0] = [os.path.join(os.path.dirname(__file__), ".."), os.environ.get("CEO_FINDER", "CEO-Finder")]; from adapter import serve
from standalone_ceo_finder import find_company_ceo


def ask(question, website):
    said = json.loads(find_company_ceo(website, os.environ["SEARXNG_URL"], "openai", os.environ["OPENAI_API_KEY"], os.environ["BENCH_MODEL"]))
    if said.get("error"): raise RuntimeError(said["error"])
    if not said.get("ceo_name") and not said.get("source_model"): raise RuntimeError("no question was answered: the search or the model is out of order")
    return dict(name=said["ceo_name"] or "", job="", source="")


serve(ask)
