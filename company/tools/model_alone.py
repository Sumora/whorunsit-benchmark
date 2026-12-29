"""No tool at all: the same small language model is asked what it remembers of the website. Says how much the pages and the searches are worth."""
import json, urllib.request
from common import FACTS, GATE, QUESTION, SHAPE, Technical, run
def ask(website):
    q = {"model": "gemini-3.5-flash-lite", "temperature": 0, "messages": [{"role": "user", "content": f"The website is {website}. {QUESTION} You cannot open pages: answer only what you know of this company, and leave the rest empty.\n" + "\n".join(f"{k}: {v}" for k, v in FACTS.items())}],
         "response_format": {"type": "json_schema", "json_schema": {"name": "company", "schema": SHAPE}}}
    try: d = json.loads(urllib.request.urlopen(urllib.request.Request(GATE + "/model/v1/chat/completions", json.dumps(q).encode(), {"Content-Type": "application/json"}), timeout=60).read())
    except OSError as e: raise Technical(str(e))
    return json.loads(d["choices"][0]["message"]["content"])
if __name__ == "__main__": run("model-alone", ask)
