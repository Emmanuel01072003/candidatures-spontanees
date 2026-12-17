# Candidatures aux offres en ligne

## Trouver les offres

- **Sites :** HelloWork, Indeed, Welcome to the Jungle, APEC, France Travail, LinkedIn (consultation), et les sites carrières des grands groupes du secteur.
- **Ce qu'on garde :** les offres qui correspondent au niveau (débutant, jeune diplômé, 0 à 2 ans), au métier et aux variantes du profil.
- **Ce qu'on écarte,** avec la raison dans le champ `exclu` :
  - les offres qui exigent une nationalité, une habilitation, un permis ou une expérience que la personne n'a pas ;
  - les offres expirées.

Pour chaque offre retenue, écrire dans `_research/offres.json` :
- n, entreprise, intitule_exact, ville, contrat, url_offre, mode_candidature ;
- missions, competences et profil, recopiés de l'annonce.

Puis lancer `python3 -I scripts/offres.py CAMPAGNE`. Il produit pour chaque offre :
- un CV et une lettre adaptés, dans `offres/` ;
- le message à coller dans les formulaires, dans `_research/offres_docs.json` (champ msg).

## Postuler

1. **Champs CV et lettre.** Utiliser le CV et la lettre de l'offre (upload via `file_upload` sur le champ fichier du formulaire).
2. **Réponses aux questions des formulaires.** Permis, véhicule, handicap/RQTH, autorisation de travail, disponibilité, mobilité, prétentions salariales : **les demander à la personne avant la première candidature**.
   - Les noter dans `profil.json > reponses_formulaires`.
   - Ne jamais les deviner ni reprendre celles d'une autre personne.
   - Pour une question nouvelle et sensible, s'arrêter et demander.
3. **Consentements.** Accepter les consentements obligatoires (traitement de la candidature). Refuser les options facultatives : newsletter, partage avec des partenaires, cookies non essentiels.
4. **Comptes.**
   - « Postuler sans compte » ou « Se connecter avec Google » sur le compte de la personne : possible si la personne l'a autorisé pour cette session.
   - Création de compte avec mot de passe (Workday, Taleo, SuccessFactors…) : **ne pas le faire**. Noter l'offre dans le rapport « à faire par la personne », avec le n du CV prêt dans `offres/`.
   - Ne jamais taper de mot de passe ni de code reçu par SMS ou mail. Ne jamais résoudre de CAPTCHA.
5. **Confirmation.** Attendre la confirmation affichée par le site (message ou mail), puis noter le statut :
   `python3 -I scripts/statut.py CAMPAGNE --offres "POSTULÉ le JJ/MM (confirmation affichée)" N`.
6. **Urgences.** Si une offre expire bientôt, la mettre en tête du rapport avec sa date limite.
