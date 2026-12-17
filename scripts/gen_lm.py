# Lettre de motivation PDF au nom de l'entreprise.
# Usage : python3 -I gen_lm.py CAMPAGNE VARIANTE "Entreprise" "Intitulé du poste ou vide" sortie.pdf ["mot1;mot2;..."]
import html, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import campagne, date_fr, de, pdf, prof_dir
e = html.escape


def lettre(D, P, var, ent, poste, out, keys=(), lien_cle="lien_offre"):  # lien_cle="lien_entreprise" pour une candidature spontanée
    V, L = P["variantes"][var], P["lettre"]
    nom = f"{P['prenom']} {P['nom']}"
    objet = f"Candidature au poste « {e(poste)} »" if poste else e(V.get("objet_lettre", f"Candidature pour un poste {V['poste']}"))
    cible = f"le poste « {e(poste)} » au sein {e(de(ent, P))}" if poste else f"un poste {e(V['poste'])} au sein {e(de(ent, P))}"
    lien = f"<p>{e(L[lien_cle].replace('{MOTS}', ', '.join(keys[:4])))}</p>" if keys and L.get(lien_cle) else ""
    doc = f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Lettre de motivation {e(nom)}</title><style>
@page {{ size: A4; margin: 0; }} * {{ box-sizing: border-box; margin:0; padding:0; }}
body {{ width:210mm; font-family:"Helvetica Neue",Helvetica,Arial,sans-serif; font-size:10.6pt; line-height:1.5; color:#222; padding:20mm 22mm; }}
.exp {{ font-weight:700; color:#1f3b57; font-size:12pt; }} .co {{ margin-top:1mm; }} .dest {{ margin-top:10mm; text-align:right; }}
.date {{ margin-top:6mm; text-align:right; }} .obj {{ margin-top:10mm; font-weight:700; }} p {{ margin-top:4.5mm; text-align:justify; }}
.sig {{ margin-top:10mm; font-weight:700; }}</style></head><body>
<div class="exp">{e(nom)}</div><div class="co">{e(P['ville'])}<br>{e(P['telephone'])} • {e(P['email'])}</div>
<div class="dest">{e(ent)}<br>Service recrutement</div><div class="date">{e(P.get('ville_lettre', P['ville']))}, le {date_fr()}</div>
<div class="obj">Objet : {objet}</div><p>Madame, Monsieur,</p>
<p>{e(L['intro'])} {cible}.</p><p>{e(V['arg_lettre'])}</p>{lien}<p>{e(V['pourquoi'])}</p>
<p>{e(L['dispo'])}</p><p>{e(L['formule'])}</p><div class="sig">{e(nom)}</div></body></html>"""
    return pdf(doc, out, prof_dir(D))


if __name__ == "__main__":
    D, P = campagne(sys.argv)
    var, ent, poste, out = sys.argv[2:6]
    keys = [k for k in (sys.argv[6].split(";") if len(sys.argv) > 6 else []) if k]
    print(lettre(D, P, var, ent, poste, out, keys))
