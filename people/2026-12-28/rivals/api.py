"""Plain HTTPS to Treg and Monid. Keys are read from chmod-600 files at run time and never printed, logged or stored.
Contact data (e-mail, phone, addresses) is struck out of every answer before anything is written down."""
import json, os, re, ssl, time, urllib.request, urllib.error
CTX = ssl.create_default_context(cafile="/etc/ssl/cert.pem")
def secret(file, name):
    for line in open(os.path.expanduser(f"~/.sumora-secrets/{file}")):
        k, _, v = line.strip().removeprefix("export ").partition("=")
        if k == name: return v.strip().strip("'\"")
    raise SystemExit(f"{name} is not there")
MAIL, PHONE = re.compile(r"[\w.+*-]+@[\w*-]+(\.[\w*-]+)+"), re.compile(r"(?<![\w/.-])\+?\d[\d ()./-]{7,}\d(?![\w-])")
DROP = re.compile(r"e-?mail|phone|mobile|(^|_)fax|birth|street|postal|photo|picture|avatar|image|logo|^raw_?html", re.I)
def scrub(x):
    if isinstance(x, dict): return {k: scrub(v) for k, v in x.items() if not DROP.search(k) or isinstance(v, (bool, int, float))}
    if isinstance(x, list): return [scrub(v) for v in x]
    if isinstance(x, str): return PHONE.sub("[number]", MAIL.sub("[mail]", x))
    return x
def http(method, url, headers, body=None, timeout=90):
    """(status, headers in small letters, JSON or text, seconds)"""
    data = None if body is None else json.dumps(body).encode()
    q = urllib.request.Request(url, data, {"Content-Type": "application/json", "User-Agent": "bench/1.0", **headers}, method=method)
    t = time.monotonic()
    try:
        with urllib.request.urlopen(q, timeout=timeout, context=CTX) as r: s, h, raw = r.status, r.headers, r.read()
    except urllib.error.HTTPError as e: s, h, raw = e.code, e.headers, e.read()
    except Exception as e: return 0, {}, {"error": type(e).__name__}, time.monotonic() - t
    sec = time.monotonic() - t
    try: d = json.loads(raw)
    except ValueError: d = {"text": raw.decode("utf-8", "replace")[:2000]}
    return s, {k.lower(): v for k, v in h.items()}, d, sec
def treg(method, path, body=None, headers=None, timeout=90):
    return http(method, "https://treg.to" + path, {"X-Treg-Token": secret("treg.env", "TREG_TOKEN"), **(headers or {})}, body, timeout)
def monid(path, body=None, method=None, timeout=90):
    return http(method or ("GET" if body is None else "POST"), "https://api.monid.ai" + path, {"Authorization": "Bearer " + secret("monid.env", "MONID_KEY")}, body, timeout)
