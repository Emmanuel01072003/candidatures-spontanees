# Change le statut de lignes du suivi.
# Usage : python3 -I statut.py CAMPAGNE "ENVOYÉE" 1-10 12 15-20     (ENVOYÉE met aussi la date du jour)
#         python3 -I statut.py CAMPAGNE "NON DÉLIVRÉE (adresse inexistante)" 37
#         python3 -I statut.py CAMPAGNE --offres "POSTULÉ le 08/12" 4 7   (suivi_offres.csv)
import csv, datetime, os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import campagne, ecrire_suivi, lire_suivi, nums
D, P = campagne(sys.argv)
a = sys.argv[2:]
if a[0] == "--offres":
    p = os.path.join(D, "suivi_offres.csv")
    with open(p, encoding="utf-8") as f: rows = list(csv.DictReader(f, delimiter=";"))
    ns = nums(a[2:])
    for r in rows:
        if int(r["n"]) in ns: r["statut"] = a[1]
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";"); w.writeheader(); w.writerows(rows)
else:
    rows = lire_suivi(D); ns = nums(a[1:])
    for r in rows:
        if int(r["n"]) in ns:
            r["statut"] = a[0]
            if a[0] == "ENVOYÉE": r["date"] = datetime.date.today().isoformat()
    ecrire_suivi(D, rows)
print(Counter(r["statut"].split(" ")[0] for r in rows))
