"""Vane (once Perplexica): its search API, web search, mode "speed" (its default). Start Vane first and give its address in VANE_URL."""
import json, os, sys, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from adapter import serve, question, form, read_answer
URL, MODE = os.environ.get("VANE_URL", "http://localhost:3000").rstrip("/"), os.environ.get("VANE_MODE", "speed")


def call(path, body=None):
    asked = urllib.request.Request(URL + path, body and json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(asked, timeout=300) as said: return json.load(said)


def pick(kind, wanted):
    """The model called `wanted`; for reading alike pages the first one there is."""
    some = [(p["id"], m["key"]) for p in call("/api/providers")["providers"] for m in p[kind]]
    provider, key = next((x for x in some if x[1] == wanted), None if kind == "chatModels" else some[0])
    return {"providerId": provider, "key": key}


def ask(kind, website):
    said = call("/api/search", {"chatModel": pick("chatModels", os.environ["BENCH_MODEL"]), "embeddingModel": pick("embeddingModels", os.environ.get("VANE_EMBEDDING", "")),
                                "optimizationMode": MODE, "sources": ["web"], "query": question(kind, website), "systemInstructions": form(kind), "stream": False})
    return dict(read_answer(said.get("message") or ""), pages=len(said.get("sources") or []))


serve(ask)
