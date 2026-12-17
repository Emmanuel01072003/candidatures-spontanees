# Envoi depuis Outlook Web (Microsoft 365, interface en français)

À utiliser quand la personne envoie depuis une boîte Outlook (souvent l'adresse de son école), ouverte dans Chrome sur outlook.cloud.microsoft.

## Préparer

1. `python3 -I S/outlook_js.py CAMPAGNE installer` → `_research/outlook_installer.js` (modèles de mail, fonctions, champ proxy de fichiers).
2. `python3 -I S/outlook_js.py CAMPAGNE lot A-B` → `_research/outlook_lot.js` (adresses du lot).
3. La CSP d'Outlook bloque `eval` : coller le **contenu** des fichiers directement dans javascript_tool.
   - `outlook_lot.js` a 2 lignes : seule la ligne 1 (`window.CSQ=…`) est à exécuter. Ne jamais faire `JSON.parse` du fichier entier.
4. L'installateur ajoute un champ `<input type=file aria-label="CS proxy upload">` en bas à gauche. Le retrouver avec find/read_page pour avoir sa référence (ref).
5. `window.CSDRY=true` par défaut : faire 1 ou 2 mails à blanc (« DRY OK »), fermer les brouillons, puis `window.CSDRY=false`.

## Séquence par mail (browser_batch, 10 mails au plus par batch)

1. `file_upload` [CV, lettre] (chemins de `pieces_jointes.json`) sur le champ proxy ;
2. clic sur « Nouveau message » ;
3. attente de 3 s ;
4. javascript : `const r=csTo(); if(r!=='TO OK') throw new Error('STOP '+r); r` ;
5. `computer.type` « email; » : le destinataire doit être **tapé au clavier**, Outlook ignore une valeur injectée ;
6. javascript : `await csGo('N')` → « SENT N email » ou une erreur STOP.

`csGo` vérifie le destinataire (un seul, pas de Cc), l'objet, le corps, les 2 pièces jointes (la lettre doit porter le bon numéro), attend 4 s, puis `csSend` clique « Envoyer ». Si Outlook affiche « Veuillez attendre… » (pièces jointes encore en cours d'import), `csSend` clique OK et réessaie.

`batch.py` (voir le dossier d'une campagne précédente) peut générer le JSON des actions d'un batch en sautant les lignes déjà envoyées.

## Pièges rencontrés

- **« STOP NO COMPOSE »** : une recherche ou un autre dossier est ouvert. Fermer la recherche, revenir à la boîte de réception.
- **Connexion Chrome perdue** : ouvrir un nouvel onglet, réinstaller (installateur + ligne 1 du lot), puis vérifier les **Éléments envoyés** avant de reprendre. Le mail en cours peut être resté dans **Brouillons** : ne pas le renvoyer en double.
- **Rythme** : 10 mails par minute au plus. Au premier avertissement ou blocage de Microsoft, arrêter et passer à 100 par jour.
- **Rejets** : chercher « Non remis OR Undeliverable OR postmaster » environ une heure après le lot.
- Une boîte d'école peut être fermée après le diplôme : prévenir la personne.
