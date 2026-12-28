"""Monid again for every company where our own script hit the request limit. Same questions, sources, order and picking as rivals.py; what is new:
asks "finished yet?" every 4 seconds instead of every second, waits as long as Monid's Retry-After says (no limit of tries), and takes an answer already paid for in this test instead of buying it twice.
Waiting for the request limit is not counted in the seconds."""
import csv,json,os,time,sys
import rivals as R
from api import monid
WAITED=[0.0]; SEC=[]
def call(path,body=None):
    while True:
        s,h,d,sec=monid(path,body)
        if s==429 and isinstance(d,dict):
            w=float(h.get("retry-after") or h.get("ratelimit-reset") or 30)+1; WAITED[0]+=w+sec; time.sleep(w); continue
        return s,h,d,sec
key=lambda p,e,b:json.dumps([p,e,b],sort_keys=True,ensure_ascii=False); PAID={}
def paid():
    cur=""; done=False
    while not done:
        s,h,d,sec=call("/v1/runs?limit=100"+(f"&cursor={cur}" if cur else "")); L=d.get("items") or []
        for r in L:
            if r["createdAt"]<"2026-12-28T16:01:00": done=True; break
            if r.get("status")!="COMPLETED" or r.get("outcome")!="SUCCEEDED": continue
            s,h,x,sec=call("/v1/runs/"+r["runId"]); i=x.get("input") or {}; i=i.get("body",i); PAID[key(x["provider"],x["endpoint"],i)]=x
        cur=d.get("cursor") or ""; done=done or not cur or not L
class Broke(Exception): pass
def ask(provider,endpoint,body,rows):
    k=key(provider,endpoint,body); d=PAID.get(k); s=200; again=bool(d)
    if not d:
        s,h,d,sec=call("/v1/run",{"provider":provider,"endpoint":endpoint,"input":body})
        if s==402 or "nsufficient" in str(d.get("message")): raise Broke(str(d)[:200])
        for _ in range(60):
            if d.get("status") not in("RUNNING","READY","PENDING","QUEUED"): break
            time.sleep(4); s,h,d,sec=call("/v1/runs/"+d["runId"])
    from datetime import datetime as D; t=lambda k:D.fromisoformat(d[k].replace("Z","+00:00"))
    if d.get("completedAt"): SEC.append((t("completedAt")-t("createdAt")).total_seconds())        # Monid's own clock, nothing of our waiting
    up=(d.get("providerResponse") or {}).get("httpStatus") or s; bad=d.get("outcome")!="SUCCEEDED"
    return dict(step=provider+endpoint,status=up,usd=(d.get("cost") or {}).get("value") or 0,provider=provider,reused=again,rows=rows(d.get("output") or {}) if not bad else [],
        error=str((d.get("providerResponse") or {}).get("error") or d.get("message") or d.get("status"))[:200] if bad else None,technical=bad and (R.TECH(up) or d.get("status") in("FAILED","TIMED_OUT")))
R.ask_monid=ask
kept={}
for f in("monid","monid-1","monid-2"):
    for l in open(f"../raw/first/{f}.jsonl"):
        x=json.loads(l)
        if not x["failed"]: kept[x["website"]]=x
OUT="../raw/monid.jsonl"; done={json.loads(l)["website"] for l in open(OUT)} if os.path.exists(OUT) else set()
paid(); print("answers already paid for",len(PAID),"| companies kept from the first try",len(kept),flush=True)
with open(OUT,"a") as out:
    for r in csv.DictReader(open("../companies.csv")):
        w=r["website"]
        if w in done: continue
        if w in kept: x=kept[w]
        else:
            WAITED[0]=0; SEC.clear()
            try: x=R.one("monid",w)
            except Broke as e: print("STOP, credit used up at",w,e,flush=True); break
            x["sec"]=round(sum(SEC),2); x["waited"]=round(WAITED[0],1)
        out.write(json.dumps(x,ensure_ascii=False)+"\n"); out.flush()
print("left",R.usd_left("monid"),flush=True)
