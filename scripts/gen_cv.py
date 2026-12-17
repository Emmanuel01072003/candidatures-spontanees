# CV ATS (une colonne, texte réel, aucune image, 1 page) — une version par variante de profil.json.
# Usage : python3 -I gen_cv.py CAMPAGNE            -> CV_<slug>_<VARIANTE>.pdf pour chaque variante
# Si le CV dépasse une page : raccourcir les textes, ou ajouter dans profil.json > cv > css par ex.
# "body { font-size:9.4pt; padding:10mm 13mm 9mm; }"
import copy, html, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import campagne, pdf, prof_dir
e = html.escape

CSS = """@page { size: A4; margin: 0; } * { box-sizing: border-box; margin:0; padding:0; }
body { width:210mm; font-family:"Helvetica Neue",Helvetica,Arial,sans-serif; font-size:9.9pt; line-height:1.36; color:#222; padding:13mm 15mm 11mm; }
h1 { font-size:20pt; text-align:center; } .t { text-align:center; font-weight:700; font-size:10.6pt; margin-top:1.2mm; color:#1f3b57; }
.c { text-align:center; font-size:9pt; margin-top:1.2mm; }
h2 { font-size:10.4pt; text-transform:uppercase; border-bottom:1px solid #333; margin-top:4.2mm; padding-bottom:.6mm; }
.row { display:flex; justify-content:space-between; margin-top:2mm; } .d { white-space:nowrap; padding-left:4mm; }
ul { margin:0.8mm 0 0 5mm; } li { margin-top:.4mm; } p { margin-top:1.6mm; text-align:justify; } .sk div { margin-top:.9mm; }"""


def build(D, P, var, titre=None, profil=None, sk=None, sk_map=None, out=None):
    C, V = P["cv"], P["variantes"][var]
    sk_map = sk_map or C["competences"]
    contact = " • ".join(x for x in [P["ville"], P.get("mobilite", ""), P["telephone"], P["email"], P.get("linkedin", "")] if x)
    h = [f"<!doctype html><html lang='fr'><head><meta charset='utf-8'><title>CV {e(P['prenom'])} {e(P['nom'])}</title><style>{CSS}{C.get('css', '')}</style></head><body>",
         f"<h1>{e(P['prenom'])} {e(P['nom'].upper())}</h1>", f"<div class='t'>{e((titre or V['titre_cv']).upper())}</div>",
         f"<div class='c'>{e(contact)}</div>", "<h2>Profil</h2>", f"<p>{e(profil or V['profil_cv'])}</p>"]
    if C.get("experiences"):
        h.append("<h2>Expérience professionnelle</h2>")
        for x in C["experiences"]:
            h.append(f"<div class='row'><span><b>{e(x['poste'])}</b> – {e(x['entreprise'])}</span><span class='d'>{e(x['dates'])}</span></div><ul>"
                     + "".join(f"<li>{e(b)}</li>" for b in x.get("puces", [])) + "</ul>")
    h.append("<h2>Compétences</h2><div class='sk'>")
    for k in (sk or V.get("ordre_competences") or list(sk_map)):
        lab, val = sk_map[k]; h.append(f"<div><b>{e(lab)} :</b> {e(val)}</div>")
    h.append("</div>")
    if C.get("projets"):
        h.append(f"<h2>{e(C.get('titre_projets', 'Projets'))}</h2><ul>")
        for p in C["projets"]: h.append(f"<li><b>{e(p['titre'])} :</b> {e(p['texte'])}</li>")
        h.append("</ul>")
    h.append("<h2>Formation</h2>")
    for f in C.get("formation", []):
        h.append(f"<div class='row'><span><b>{e(f['diplome'])}</b> – {e(f['ecole'])}</span><span class='d'>{e(f['dates'])}</span></div>"
                 + (f"<ul><li>{e(f['detail'])}</li></ul>" if f.get("detail") else ""))
    if C.get("divers"):
        h.append(f"<h2>{e(C.get('titre_divers', 'Langues et activités'))}</h2><div class='sk'>"
                 + "".join(f"<div><b>{e(a)} :</b> {e(b)}</div>" for a, b in C["divers"]) + "</div>")
    h.append("</body></html>")
    out = out or os.path.join(D, f"CV_{P['slug']}_{var}.pdf")
    return pdf("".join(h), out, prof_dir(D))


if __name__ == "__main__":
    D, P = campagne(sys.argv)
    for var in P["variantes"]: print(build(D, P, var))
