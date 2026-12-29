"""python run.py companies.csv out/ --until 2026-12-30 [--days 30] [--tools a,b]      all tools side by side, each one company after the other
Asks once; again (twice at most) only after a technical error. What is done stays done: start it again and it goes on."""
import argparse, concurrent.futures, csv, json, os, time
import common as c
import agents, contextdev, gdelt, plain, predictleads, sumora

TOOLS = {"sumora": sumora.ask, "context.dev": contextdev.ask, "gdelt": gdelt.ask, "gpt-researcher": agents.gpt_researcher, "smolagents": agents.smolagents, "plain": plain.ask, "predictleads": predictleads.ask}
LINES = {"gpt-researcher": 3, "smolagents": 2}          # so many companies at once, for the slow ones

def one(tool, site, w, path):
    bill = lambda what="bill": json.loads(c.http(c.gate(f"{tool}/{site}", what))[1])
    for turn in range(3):
        bill("start")
        began, t = time.strftime("%FT%TZ", time.gmtime()), time.monotonic()
        try: a = TOOLS[tool](site, w, f"{tool}/{site}")
        except Exception as e: a = {"events": [], "raw": "", "error": f"{type(e).__name__}: {str(e)[:200]}"}
        a["seconds"] = round(time.monotonic() - t - a.pop("waited", 0), 2)
        b = bill()
        if b["empty"]: return print("STOPPED", tool, site, "not asked: the search budget of the whole test is used up", flush=True)          # not written down, so it is still to do
        if b["failed"] and not a["error"]: a["error"] = f"{b['failed']} failed searches or model calls that the tool did not report"          # never count our line's failure as "nothing found"
        if not a["error"]: break
        time.sleep(5)
    bill = bill()
    a = {"tool": tool, "website": site, "began": began, "tries": turn + 1, "searches": a.pop("searches", bill["searches"]), "usd_service": a.get("usd", 0) if tool != "sumora" else 0, "usd_own": a["usd"] if tool == "sumora" else round(bill["usd_model"] + bill["usd_search"], 6), "tokens": [bill["read"], bill["written"]], **a}
    with open(path, "a") as f: f.write(json.dumps(a, ensure_ascii=False) + "\n")
    print(f"{began[11:19]} {tool:15} {site:28} {len(a['events'])} events {a['seconds']:6.1f} s  {a['searches']} searches {('ERROR ' + a['error'][:120].replace(chr(10), ' ')) if a['error'] else ''}", flush=True)

def main():
    p = argparse.ArgumentParser(); p.add_argument("companies"); p.add_argument("out"); p.add_argument("--until", required=True); p.add_argument("--days", type=int, default=30); p.add_argument("--tools", default=",".join(t for t in TOOLS if t != "predictleads")); o = p.parse_args()
    w = c.Window(o.until, o.days); assert o.until == time.strftime('%F', time.gmtime()), 'the window has to end today (UTC): our own tool cannot be asked about another day'; sites = [r["website"] for r in csv.DictReader(open(o.companies, encoding="utf-8"))]; os.makedirs(o.out, exist_ok=True)
    def line(tool):
        path = f"{o.out}/{tool}.jsonl"; done = {json.loads(l)["website"] for l in open(path)} if os.path.exists(path) else set()
        with concurrent.futures.ThreadPoolExecutor(LINES.get(tool, 1)) as pool: list(pool.map(lambda s: one(tool, s, w, path), [s for s in sites if s not in done]))
    tools = o.tools.split(",")
    with concurrent.futures.ThreadPoolExecutor(len(tools)) as pool: list(pool.map(line, tools))
if __name__ == "__main__": main()
