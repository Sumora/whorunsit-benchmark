"""What every tool of this benchmark needs: `serve(ask)`. Standard library only, Python 3.10 or newer.

A tool is a small program. It says {"ready": true}, then reads one question a line and answers each with one line:

    in    {"question": "people", "website": "acme.com"}
    out   {"name": "Ada Byron", "job": "CEO", "source": "https://acme.com/about"}         or {} when it finds nobody

`people` wants name, job, source. `company` wants {"facts": {"town": {"value": "Paris", "source": "https://..."}, ...}}.
`signals` wants {"events": [{"what": "...", "date": "2026-12-20", "source": "https://..."}, ...]}.
Anything else you add (sure, usd, searches) is kept beside the answer. When the tool breaks, raise: that is not the same as finding nobody.
{"stop": "why"} says that it cannot go on at all, for example without credit; that company is then not counted for it.
You write it in any language you like; in Python this file does the talking and you only write `ask(question, website)`."""
import json, os, re, sys, traceback, urllib.request


def serve(ask):
    out = os.fdopen(os.dup(1), "w", buffering=1)            # our answers go here ...
    os.dup2(2, 1); sys.stdout = sys.stderr                  # ... and whatever the tool prints goes to stderr
    out.write('{"ready": true}\n')
    for line in sys.stdin:
        asked = json.loads(line)
        try:
            said = ask(asked["question"], asked["website"]) or {}
        except Exception as error:
            traceback.print_exc()
            said = {"error": f"{type(error).__name__}: {error}"[:300]}
        out.write(json.dumps(said, ensure_ascii=False) + "\n")


# For tools that take any question in plain words. All of them get exactly these words. The first line is short on purpose: many tools send it to
# a web search as it is, and a search engine does not need our wishes about the form.
QUESTIONS = {"people": "Who is the CEO, managing director, owner or founder who runs the company with the website {website} today?"}
FORMS = {"people": """Name the one person in the top job: full name, job, and the address of the web page that says so. Do not guess: if no source names this person, leave the name empty. \
Answer only with this JSON: {"name": "...", "job": "...", "source": "https://..."}"""}


def question(kind, website):
    if kind not in QUESTIONS:
        raise NotImplementedError(f"there are no words for the question {kind!r} yet: add them in tools/adapter.py")
    return QUESTIONS[kind].format(website=website)


def form(kind):
    return FORMS[kind]


def read_answer(text):
    """The JSON out of what the tool wrote. When it wrote prose instead, the same small model reads the name out of it, the same way for every tool."""
    print("SAID", json.dumps(text, ensure_ascii=False)[:5000], file=sys.stderr, flush=True)
    said = _find(text)
    if said is not None:
        return _clean(said)
    text = text if isinstance(text, str) else json.dumps(text, ensure_ascii=False)
    if not text.strip():
        return {}
    said = _find(chat("A tool was asked who runs a company. Below is what it wrote. Which one person does it name in the top job? Use nothing but this text. "
                      'Answer only with JSON: {"name": "", "job": "", "source": ""}. If it names nobody, or says it could not find the person, leave name empty.\n\n' + text[:20_000]))
    return dict(_clean(said), read_from_prose=True) if said else {}


def _find(said):
    """The last object with a "name" in it, however deep it lies: in objects, in lists, in text between other text."""
    if isinstance(said, dict):
        if "name" in said and not isinstance(said["name"], (dict, list)):
            return said
        said = list(said.values())
    if isinstance(said, list):
        return next((found for found in map(_find, reversed(said)) if found is not None), None)
    if isinstance(said, str):
        for some in reversed(re.findall(r"\{[^{}]*\}", said)):
            try:
                found = _find(json.loads(some))
            except ValueError:
                continue
            if found is not None:
                return found
    return None


def _clean(said):
    said = {key: str(said.get(key) or "").strip() for key in ("name", "job", "source")}
    page = re.search(r"https?://[^\s\"'<>)\]]+", said["source"])
    said["source"] = page[0] if page else ""
    if said["name"].lower() in ("", "...", "nobody", "none", "null", "unknown", "n/a", "not found", "not specified"):
        return {}
    return said


def chat(text):
    """One question to any model that speaks OpenAI's chat completions: OPENAI_BASE_URL, OPENAI_API_KEY, BENCH_MODEL."""
    ask = urllib.request.Request(os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/") + "/chat/completions",
        json.dumps({"model": os.environ["BENCH_MODEL"], "temperature": 0, "messages": [{"role": "user", "content": text}]}).encode(),
        {"Authorization": "Bearer " + os.environ.get("OPENAI_API_KEY", ""), "Content-Type": "application/json"})
    with urllib.request.urlopen(ask, timeout=90) as said:
        return json.load(said)["choices"][0]["message"]["content"] or ""
