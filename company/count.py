"""Counts everything again, one command: python3 count.py      score.py (frozen before the draw), then where.py and score_first.py, which add two fields to result.json."""
import os, subprocess, sys
for f in ("score.py", "where.py", "score_first.py"): print("\n==", f); subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), f)], check=True)
