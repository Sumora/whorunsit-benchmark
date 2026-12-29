"""Asks fuseai (through Monid) both questions of rivals.py ahead of time, in the drawn order, whenever Monid's limit lets a question through; waits as long as Monid says when it does not.
The answers stay with Monid; monid_fair.py then takes them from there in the order of the rule. The second question is only asked ahead where the first one brought nobody."""
import csv,json,time,sys,os
from concurrent.futures import ThreadPoolExecutor
from api import monid
import rivals as R
from pick import TITLES,SECOND,pick
LOG=open("../raw/monid-ahead.log","a",buffering=1); say=lambda *a:print(time.strftime("%H:%M:%S",time.gmtime()),*a,file=LOG)
rows=lambda o:[dict(name=p.get("full_name"),title=p.get("job_title"),company=p.get("job_company_name"),domain=p.get("job_company_website")) for p in (o.get("profiles") or [])]
B=lambda w,f:{"filters":{"job_company_website":[w],**f},"size":5}
F1=dict(keywords=TITLES,excludedKeywords=["vice president","assistant to"]); F2=dict(job_title=SECOND)
STATE="../raw/monid-ahead.json"; S=json.load(open(STATE)) if os.path.exists(STATE) else {}
def go(w,f,tag):
    s,h,d,x=monid("/v1/run",{"provider":"fuseai","endpoint":"/people/search","input":B(w,f)})
    if s==429: return float(h.get("retry-after") or 60),h.get("ratelimit-remaining")
    if s==402: return -1,None
    while d.get("status") in("RUNNING","READY","PENDING","QUEUED"):
        time.sleep(4); s,h2,e,x=monid("/v1/runs/"+d["runId"]); d=e if s==200 else d
        if s==429: time.sleep(float(h2.get("retry-after") or 30))
    ok=d.get("outcome")=="SUCCEEDED"
    if ok: S[w+"|"+tag]=bool(pick(rows(d.get("output") or {}),w)); json.dump(S,open(STATE,"w"))
    return 0,(h.get("ratelimit-remaining"),d.get("outcome"),d.get("status"))
def seed():
    """Answers this test already has at Monid are not asked again."""
    cur="";
    while True:
        s,h,d,x=monid("/v1/runs?limit=100"+(f"&cursor={cur}" if cur else ""))
        if s==429: time.sleep(float(h.get("retry-after") or 30)+1); continue
        for r in d.get("items") or []:
            if r["createdAt"]<"2026-12-28T16:01:00": return
            if r["provider"]!="fuseai" or r.get("outcome")!="SUCCEEDED": continue
            while True:
                s,h,e,x=monid("/v1/runs/"+r["runId"])
                if s!=429: break
                time.sleep(float(h.get("retry-after") or 30)+1)
            i=e.get("input") or {}; i=i.get("body",i); f=dict(i.get("filters") or {}); w=(f.pop("job_company_website",None) or [""])[0]
            for t,F in(("1",F1),("2",F2)):
                if f==F and i.get("size")==5: S[w+"|"+t]=bool(pick(rows(e.get("output") or {}),w))
        cur=d.get("cursor") or ""
        if not cur: return
seed(); json.dump(S,open(STATE,"w")); say("already there",len(S))
W=[r["website"] for r in csv.DictReader(open("../companies.csv"))]
while True:
    T=[(w,F1,"1") for w in W if w+"|1" not in S]+[(w,F2,"2") for w in W if S.get(w+"|1") is False and w+"|2" not in S]
    if not T: say("all asked"); break
    with ThreadPoolExecutor(8) as p: r=list(p.map(lambda t:go(*t),T[:8]))
    say(len(T),"open; got",sum(x[0]==0 for x in r),"wait",max(x[0] for x in r),[x[1] for x in r][:3])
    if any(x[0]<0 for x in r): say("no credit"); break
    if max(x[0] for x in r)>0: time.sleep(min(x[0] for x in r if x[0]>0)+.5)
