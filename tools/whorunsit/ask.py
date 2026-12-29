"""whorunsit from PyPI. The model comes out of the environment, as its README says."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from adapter import serve
from whorunsit import whorunsit


def ask(question, website):
    said = whorunsit(website).as_dict()
    page = next((p["url"] for p in said["pages"]), "")
    return dict(name=said["name"] or "", job=said["job"] or "", source=page, sure=said["level"], usd=said["cents"] / 100, why=said["why"])


serve(ask)
