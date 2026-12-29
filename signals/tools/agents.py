"""Starts an agent in the sandbox and brings its report into the common form."""
import json, os, subprocess
import common as c

def agent(script, venv, seconds):
    def ask(website, w, line):
        b = os.environ["BENCH"]
        try: p = subprocess.run(["sh", f"{b}/tools/sandbox.sh", f"{b}/{venv}/bin/python", f"{b}/tools/{script}", website, str(w.until), str(w.days), line], capture_output=True, text=True, timeout=seconds)
        except subprocess.TimeoutExpired: return {"events": [], "raw": "", "error": f"no answer in {seconds} seconds"}
        if "@@REPORT@@" not in p.stdout: return {"events": [], "raw": p.stdout[-1500:], "error": p.stderr[-600:] or "no report"}
        report = json.loads(p.stdout.rsplit("@@REPORT@@", 1)[1])
        return {"events": c.copy_out(f"bench/{line.split('/')[1]}", website, w, report), "raw": report, "error": ""}       # bringing it into form is our cost, not theirs
    return ask
smolagents, gpt_researcher = agent("smol.py", "v-smol", 300), agent("gptr.py", "v-gptr", 420)
