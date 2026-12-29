#!/bin/bash
# The test's own docker network: a name server that leads forbidden websites nowhere, and one door to model and search. Tools never see a key.
set -e; cd $HOME/bench-company; D="sudo -n docker"
mkdir -p log out
$D network inspect bench-company >/dev/null 2>&1 || $D network create --subnet 172.29.78.0/24 bench-company >/dev/null
$D build -q -t bench-company-gw -f farm/Dockerfile.gateway farm
$D rm -f bc-dns bc-gw >/dev/null 2>&1 || true
$D run -d --name bc-dns --network bench-company --ip 172.29.78.53 -v $PWD/farm/dns.py:/dns.py:ro python:3.11-slim python -u /dns.py >/dev/null
set -a; . $HOME/bench-company/keys.env; set +a
$D run -d --name bc-gw --network bench-company --ip 172.29.78.90 -e LINKUP_API_KEY="$LINKUP_API_KEY" -e CAP=${CAP:-4.0} -e MOST="${MOST:-{\"pilot\":3\}}" -v $GOOGLE_SERVICE_ACCOUNT:/key.json:ro -v $PWD/log:/log bench-company-gw >/dev/null
for c in bc-dns bc-gw; do bash farm/shut_meta.sh $c; done
$D ps --filter name=bc- --format "{{.Names}} {{.Status}}"
