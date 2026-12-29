#!/bin/bash
# bash ask.sh TOOL TABLE RUN       one tool, one website after the other, inside the test's own network, without the cloud's machine data
set -e; cd $HOME/bench-company; T=$1; TABLE=$2; RUN=$3; mkdir -p out/$RUN; D="sudo -n docker"
case $T in
  crawl4ai) I=bench-company-base; PY=/c4/bin/python; P=crawl4ai_tool.py; X="-v $PWD/env/c4:/c4:ro -v $PWD/env/cache/ms-playwright:/root/.cache/ms-playwright:ro";;
  scrapegraphai) I=bench-company-base; PY=/sg/bin/python; P=scrapegraph_tool.py; X="-v $PWD/env/sg:/sg:ro -v $PWD/env/cache/ms-playwright:/root/.cache/ms-playwright:ro";;
  model-alone) I=python:3.12-slim; P=model_alone.py;;
  sumora) I=bench-company-ours; P=sumora.py; set -a; . $HOME/bench-company/keys.env; set +a; X="-e LINKUP_API_KEY -e PEOPLE_FINDER_SEARCH=linkup -e GOOGLE_SERVICE_ACCOUNT=/key.json -v $GOOGLE_SERVICE_ACCOUNT:/key.json:ro";;
  fire-enrich) I=node:22-slim; X="-v $PWD/env/fe:/fe -e OPENAI_BASE_URL=http://172.29.78.90:9000/fire-enrich/v1 -e OPENAI_API_KEY=x -e FIRECRAWL_API_URL=http://172.29.78.70:3002"; RUNS='cd /fe && cp /tools/fire-enrich/ask.ts . && exec node_modules/.bin/tsx ask.ts';;
  *) echo unknown; exit 2;; esac
N=bc-$T-$RUN; $D rm -f $N >/dev/null 2>&1 || true
export LINKUP_API_KEY
sudo -n -E docker run -d --name $N --user root --network bench-company --dns 172.29.78.53 --shm-size 1g --memory 6g -e SCRAPEGRAPHAI_TELEMETRY_ENABLED=false -e PYTHONDONTWRITEBYTECODE=1 $X \
  -v $PWD/public/tools:/tools:ro -v $PWD/$TABLE:/in.csv:ro -v $PWD/out/$RUN:/out -w /tools --entrypoint sh $I -c "sleep 4; ${RUNS:-exec ${PY:-python} -u $P} /in.csv /out/$T.jsonl" >/dev/null
bash farm/shut_meta.sh $N
$D wait $N; $D logs $N > out/$RUN/$T.log 2>&1; $D rm $N >/dev/null
