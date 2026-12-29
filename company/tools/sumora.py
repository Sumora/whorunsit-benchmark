"""Our own tool: company_finder of github.com/Sumora/people-api, as it is, with Linkup as its search. Its price is 1 cent for a company with facts; usd is what it costs us by the price lists."""
from common import run
from company_finder import Finder
F = Finder.from_env()
def ask(website):
    a = F.find(website).as_dict(); f = a["facts"]
    return {**{k: x["value"] for k, x in f.items()}, "_sure": {k: x["sure"] for k, x in f.items()}, "_searches": a["searches"], "_usd": a["cost_usd"], "_why": a["why"], "_trouble": a["trouble"]}
if __name__ == "__main__": run("sumora", ask)
