# Outils communs. Chaque script reçoit en 1er argument le dossier de campagne (qui contient profil.json).
import csv, datetime, glob, json, os, re, shutil, subprocess, sys, unicodedata

MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
SUIVI = "suivi_candidatures.csv"
CHAMPS = ["n", "date", "entreprise", "contact", "cv_envoye", "ville", "region", "statut", "source_email", "reponse"]


def campagne(argv):
    if len(argv) < 2 or not os.path.isfile(os.path.join(argv[1], "profil.json")):
        sys.exit("1er argument : dossier de campagne contenant profil.json")
    d = os.path.abspath(argv[1])
    with open(os.path.join(d, "profil.json"), encoding="utf-8") as f:
        return d, json.load(f)


def date_fr(d=None):
    d = d or datetime.date.today()
    return f"{'1er' if d.day == 1 else d.day} {MOIS[d.month - 1]} {d.year}"


def safe(s, n=40):
    return re.sub(r"[^A-Za-z0-9]+", "_", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()).strip("_")[:n]


def clean(n):
    n = re.sub(r"\s*\(.*?\)", "", n).strip()
    n = re.sub(r"\s+(SAS|SA|SARL|SASU|EURL)$", "", n, flags=re.I)
    return n.strip(" -–")


def de(n, P=None):
    """« de X » / « d'X » / « du Groupe X »… ; les noms à h aspiré se listent dans profil.json > h_aspire."""
    n = n.strip()
    if re.match(r"(?i)^(groupe|cabinet|bureau|laboratoire|centre)\b", n): return "du " + n
    if re.match(r"(?i)^les[\s-]", n): return "des " + n[4:]
    if re.match(r"(?i)^le\s", n): return "du " + n[3:]
    if re.match(r"(?i)^one\b", n): return "de " + n  # One… se prononce « wan »
    if re.match(r"(?i)^(soci[ée]t[ée]|compagnie)\b", n): return "de la " + n
    if re.match(r"(?i)^(entreprise|atelier|agence)\b", n): return "de l'" + n
    for h in (P or {}).get("h_aspire", []):
        if n.lower().startswith(h.lower()): return "de " + n
    if re.match(r"(?i)^y[aeiouéèê]", n): return "de " + n  # Yes…, Yo… : y consonne
    if re.match(r"(?i)^[aeiouyhéèêàâîô]", n): return "d'" + n
    return "de " + n


def mail(P, var, ent):
    """Objet et corps du mail de candidature spontanée."""
    V, M = P["variantes"][var], P["mail"]
    corps = (f"Madame, Monsieur,\n\n{M['intro']} {V['poste']} au sein {de(clean(ent), P)}.\n\n{V['arg_mail']}\n\n"
             f"{M['dispo']}\n\n{M['formule']}\n\n{M['signature']}")
    return V["objet_mail"], corps


def chrome():
    for c in [os.environ.get("CHROME", ""), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Chromium.app/Contents/MacOS/Chromium",
              shutil.which("google-chrome") or "", shutil.which("chromium") or "", shutil.which("chromium-browser") or "",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe"]:
        if c and os.path.exists(c): return c
    sys.exit("Chrome introuvable : définir la variable CHROME=chemin/vers/chrome")


def pdf(html, out, prof):
    """HTML -> PDF A4 avec Chrome headless (profil Chrome séparé, jamais celui de la personne)."""
    tmp = out[:-4] + ".html"
    with open(tmp, "w", encoding="utf-8") as f: f.write(html)
    subprocess.run([chrome(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--user-data-dir=" + prof,
                    "--print-to-pdf=" + out, tmp], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    os.remove(tmp)
    if not os.path.exists(out): sys.exit("PDF non créé : " + out)
    return out


def prof_dir(D):
    p = os.path.join(D, "_research", "chrome-pdf"); os.makedirs(p, exist_ok=True); return p


def lire_suivi(D):
    p = os.path.join(D, SUIVI)
    if not os.path.exists(p): return []
    with open(p, encoding="utf-8") as f: return list(csv.DictReader(f, delimiter=";"))


def ecrire_suivi(D, T):
    with open(os.path.join(D, SUIVI), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CHAMPS, delimiter=";", extrasaction="ignore"); w.writeheader(); w.writerows(T)


def mx(dom):
    """True si le domaine a un serveur mail (dig, sinon nslookup)."""
    if shutil.which("dig"):
        return bool(subprocess.run(["dig", "+short", "+time=3", "MX", dom], capture_output=True, text=True).stdout.strip())
    r = subprocess.run(["nslookup", "-type=mx", dom], capture_output=True, text=True).stdout
    return "mail exchanger" in r


def nums(args):
    ns = set()
    for a in args:
        if "-" in a: x, y = map(int, a.split("-")); ns |= set(range(x, y + 1))
        else: ns.add(int(a))
    return ns
