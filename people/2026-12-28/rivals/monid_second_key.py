"""Runs monid_ahead.py or monid_fair.py unchanged, but with the second key. monid_fair.py also takes the answers that lie on our own account."""
import sys, api
own = api.monid
def second(path, body=None, method=None, timeout=90):
    return api.http(method or ("GET" if body is None else "POST"), "https://api.monid.ai" + path, {"Authorization": "Bearer " + api.secret("monid2.env", "MONID_KEY")}, body, timeout)
api.monid = second
f = sys.argv[1]; src = open(f).read()
if f == "monid_fair.py":
    a = "paid(); print("; assert src.count(a) == 1
    src = src.replace(a, "monid = OWN; paid(); monid = SECOND; paid(); print(")
exec(compile(src, f, "exec"), {"__name__": "__main__", "OWN": own, "SECOND": second})
