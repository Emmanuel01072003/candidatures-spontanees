# Écrit _research/exclusions.txt (« entreprise | email ») : tout ce qui a déjà été contacté ou postulé.
# À donner aux agents de recherche (chemin du fichier seulement, jamais son contenu dans une recherche web).
# Usage : python3 -I exclusions.py CAMPAGNE
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import campagne, lire_suivi
D, P = campagne(sys.argv)
L = [f"{r['entreprise']} | {r['contact']}" for r in lire_suivi(D)]
po = os.path.join(D, "suivi_offres.csv")
if os.path.exists(po):
    with open(po, encoding="utf-8") as f: L += [f"{r['entreprise']} | (offre en ligne)" for r in csv.DictReader(f, delimiter=";")]
L += [f"{x} | (exclue)" for x in P.get("exclure", [])]
os.makedirs(os.path.join(D, "_research"), exist_ok=True)
out = os.path.join(D, "_research", "exclusions.txt")
with open(out, "w", encoding="utf-8") as f: f.write("\n".join(L) + "\n")
print(len(L), "lignes ->", out)
