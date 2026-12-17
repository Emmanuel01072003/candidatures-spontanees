# Envoi par Gmail dans Chrome (Claude in Chrome)

Chaque mail part du Gmail de la personne et comporte un objet, un corps, le CV de la variante et la lettre à son nom. Les contrôles empêchent tout envoi au mauvais destinataire ou avec la mauvaise lettre : si quoi que ce soit ne correspond pas, le script lève une erreur « STOP » et rien ne part.

## Préparation (une fois par session Chrome)

1. Charger les outils Chrome en un seul appel ToolSearch : `tabs_context_mcp`, `tabs_create_mcp`, `navigate`, `computer`, `find`, `read_page`, `javascript_tool`, `file_upload`, `browser_batch`, `get_page_text`.
2. Ouvrir Gmail sur le compte **de la personne**.
   - Avec plusieurs comptes connectés, l'URL est `mail.google.com/mail/u/N/`. Vérifier l'adresse affichée en haut à droite (avatar) avant tout envoi.
   - Si la personne n'est pas connectée, elle se connecte elle-même : ne jamais taper son mot de passe ni un code.
3. Langue de Gmail : les scripts reconnaissent l'anglais et le français.
   - Si le premier essai renvoie « NO DIALOG », « NO SEND BTN » ou « NO TOAST », regarder les libellés réels (read_page) et adapter les sélecteurs dans `gmail_js.py`.
   - Autre solution : demander à la personne de passer Gmail en anglais.
4. Générer et exécuter l'installateur :
   - lancer `python3 -I scripts/gmail_js.py CAMPAGNE installer` ;
   - lire `_research/gmail_installer.js` avec Read ;
   - passer son contenu tel quel à `javascript_tool` ;
   - le retour attendu est « installé : VAR1,VAR2… ».
   - Il crée un petit champ de fichier « CS proxy upload » en bas à gauche de la page. Le relancer après tout rechargement de Gmail.
5. Retrouver les références (elles changent à chaque session) :
   - `find` « CS proxy upload file input » donne la ref du champ proxy ;
   - `find` « Compose button » (ou « Nouveau message ») donne la ref du bouton.

## Charger un lot

1. Lancer `python3 -I scripts/gmail_js.py CAMPAGNE lot 1-40`.
2. Lire `_research/gmail_lot.js` et le passer à `javascript_tool`. Le retour attendu est « 40 adresses chargées ».
3. Les chemins des pièces jointes sont dans `_research/pieces_jointes.json` (n → [CV, lettre]).

## Test à blanc (obligatoire au premier lot)

1. Exécuter `window.CSDRY=true` dans javascript_tool.
2. Faire la séquence ci-dessous pour **un** n : elle remplit tout et vérifie tout, mais renvoie « DRY OK » sans cliquer sur Envoyer.
3. Prendre une capture d'écran du brouillon et la montrer.
4. Fermer le brouillon (bouton « Supprimer le brouillon » de la fenêtre) puis exécuter `window.CSDRY=false`.

## Séquence par mail (dans un seul browser_batch, 6 à 8 mails par batch)

Si un batch s'arrête sur une erreur, un brouillon peut rester ouvert : le regarder (capture), le terminer à la main avec `eval(localStorage.CS_SEND)` s'il est complet, sinon le supprimer, avant de continuer.


1. `file_upload` : paths = [CV, lettre] du n (tirés de pieces_jointes.json), ref = champ proxy.
2. `computer left_click` sur la ref Compose.
3. `computer wait` 2 s.
4. `javascript_tool` : `eval(localStorage.CS_TO)` (met le curseur dans le champ « À » ; sans cela la frappe peut se perdre). Retour attendu : « TO OK ».
5. `computer type` : l'adresse email du n suivie de "\n" (valide le destinataire).
6. `javascript_tool` : `window.CSN='N'; await eval(localStorage.CS_GO)`.

CS_GO déroule les étapes suivantes :
- remplir l'objet et le corps ;
- attacher les 2 fichiers ;
- vérifier que le destinataire unique est bien celui du lot ;
- vérifier que la lettre jointe porte le bon numéro ;
- attendre la fin du chargement des pièces jointes ;
- cliquer Envoyer et attendre « Message sent / Message envoyé » ;
- attendre encore 3 s.

Toute anomalie lève une erreur, ce qui arrête le batch.

Après chaque batch :
- Noter les n qui ont renvoyé « SENT ».
- Les marquer avec `python3 -I scripts/statut.py CAMPAGNE "ENVOYÉE" a-b`.
- Si un batch s'arrête ou si Chrome se déconnecte, aller dans « Envoyés » et vérifier ce qui est réellement parti avant de reprendre. Ne jamais renvoyer un mail déjà parti.

## Limites et bonnes pratiques

- Gmail personnel impose une limite d'envoi quotidienne (de l'ordre de quelques centaines). Rester sous **300 mails par jour et par compte**, en lots, pour ne pas être bloqué ou classé en spam.
- Le résultat de javascript_tool ne doit pas contenir d'URL ni de chaîne qui ressemble à un cookie : l'outil bloque ces sorties. Pour lire des mails, utiliser `get_page_text`.
- Ne pas déclencher de boîte de dialogue du navigateur (alert, confirm).

## Après l'envoi : rejets et réponses

1. **Rejets.** Chercher dans Gmail `from:mailer-daemon newer_than:2d` (ou « Address not found », « Adresse introuvable »).
   - Pour chaque rejet, marquer « NON DÉLIVRÉE (raison) » avec statut.py.
   - Chercher une autre adresse **publiée** de la même entreprise, ou une nouvelle entreprise, et l'envoyer comme remplacement.
2. **Réponses.** Lire avec `get_page_text`, puis classer : refus, accusé de réception, demande de postuler sur le site, demande d'appel, proposition d'entretien.
   - Les entretiens et les demandes d'appel vont en tête du rapport.
3. **Filtres anti-spam (MailInBlack et similaires).** Les mails « Un clic pour délivrer » restent bloqués tant qu'un humain n'a pas cliqué.
   - Ne jamais cliquer soi-même : c'est une validation anti-robot.
   - Les lister pour la personne.

## Si Gmail affiche « Oops… the system encountered a problem (#2008) »

Gmail freine le compte (souvent après 200 à 250 envois dans la journée). Les pièces jointes ne se chargent plus et CS_GO s'arrête avec `STOP ATT 0`.
1. Ne pas insister : ne pas relancer en boucle.
2. Vérifier dans « Envoyés » le dernier numéro réellement parti et marquer les envois jusqu'à lui.
3. Laisser le brouillon en cours non envoyé et reprendre le lendemain à ce numéro.
