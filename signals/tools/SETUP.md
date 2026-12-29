# How to run it again
Linux, Python 3.12. Three environments, so that the tools under test share nothing:
```
python -m venv v-base && v-base/bin/pip install "google-auth>=2.30" "requests>=2.32"
python -m venv v-smol && v-smol/bin/pip install "smolagents[openai,toolkit]==1.26.2"
git clone https://github.com/assafelovic/gpt-researcher src-gptr && git -C src-gptr checkout 4ba90d3d7280a5696f562b0bb24da476171c432f
python -m venv v-gptr && v-gptr/bin/pip install ./src-gptr
git clone https://github.com/Sumora/people-api ours        # at the commit in RULE.md
python -m venv ours/finder/.venv && ours/finder/.venv/bin/pip install "./ours/finder[vertex]"
```
All versions that were installed: `locks/`. Keys: `LINKUP_API_KEY`, `GEMINI_API_KEY` or `GOOGLE_SERVICE_ACCOUNT` (a file), `MONID_KEY`. Only the gateway, our own finder and the two service adapters see a key.
```
export BENCH=$PWD PYDIR=<where the Python of the venvs lives> SUMORA_FINDER=$PWD/ours/finder BENCH_GATE=http://127.0.0.1:8791 PYTHONPATH=tools
BENCH_UNTIL=<today, UTC> BENCH_LINKUP_MOST=400 BENCH_LEDGER=ledger.jsonl v-base/bin/python tools/gateway.py &
v-base/bin/python tools/run.py companies.csv answers --until <today> --tools sumora,context.dev,gpt-researcher,smolagents,plain
v-base/bin/python tools/gdelt.py companies.csv gdelt.json --until <today> && BENCH_GDELT=gdelt.json v-base/bin/python tools/run.py companies.csv answers --until <today> --tools gdelt
```
Then `judge.py build`, the readers, `judge.py third`, `judge.py collect`, `score.py`. `sandbox.sh` needs Linux user namespaces; the agents run in it and see their own folder and the network, no key.
