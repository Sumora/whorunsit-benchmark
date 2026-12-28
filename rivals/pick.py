"""Which one name a competent user takes out of several rows. The same code for both services; frozen with the rule."""
import re, unicodedata
# Asked first (both services get this list word for word).
TITLES = ["CEO", "Chief Executive Officer", "Chief Executive", "Managing Director", "Owner", "Founder", "Co-Founder", "President", "Managing Partner",
          "Geschäftsführer", "Inhaber", "Directeur Général", "Gérant", "Director General", "Gerente General", "Administrador", "Amministratore Delegato", "Titolare",
          "Prezes", "Jednatel", "Direktorius", "Verkställande direktör", "Daglig leder", "Toimitusjohtaja", "Algemeen directeur", "Zaakvoerder"]
# Asked only where the first question names nobody.
SECOND = ["Director", "General Manager", "Principal", "Company Director", "Proprietor", "Directeur", "Direktor"]
def fold(s):
    s = unicodedata.normalize("NFKD", (s or "").replace("ß", "ss").replace("ø", "o").replace("Ø", "o").replace("ł", "l").replace("Ł", "l"))
    return re.sub(r"\s+", " ", "".join(c for c in s if not unicodedata.combining(c)).lower()).strip()
NOT = re.compile(r"\b(vice|vp|svp|evp|avp|deputy|assistant|associate|asst|former(ly)?|ex|past|retired|emeritus|advis[eo]r|stellv\w*|stv|adjoint|adjunto|vicepresident\w*|viceprezes|wiceprezes|zastepca|to the (ceo|president|md|managing)|"
                 r"office of|(product|process|system|business process|project|data|account|store|shop) owner|(club|student|chapter) president)\b|pa to|ea to")
A = re.compile(r"\b(ceo|c\.e\.o|chief executive|managing director|md|geschaftsfuhr\w*|gf|director general|directeur general|directrice generale|dg|pdg|director gerente|gerente general|amministratore (delegato|unico)|"
               r"administrador\w*( unico| delegado)?|consejero delegado|gerant\w*|prezes\w*|jednatel\w*|generalinis direktorius|direktorius|direktore|verkstallande direktor|vd|daglig leder|administrerende direktor|adm\.? direktor|"
               r"toimitusjohtaja|algemeen directeur|zaakvoerder|bestuurder|generalni reditel|konatel|ugyvezeto\w*|izpilnitelen direktor|genel mudur|direktor generalny)\b")
B = re.compile(r"\b(owner|co-?owner|proprietor|proprietaire|propietari\w+|inhaber\w*|titolare|titular|eigenaar|founder|co-?founder|cofounder|founding partner|fondat\w+|fundador\w*|president|presidente|chairman and|managing partner|managing member|eigentumer\w*|wlasciciel\w*)\b")
C = re.compile(r"^(company |executive |general |sole )?director$|^general manager$|^principal$|^directeur$|^direktor$|^director,? .{0,3}$")
CHIEF_OF_PART = re.compile(r"\b(cfo|cto|coo|cmo|cio|cro|chro|chief (financial|technology|technical|operating|marketing|information|revenue|commercial|people|product|legal|growth) officer)\b")
TO = re.compile(r"\b(assistant|asst|advis[eo]r|office|staff|secretary|pa|ea)\b.{0,12}\b(to|of|for)\b.*")
def tier(title, company, site):
    t = fold(title)
    if not t: return None
    own = "".join(re.findall(r"[a-z0-9]+", fold(company) + fold(site.split(".")[0])))
    theirs = lambda text: any(w in own for w in re.findall(r"[a-z0-9]{3,}", text)) or not re.search(r"[a-z0-9]{3,}", text)
    m = re.search(r"(?: at | @ ?| bei | chez )(.+)$", t)
    head = TO.sub(" ~ ", t[:m.start()] if m else t)
    head = re.sub("(?:" + NOT.pattern + ")" + r"([\s-]+[^\s,/&|]+)?", " ~ ", head).strip()
    of = re.match(r"(?:managing |executive )?(director|principal) of (.+)$", head)
    n = 1 if A.search(head) else 2 if B.search(head) else 3 if C.search(head) or of and theirs(of[2]) else None
    if n == 2 and CHIEF_OF_PART.search(head): n = 3         # "co-founder CFO" comes after a plain owner or president
    return 4 if n and m and not theirs(m[1]) else n         # "CEO at Another Firm" in a row of this company
def pick(rows, site):
    """rows: name, title, company, domain in the service's own order -> the row, or None. Highest tier first, then the service's order."""
    best = None
    for at, r in enumerate(rows):
        d = re.sub(r"^(https?://)?(www\.)?", "", (r.get("domain") or "").lower()).split("/")[0]
        if d and d != site and not d.endswith("." + site) and not site.endswith("." + d): continue      # a row that says itself it is another firm's
        n = tier(r.get("title"), r.get("company"), site)
        if n and r.get("name") and len(r["name"].split()) > 1 and (best is None or (n, at) < best[0]): best = ((n, at), r)
    return dict(best[1], tier=best[0][0], at=best[0][1]) if best else None
if __name__ == "__main__":
    T = [("CEO","x",1),("Joint Managing Director","x",1),("Vice President","x",None),("Vice President & Owner","x",2),("Chief of Staff to the CEO","x",None),("Director of Acme","acme ltd",3),("Ex-CEO","x",None),("Co-Owner","x",2),("Inhaberin","x",2),("CEO, Sales","x",1),("Pracownik biurowy","x",None),("Prezes Zarządu","x",1),("Wiceprezes Zarządu","x",None),("Member of the Board","x",None),("Founder & CEO","x",1),("Co-founder Cfo","x",3),("Director","x",3),("Director of Sales","x",None),("Sales Director","x",None),
         ("CEO at Klovainių skalda","MILSA GRUPĖ",4),("CEO at Milsa","MILSA GRUPĖ",1),("Product Owner","x",None),("Assistant to the CEO","x",None),("Geschäftsführer und Inhaber / owner / CEO","x",1),("Senior Vice President","x",None),("President","x",2),
         ("Generalinis direktorius","x",1),("Former CEO","x",None),("Executive Assistant to CEO","x",None),("General Manager","x",3),("General Manager - Projects","x",None),("Chief Financial Officer","x",None),("Director at Acme","acme ltd",3),("PDG","x",1),("Stellvertretender Geschäftsführer","x",None)]
    for t, c, want in T: print("ok " if tier(t, c, "milsa.lt") == want else "BAD", t, tier(t, c, "milsa.lt"), want)
