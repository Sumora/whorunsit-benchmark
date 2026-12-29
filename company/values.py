"""Writes the answers of all tools in one way, so that the readers cannot see which tool speaks and equal answers are read once. It changes the writing, never the meaning; the same for every tool."""
import csv, os, re, unicodedata
FIELDS = ["what", "industry", "country", "town", "founded", "size", "legal_name"]
BANDS = [(1, 10), (11, 50), (51, 200), (201, 500), (501, 1000), (1001, 5000), (5001, 10**9)]
SAID = ["1-10", "11-50", "51-200", "201-500", "501-1000", "1001-5000", "5001 or more"]
LAND = {r["written"]: r["country"] for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "countries.csv"), encoding="utf-8"))}
def band(text):
    """'about 190' -> 51-200; a range goes by its middle ('50-100' -> 75 -> 51-200); '1000+' by its number plus one. None: no number in it."""
    t = re.sub(r"(?<=\d)[,.' \u00a0](?=\d{3}(?!\d))", "", str(text).lower()); t = re.sub(r"(\d+(?:\.\d+)?)\s*k\b", lambda m: str(int(float(m[1]) * 1000)), t)
    if re.search(r"\d\s*(m|mio|million)\b", t): return SAID[-1]
    n = [int(x) for x in re.findall(r"\d+", t)]
    if not n: return None
    span = re.search(r"(\d+)\s*(?:-|–|—|to|bis|a|and)\s*(\d+)", t)
    if span and int(span[2]) >= int(span[1]): x = (int(span[1]) + int(span[2])) / 2
    else: x = n[0] + (1 if re.search(r"\d\s*\+|more than|over|above|größer|plus", t) else 0)
    return next((s for (a, b), s in zip(BANDS, SAID) if x < b + 1), SAID[-1]) if x >= 1 else None
def written(field, value):
    v = " ".join(str(value or "").split()).strip(" ;,")
    if not v: return ""
    if field == "size": return band(v) or ""
    if field == "founded": m = re.search(r"(?<!\d)(1[0-9]{3}|20[0-2][0-9])(?!\d)", v); return m[1] if m else ""
    if field == "country": return LAND.get(v.lower().strip(" ."), LAND.get(v.split(",")[-1].lower().strip(" ."), v))
    if field == "what":
        if len(v) > 300: v = v[:300].rsplit(" ", 1)[0] + " ..."
        return v[0].upper() + v[1:]
    if v == v.lower() or (v == v.upper() and field == "town" and len(v) > 3): v = v.title() if field != "industry" else v
    return v[0].upper() + v[1:]
def same(field, v):
    """two answers with the same key are one question"""
    t = "".join(c for c in unicodedata.normalize("NFKD", v.replace("&", " and ")) if not unicodedata.combining(c)).casefold()
    return re.sub(r"[\W_]+", " ", t).strip() or v
