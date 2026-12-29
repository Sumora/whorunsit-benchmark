cd /mnt/swarm/tmp/bench-people; mkdir -p run/main
R="python3 repo/bench.py run --question people --companies companies.csv --out run/main --folder /repo"
nohup $R --tool sumora,whorunsit,ceo-finder,scrapegraphai,local-deep-research --seconds 600 --while "python3 used.py" --python "sudo -n docker exec -i bp-{tool} python" > run/main/open.log 2>&1 &
nohup $R --tool treg --python "sudo -n docker exec -i bp-{tool} python" > run/main/treg.log 2>&1 &
sleep 2; echo started $(date -u)
