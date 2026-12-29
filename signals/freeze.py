"""Freezes the test: puts time, commit and round into RULE.md, hashes everything the result depends on, and says when to draw.   python3 freeze.py <commit of our finder> <private used.txt> [minutes ahead, 10]
The hash of FROZEN.sha256 itself is sent to somebody else before the round is out."""
import glob, hashlib, os, sys, time
commit, used, ahead = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 10
now = time.time(); GENESIS, PERIOD = 1595431050, 30                                     # drand, default network
number = int((now + ahead * 60 - GENESIS) // PERIOD) + 1; out = GENESIS + (number - 1) * PERIOD
rule = open("RULE.md", encoding="utf-8").read(); assert "{ROUND}" in rule, "frozen already"
stamp = lambda t: time.strftime("%F %T UTC", time.gmtime(t))
open("RULE.md", "w", encoding="utf-8").write(rule.replace("{TIME OF FREEZING}", stamp(now)).replace("{ROUND}", str(number)).replace("{COMMIT}", commit))
files = sorted(f for f in [*glob.glob("*.py"), *glob.glob("*.md"), "pool.csv", *glob.glob("tools/*"), *glob.glob("tools/locks/*")] if os.path.isfile(f) and f != "DEVIATIONS.md")
h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
with open("FROZEN.sha256", "w") as f: f.writelines(f"{h(p)}  {p}\n" for p in files); f.write(f"{h(used)}  (private) every company used before\n")
print("round", number, "comes out", stamp(out), f"\ncurl https://api.drand.sh/public/{number}   then: python3 draw.py <randomness>")
