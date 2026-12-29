"""The name server of the test's own docker network. Websites that no machine of ours may open (they forbid it or need a log-in) lead nowhere, for every tool alike."""
import socket, sys, threading
SHUT = ("linkedin.com", "licdn.com", "x.com", "twitter.com", "facebook.com", "fb.com", "instagram.com", "reddit.com", "shopify.com", "g2.com", "capterra.com", "trustpilot.com")
UP = sys.argv[1] if len(sys.argv) > 1 else "8.8.8.8"
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(("0.0.0.0", 53))
def name(q):
    out, i = [], 12
    while q[i]: out.append(q[i+1:i+1+q[i]].decode("latin1").lower()); i += q[i] + 1
    return ".".join(out), i + 5
def one(q, who):
    try:
        n, end = name(q)
        if any(n == d or n.endswith("." + d) for d in SHUT):
            s.sendto(q[:2] + b"\x81\x83" + q[4:6] + b"\0\0\0\0\0\0" + q[12:end], who); print("shut", n, flush=True); return
        u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); u.settimeout(5); u.sendto(q, (UP, 53)); s.sendto(u.recvfrom(4096)[0], who); u.close()
    except Exception as e: print("bad", type(e).__name__, flush=True)
while True: threading.Thread(target=one, args=s.recvfrom(4096), daemon=True).start()
