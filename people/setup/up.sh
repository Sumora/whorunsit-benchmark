#!/bin/bash
# Starts one resting container for each tool in the test's own network; bench.py then talks to it with `docker exec -i`. No tool sees a key of ours but the finder that needs one.
set -e; cd /mnt/swarm/tmp/bench-people; D="sudo -n docker"; R=$PWD/repo; mkdir -p run
GW=http://172.29.77.90:9000; M="-e BENCH_MODEL=google/gemini-3.5-flash-lite -e OPENAI_API_KEY=none"; COMMON="--network bench-people --dns 172.29.77.53 --memory 6g -v $R:/repo:ro -e PYTHONDONTWRITEBYTECODE=1"
shut() { $D run --rm --network container:$1 --cap-add NET_ADMIN alpine ip route add blackhole 169.254.169.254/32; }
go() { n=bp-$1; i=$2; shift 2; $D rm -f $n >/dev/null 2>&1 || true; $D run -d --name $n $COMMON "$@" --entrypoint sleep $i infinity >/dev/null; shut $n; echo $n; }
for t in ${@:-sumora whorunsit ceo-finder local-deep-research scrapegraphai treg monid}; do case $t in
  sumora) go sumora bench-people-sumora -v $PWD/secret/sa.json:/key.json:ro -e GOOGLE_SERVICE_ACCOUNT=/key.json --env-file $PWD/secret/linkup.env -e PEOPLE_FINDER_SEARCH=linkup;;
  whorunsit) go whorunsit bench-people-sumora -e WHORUNSIT_URL=$GW/whorunsit/v1 -e WHORUNSIT_MODEL=google/gemini-3.5-flash-lite -e WHORUNSIT_PRICE=0.30/2.50;;
  ceo-finder) go ceo-finder bench-people-ceo $M -e OPENAI_BASE_URL=$GW/ceo-finder/v1 -e SEARXNG_URL=$GW/ceo-finder -e CEO_FINDER=/ceo;;
  gpt-researcher) go gpt-researcher bench-people-gptr $M -w /tmp -e OPENAI_BASE_URL=$GW/gpt-researcher/v1 -e RETRIEVER=searx -e SEARX_URL=$GW/gpt-researcher -e FAST_LLM=openai:google/gemini-3.5-flash-lite -e SMART_LLM=openai:google/gemini-3.5-flash-lite -e STRATEGIC_LLM=openai:google/gemini-3.5-flash-lite -e EMBEDDING=openai:gemini-embedding-001;;
  local-deep-research) go local-deep-research localdeepresearch/local-deep-research:2.1.1 $M --user root -w /tmp -e OPENAI_BASE_URL=$GW/local-deep-research/v1 -e SEARXNG_URL=http://172.29.77.90:9010 -e LDR_SEARCH_ENGINE_WEB_SEARXNG_DEFAULT_PARAMS_INSTANCE_URL=http://172.29.77.90:9010 -e LDR_DATA_DIR=/tmp/ldr -e SEARXNG_FORMAT=json;;
  vane) $D rm -f bp-vane-server >/dev/null 2>&1 || true; $D run -d --name bp-vane-server --ip 172.29.77.30 $COMMON -e OPENAI_API_KEY=none -e OPENAI_BASE_URL=$GW/vane/v1 -e SEARXNG_API_URL=$GW/vane itzcrazykns1337/vane:slim-v1.12.2 >/dev/null; shut bp-vane-server; echo bp-vane-server;;
  vane-ask) go vane python:3.12-slim $M -e OPENAI_BASE_URL=$GW/vane/v1 -e VANE_URL=http://172.29.77.30:3000 -e VANE_EMBEDDING=gemini-embedding-001;;
  scrapegraphai) go scrapegraphai bench-people-sgai $M --shm-size 1g -w /tmp -e OPENAI_BASE_URL=$GW/scrapegraphai/v1 -e SEARXNG_URL=$GW/scrapegraphai -e SCRAPEGRAPHAI_TELEMETRY_ENABLED=false;;
  treg) go treg python:3.12-slim --env-file $PWD/secret/rivals.env;;
  monid) go monid python:3.12-slim --env-file $PWD/secret/rivals.env;;
esac; done
