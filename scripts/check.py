# Contrôle des entreprises trouvées avant envoi : doublons (domaine, nom proche) et serveur mail. Lecture seule.
# Usage : python3 -I check.py CAMPAGNE fichier1.csv [fichier2.csv ...]
import csv, difflib, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import campagne, lire_suivi, mx

def norm(x): return re.sub(r"[^a-z0-9]", "", re.sub(r"\(.*?\)", "", x).lower())

D, P = campagne(sys.argv)
T = lire_suivi(D); O = []
po = os.path.join(D, "suivi_offres.csv")
if os.path.exists(po):
    with open(po, encoding="utf-8") as f: O = list(csv.DictReader(f, delimiter=";"))
doms = {r["contact"].split("@")[-1].lower() for r in T}
names = {norm(r["entreprise"]): r["entreprise"] for r in T + O}
EXC = set(P.get("exclure", []))
seen, n, pb = set(), 0, 0
for fp in sys.argv[2:]:
    with open(fp, encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            if r["entreprise"] in EXC: continue
            n += 1; d = r["email"].split("@")[-1].lower(); k = norm(r["entreprise"])
            if not re.match(r"^[^@\s;]+@[^@\s;]+\.[a-z]{2,}$", r["email"], re.I): print("EMAIL INVALIDE", r["entreprise"], r["email"]); pb += 1
            if not r.get("source", "").startswith("http"): print("SANS SOURCE", r["entreprise"]); pb += 1
            if d in doms or d in seen: print("DOMAINE DÉJÀ VU", r["entreprise"], d); pb += 1
            seen.add(d)
            for a, b in names.items():
                if len(a) > 3 and len(k) > 3 and (k.startswith(a) or a.startswith(k) or difflib.SequenceMatcher(None, a, k).ratio() > .85):
                    print("NOM PROCHE", r["entreprise"], "~", b); pb += 1
            if r.get("variante") not in P["variantes"]: print("VARIANTE INCONNUE", r["entreprise"], r.get("variante")); pb += 1
            if not mx(d): print("SANS MX", r["entreprise"], d); pb += 1
print(n, "entreprises contrôlées,", pb, "alertes")
