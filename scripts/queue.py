# Prépare un lot d'envoi : lettres PDF, file d'attente pour Gmail, lignes « À ENVOYER » dans le suivi.
# Usage : python3 -I queue.py CAMPAGNE PREMIER_N NB fichier1.csv [fichier2.csv ...]
# CSV d'entrée (séparateur ;) : entreprise;email;variante;ville;region;categorie;source
import csv, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import campagne, clean, de, ecrire_suivi, lire_suivi, safe
from gen_lm import lettre
from gen_cv import build

# Option profil.json > "cv_par_entreprise": true : CV et lettre adaptés à chaque entreprise, à partir de sa catégorie.
# On ne fait que réordonner et mettre en avant des compétences réelles (règles « vocabulaire ») ; rien n'est ajouté.
def mots_ent(r, P):
    txt = (r.get("categorie", "") + " " + r.get("entreprise", "")).lower(); out = []
    for pat, item in P.get("vocabulaire", []):
        if re.search(pat, txt, re.I) and item not in out: out.append(item)
    return out


def cv_ent(D, P, v, ent, keys, out):
    import copy
    V = P["variantes"][v]; SK = copy.deepcopy(P["cv"]["competences"])
    def reorder(line):
        items = [x.strip() for x in re.split(r",|;", line)]
        first = [x for x in items if any(k.lower() in x.lower() or x.lower() in k.lower() for k in keys)]
        return ", ".join(first + [x for x in items if x not in first])
    for k in SK: SK[k] = [SK[k][0], reorder(SK[k][1])]
    sc = {k: sum(1 for x in keys if x.lower() in SK[k][1].lower()) for k in SK}
    ordre = sorted(V.get("ordre_competences") or list(SK), key=lambda k: -sc[k])
    base = V["profil_cv"].rsplit(" Je recherche", 1)
    fin = (" Je recherche" + base[1]) if len(base) > 1 else ""
    for n in (5, 3, 0):
        lien = (" Compétences clés : " + ", ".join(keys[:n]) + ".") if keys and n else ""
        prof = base[0] + lien + fin  # le nom de l'entreprise n'apparaît ni dans le CV ni dans son nom de fichier
        f = build(D, P, v, profil=prof, sk=ordre, sk_map=SK, out=out)
        if len(re.findall(rb"/Type\s*/Page[^s]", open(f, "rb").read())) <= 1: return f
    return f

D, P = campagne(sys.argv)
START, NB, FILES = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
T = lire_suivi(D)
if any(int(r["n"]) >= START for r in T): sys.exit("numéros déjà utilisés : prendre PREMIER_N = dernier n + 1")
PUBLIC = re.compile(r"^(gmail\.com|hotmail\.\w+|outlook\.\w+|live\.\w+|yahoo\.\w+|orange\.fr|wanadoo\.fr|free\.fr|sfr\.fr|laposte\.net|neuf\.fr|geometre-expert\.fr)$", re.I)
doms = {(c if PUBLIC.search(c.split("@")[-1]) else c.split("@")[-1]) for c in (r["contact"].strip().lower() for r in T)}
EXC = set(P.get("exclure", []))
FAIBLE = re.compile(P.get("tri", {}).get("categories_faibles", "$^"), re.I)
PRIO = P.get("tri", {}).get("variantes_prioritaires", [])
RECRUT = re.compile(r"^(recrut|rh|jobs?|emploi|career|carriere|candidat|cv|talent|job)", re.I)
L = []
for fp in FILES:
    with open(fp, encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            d = r["email"].split("@")[-1].lower()
            if PUBLIC.search(d): d = r["email"].strip().lower()  # domaine partagé : on compare l'adresse entière
            if r["entreprise"] in EXC or d in doms or r["variante"] not in P["variantes"]: continue
            doms.add(d); L.append(r)

def score(r):  # adresses RH d'abord, variantes prioritaires, catégories faibles en dernier
    rh = RECRUT.match(r["email"])
    return (0 if rh else 1) + (0 if not PRIO or r["variante"] in PRIO else 1) + (2 if FAIBLE.search(r.get("categorie", "")) and not rh else 0)

L.sort(key=score); L = L[:NB]
R = os.path.join(D, "_research"); os.makedirs(R, exist_ok=True); os.makedirs(os.path.join(D, "lettres"), exist_ok=True)
qp, ap = os.path.join(R, "file_envoi.json"), os.path.join(R, "pieces_jointes.json")
Q = json.load(open(qp)) if os.path.exists(qp) else {}
A = json.load(open(ap)) if os.path.exists(ap) else {}
for i, r in enumerate(L):
    n = START + i; e = clean(r["entreprise"]); v = r["variante"]
    lm = os.path.join(D, "lettres", f"LM_{P['slug']}_{n:03d}_{safe(e)}.pdf")
    keys = mots_ent(r, P) if P.get("cv_par_entreprise") else []
    lettre(D, P, v, e, "", lm, keys, "lien_entreprise")
    Q[str(n)] = [r["email"].strip().lower(), de(e, P), v]
    A[str(n)] = [os.path.join(D, f"CV_{P['slug']}_{v}.pdf"), lm]
    if P.get("cv_par_entreprise"):
        dn = os.path.join(D, "cv", f"{n:03d}_{safe(e)}"); os.makedirs(dn, exist_ok=True)
        A[str(n)][0] = cv_ent(D, P, v, e, keys, os.path.join(dn, f"CV_{P['slug']}.pdf"))
    if not os.path.exists(A[str(n)][0]): sys.exit("CV manquant : lancer gen_cv.py d'abord")
    T.append(dict(n=n, date="", entreprise=r["entreprise"], contact=r["email"].strip().lower(), cv_envoye=v, ville=r.get("ville", ""),
                  region=r.get("region", ""), statut="À ENVOYER", source_email=r.get("source", "")))
json.dump(Q, open(qp, "w"), ensure_ascii=False); json.dump(A, open(ap, "w"), ensure_ascii=False)
ecrire_suivi(D, T)
print(len(L), "ajoutées :", START, "à", START + len(L) - 1) if L else print("aucune entreprise nouvelle")
