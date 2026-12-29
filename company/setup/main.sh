#!/bin/bash
# bash farm/main.sh TABLE RUN FIRST_FE     all tools in the same hour. Each asks one company after the other and begins at another place of the list, so that two tools seldom stand before the same website at once.
cd $HOME/bench-company; T=$1; RUN=$2; FE=${3:-35}; mkdir -p out/$RUN/lists; date -u +"began %FT%TZ" | tee out/$RUN/times.txt; date +%s > out/$RUN/began
turn(){ python3 - "$T" "$1" "$2" "out/$RUN/lists/$3.csv" <<'P'
import csv, sys
rows = [r["website"] for r in csv.DictReader(open(sys.argv[1]))]; n = int(sys.argv[3]) or len(rows); rows = rows[:n]; k = int(sys.argv[2]) * len(rows) // 5
open(sys.argv[4], "w").write("\n".join(["website"] + rows[k:] + rows[:k]) + "\n")
P
}
turn 0 0 sumora; turn 1 0 crawl4ai; turn 2 0 scrapegraphai; turn 3 $FE fire-enrich; turn 4 0 model-alone
for t in sumora crawl4ai scrapegraphai fire-enrich model-alone; do bash farm/ask.sh $t out/$RUN/lists/$t.csv $RUN > out/$RUN/$t.ask 2>&1 & done
D=data/v/bin/python; (PYTHONDONTWRITEBYTECODE=1 nice $D public/tools/open_data.py pdl $T out/$RUN/pdl.jsonl; PYTHONDONTWRITEBYTECODE=1 nice $D public/tools/open_data.py overture $T out/$RUN/overture.jsonl) > out/$RUN/open_data.log 2>&1 &
wait; date -u +"ended %FT%TZ" | tee -a out/$RUN/times.txt; date +%s > out/$RUN/ended; wc -l out/$RUN/*.jsonl
