"""Local Deep Research: quick_summary() with its default settings and strategy, SearXNG as the search (its own default). It writes prose; read_answer() takes the name out of it."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from adapter import serve, question, read_answer
from local_deep_research.api import quick_summary
from local_deep_research.api.settings_utils import create_settings_snapshot
SETTINGS = create_settings_snapshot(provider="openai_endpoint", api_key=os.environ["OPENAI_API_KEY"], overrides={
    "llm.model": os.environ["BENCH_MODEL"], "llm.openai_endpoint.url": os.environ["OPENAI_BASE_URL"], "llm.openai_endpoint.api_key": os.environ["OPENAI_API_KEY"],
    "search.tool": "searxng", "search.engine.web.searxng.default_params.instance_url": os.environ["SEARXNG_URL"],
    "search.engine.web.searxng.default_params.result_format": os.environ.get("SEARXNG_FORMAT", "html")})


def ask(kind, website):
    said = quick_summary(question(kind, website), settings_snapshot=SETTINGS, search_tool="searxng", programmatic_mode=True)
    if said.get("error"): raise RuntimeError(str(said["error"]))
    return dict(read_answer(said.get("summary") or ""), pages=len(said.get("sources") or []))


serve(ask)
