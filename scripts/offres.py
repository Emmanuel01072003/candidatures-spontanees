# CV + lettre + message adaptés à chaque offre en ligne. Aucune compétence ajoutée : on réordonne et on met en avant
# ce qui existe déjà dans profil.json (règles « vocabulaire »).
# Entrée : _research/offres.json = [{"n":1,"entreprise":"…","intitule_exact":"…","ville":"…","contrat":"CDI","url_offre":"…",
#          "mode_candidature":"…","missions":[…],"competences":[…],"profil":"…","variante":"(facultatif)","mots_cles":["(facultatif)"],"exclu":"(raison, facultatif)"}]
# Sortie : offres/CV_…_offreNN_….pdf, offres/LM_…, _research/offres_docs.json (avec le message pour les formulaires),
#          suivi_offres.csv (lignes ajoutées en « À FAIRE » ou « EXCLUE »).
# Usage : python3 -I offres.py CAMPAGNE [n1 n2 ...]
import copy, csv, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import campagne, safe
from gen_cv import build
from gen_lm import lettre

D, P = campagne(sys.argv)
R = os.path.join(D, "_research"); O = os.path.join(D, "offres"); os.makedirs(O, exist_ok=True)
VOC = P.get("vocabulaire", [])


def mots(o):
    txt = " ".join([o.get("intitule_exact", "")] + o.get("missions", []) + o.get("competences", []) + [o.get("profil", "")]).lower()
    out = []
    for pat, item in VOC:
        if re.search(pat, txt, re.I) and item not in out: out.append(item)
    return out


def variante(o):
    if o.get("variante") in P["variantes"]: return o["variante"]
    t = (o.get("intitule_exact") or "").lower()
    for v, V in P["variantes"].items():
        if V.get("mots_titre") and re.search(V["mots_titre"], t, re.I): return v
    return list(P["variantes"])[0]


def titre(t):
    t = re.sub(r"\s*[\(\-–]?\s*(H/F|F/H|H / F|F / H|M/F|\(H/F\)|\(F/H\))\s*\)?", "", t or "", flags=re.I)
    t = re.sub(r"^\s*(CDI|CDD|Stage|Alternance)\s*[-–:]\s*", "", t, flags=re.I)
    # garder l'intitulé seul : pas de ville, de référence, de société ni de « Junior à Senior »
    parts = re.split(r"\s+[-–|]\s+", t)
    if len(parts) > 1 and len(parts[0].split()) < 3:  # « AI Engineer - Agentic », « Consultant·e - Cybersécurité »
        a, b = parts[0], parts[1]
        t = b if re.sub(r"[·.()e]+$", "", a.lower())[:8] == b.lower()[:len(re.sub(r"[·.()e]+$", "", a.lower())[:8])] else a + " – " + b
    else:
        t = parts[0]
    t = re.sub(r"\s+(junior|confirmé|senior)\s+à\s+(senior|confirmé|expert)\b", r" \1", t, flags=re.I)
    return re.sub(r"\s*-\s*(CDI|CDD|Stage|Alternance)\s*$", "", t, flags=re.I).strip(" -–")


def reorder(line, keys):
    items = [x.strip() for x in re.split(r",|;", line)]
    first = [x for x in items if any(k.lower() in x.lower() or x.lower() in k.lower() for k in keys)]
    return ", ".join(first + [x for x in items if x not in first])


def message(o, var, poste, keys):
    M, V = P["mail"], P["variantes"][var]
    s = f"Madame, Monsieur,\n\n{P['lettre']['intro']} le poste « {poste} ».\n\n{V['arg_mail']}"
    if keys and P["lettre"].get("lien_offre"): s += "\n\n" + P["lettre"]["lien_offre"].replace("{MOTS}", ", ".join(keys[:4]))
    return s + f"\n\n{M['dispo']}\n\nCordialement,\n{P['prenom']} {P['nom']}\n{P['telephone']}"


def pages(f):
    return len(re.findall(rb"/Type\s*/Page[^s]", open(f, "rb").read()))


def doc(o):
    n = o["n"]; var = variante(o); keys = o.get("mots_cles") or mots(o)  # mots_cles : correction manuelle si le vocabulaire se trompe
    ent = re.sub(r"\s*\(.*?\)", "", o["entreprise"]).split(" - ")[0].strip(); poste = o.get("titre_court") or titre(o.get("intitule_exact"))
    V = P["variantes"][var]
    def prof(k, cand=True):
        lien = (" Compétences en lien avec ce poste : " + ", ".join(keys[:k]) + ".") if keys and k else ""
        return V["profil_cv"].rsplit(" Je recherche", 1)[0] + lien + (f" Candidature au poste « {poste} » ({ent})." if cand else "")
    SK = copy.deepcopy(P["cv"]["competences"])
    for k in SK: SK[k] = [SK[k][0], reorder(SK[k][1], keys)]
    sc = {k: sum(1 for x in keys if x.lower() in SK[k][1].lower() or x.lower() in SK[k][0].lower()) for k in SK}
    ordre = sorted(V.get("ordre_competences") or list(SK), key=lambda k: -sc[k])
    base = f"{P['slug']}_offre{n:02d}_{safe(ent)}"
    # Le CV doit tenir sur une page : on raccourcit le profil tant qu'il déborde.
    for k, cand in ((7, True), (5, True), (3, True), (5, False), (3, False), (0, False)):
        cv = build(D, P, var, titre=poste, profil=prof(k, cand), sk=ordre, sk_map=SK, out=os.path.join(O, f"CV_{base}.pdf"))
        if pages(cv) <= 1: break
    else: print("ATTENTION CV sur plus d'une page :", cv)
    lm = lettre(D, P, var, ent, poste, os.path.join(O, f"LM_{base}.pdf"), keys[:4])
    return dict(n=n, entreprise=ent, poste=poste, variante=var, mots_cles=keys, cv=cv, lm=lm, msg=message(o, var, poste, keys))


offres = json.load(open(os.path.join(R, "offres.json"), encoding="utf-8"))
only = {int(x) for x in sys.argv[2:]}
res = [doc(o) for o in offres if not o.get("exclu") and (not only or o["n"] in only)]
dp = os.path.join(R, "offres_docs.json")
old = {d["n"]: d for d in (json.load(open(dp)) if os.path.exists(dp) else [])}
old.update({d["n"]: d for d in res})
json.dump(sorted(old.values(), key=lambda d: d["n"]), open(dp, "w"), ensure_ascii=False, indent=1)

sp = os.path.join(D, "suivi_offres.csv"); F = ["n", "entreprise", "poste", "ville", "contrat", "site", "url", "cv", "statut", "reponse"]
rows = {}
if os.path.exists(sp):
    with open(sp, encoding="utf-8") as f: rows = {r["n"]: r for r in csv.DictReader(f, delimiter=";")}
for o in offres:
    k = str(o["n"])
    if k not in rows:
        d = old.get(o["n"], {})
        rows[k] = dict(n=k, entreprise=o["entreprise"], poste=o.get("intitule_exact", ""), ville=o.get("ville", ""), contrat=o.get("contrat", ""),
                       site=o.get("mode_candidature", "")[:60], url=o.get("url_offre", ""), cv=os.path.relpath(d["cv"], D) if d else "",
                       statut=("EXCLUE : " + o["exclu"]) if o.get("exclu") else "À FAIRE")
with open(sp, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=F, delimiter=";"); w.writeheader(); w.writerows(sorted(rows.values(), key=lambda r: int(r["n"])))
for r in res: print(r["n"], r["variante"], r["poste"], "|", ", ".join(r["mots_cles"][:6]))
