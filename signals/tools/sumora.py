"""Sumora Free API, the open-source finder (github.com/Sumora/people-api, finder/src/signal_finder), run from its code at the commit in RULE.md.
Search: Linkup. Model: its own default. Its own count of searches and cost."""
import json, os, re, subprocess
import common as c

HOME = os.environ.get("SUMORA_FINDER", "ours/finder")           # a checkout, with a .venv that has it installed
def ask(website, w, line):
    env = {k: os.environ[k] for k in ("LINKUP_API_KEY", "GOOGLE_SERVICE_ACCOUNT", "GEMINI_API_KEY", "PATH", "HOME") if k in os.environ} | {"PEOPLE_FINDER_SEARCH": "linkup", "PYTHONPATH": "src"}
    p = subprocess.run([f"{HOME}/.venv/bin/python", "-m", "signal_finder", website, "--days", str(w.days), "--json"], capture_output=True, text=True, timeout=150, env=env, cwd=HOME)
    if not p.stdout.strip(): return {"events": [], "raw": "", "error": (p.stderr or f"exit {p.returncode}")[-300:]}
    a = json.loads(p.stdout.strip().splitlines()[-1])
    ev = [{"date": s["date"], "kind": s["kind"], "what": s["what"], "source": s["source"], "said": s["sure"], "jobs_count": s["kind"] == "hiring" and bool(re.search(r"\d+ (?:open )?(?:jobs?|roles?|positions?)", s["what"]))} for s in a["signals"]]
    return {"events": ev, "raw": a, "error": a.get("trouble", ""), "searches": a["searches"], "usd": a["cost_usd"], "own_seconds": a["seconds"]}
