"""Counts everything again from votes.csv and answers.csv and writes result.json. Nothing to install.   python3 score.py"""
import json, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from bench import count_people, mcnemar, show, table, tool_card

ALL = ["sumora", "local-deep-research", "ceo-finder", "scrapegraphai", "whorunsit", "treg"]
OURS = ("sumora", "whorunsit")
SEARCH_USD = 0.005                      # one search at Linkup, price list of 29 December 2026

sites, answers, votes = [one["website"] for one in table(HERE / "companies.csv")], table(HERE / "answers.csv"), table(HERE / "votes.csv")
result = dict(question="people", asked_on="2026-12-29", companies=len(sites), unit="one company: did the tool name the person who runs it today", **count_people(sites, answers, votes, ALL, OURS))
for one in result["tools"]:
    card = tool_card(one["id"])
    one.update({word: card[word] for word in ("name", "version", "kind", "licence", "url", "setup")}, usd_kind="price" if card["kind"] == "service" else "own cost")
words = json.loads((HERE / "words.json").read_text(encoding="utf-8")) if (HERE / "words.json").exists() else {}
said = Counter((one["sure"], "right" if letter == "r" else "wrong" if letter == "w" else "unsettled" if letter == "u" else "nothing")
               for one, letter in zip([next(a for a in answers if a["tool"] == "sumora" and a["website"] == site) for site in sites], next(t for t in result["tools"] if t["id"] == "sumora")["by_company"]))
result["sumora_by_its_own_word"] = {f"{a or 'nobody'}: {b}": n for (a, b), n in sorted(said.items())}
result.update(we_lose=words.get("we_lose", []), limits=words.get("limits", []))
(HERE / "result.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
show(result)
print("\nSumora by its own word:", result["sumora_by_its_own_word"])
