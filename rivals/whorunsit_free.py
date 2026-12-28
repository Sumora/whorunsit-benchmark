"""whorunsit 0.1.0 as it is on PyPI, given only the website. The model is the one of its blind tests with the same settings (temperature 0, least thinking, 2,000 tokens),
asked at Google Cloud (Vertex) instead of the Gemini API, because that is the access we have; the price is the same. The access token is made at run time and kept in memory.
   <venv>/bin/python ours.py companies.csv out.jsonl"""
import csv, importlib.metadata, json, logging, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

assert importlib.metadata.version("whorunsit") == "0.1.0"
from whorunsit import whorunsit
from whorunsit.model import ANSWER_TOKENS, Model
run = lambda *a: subprocess.run(["gcloud", *a], capture_output=True, text=True).stdout.strip()
PROJECT, NAME = os.environ.get("GCP") or run("config", "get-value", "project"), "gemini/gemini-3.5-flash-lite"
KEPT = [0.0, ""]
def token():                                        # it lives an hour
    if os.environ.get("TOKEN_ON_STDIN"): KEPT[1] = KEPT[1] or sys.stdin.readline().strip(); return KEPT[1]
    if time.time() - KEPT[0] > 120: KEPT[:] = time.time(), run("auth", "print-access-token")
    return KEPT[1]
HEARD = []                                          # what the package says of trouble with the model
class Ear(logging.Handler):
    def emit(self, record): HEARD.append(record.getMessage())
logging.getLogger("whorunsit").addHandler(Ear())
class Vertex:
    service, keys = "Gemini", ()
    url = f"https://aiplatform.googleapis.com/v1/projects/{PROJECT}/locations/global/publishers/google/models/gemini-3.5-flash-lite:generateContent"
    headers = staticmethod(lambda key: {"Authorization": f"Bearer {key}", "X-Goog-User-Project": PROJECT})
    question = staticmethod(lambda model, system, user: {"systemInstruction": {"parts": [{"text": system}]}, "contents": [{"role": "user", "parts": [{"text": user}]}],
        "generationConfig": {"temperature": 0, "maxOutputTokens": ANSWER_TOKENS, "thinkingConfig": {"thinkingLevel": "MINIMAL"}}})
    @staticmethod
    def text(d):
        c = d["candidates"][0]
        return "".join(p.get("text", "") for p in c["content"]["parts"] if not p.get("thought")) if c.get("finishReason") == "STOP" else ""
    @staticmethod
    def tokens(d): u = d["usageMetadata"]; return u.get("promptTokenCount", 0), u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)
def model():
    m = Model(NAME, token()); m._provider = Vertex; return m
def one(site):
    for n, wait in enumerate((0, 5, 20)):              # two more tries, only after a technical error of the model service
        time.sleep(wait); HEARD.clear(); m = model(); a = whorunsit(site, model=m); d = a.as_dict()
        if "Gemini" not in (d["why"] or "") + " ".join(HEARD): break
    unread = (d["why"] or "").startswith("the website could not be read")
    return dict(system="whorunsit", website=site, name=d["name"] or None, title=d["job"], level=d["level"], but=d["but"], why=d["why"], readable=not unread, pages=[p["url"] for p in d["pages"]], trouble=list(HEARD), usd=d["cents"] / 100, sec=d["seconds"], tries=n + 1, at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
if __name__ == "__main__":
    table, path = sys.argv[1:]; spent = 0.0
    done = {json.loads(l)["website"] for l in open(path)} if os.path.exists(path) else set()
    todo = [r["website"] for r in csv.DictReader(open(table)) if r["website"] not in done]
    with open(path, "a") as out, ThreadPoolExecutor(1) as pool:
        for x in pool.map(one, todo):
            spent += x["usd"]; out.write(json.dumps(x, ensure_ascii=False) + "\n"); out.flush()
            if os.environ.get("V"): print(x["website"], x["name"], "|", x["title"], x["level"], x["but"], x["why"], x["usd"], x["sec"])
    print(len(todo), "asked,", round(spent, 5), "dollars")
