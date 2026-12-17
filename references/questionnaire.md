# Questionnaire de départ (à chaque activation de la skill)

Le questionnaire se fait avec l'outil **AskUserQuestion** : des cases à cocher, en plusieurs vagues.
Contraintes de l'outil : 4 questions au plus par appel, 2 à 4 options par question, et une option « Autre » (texte libre) ajoutée automatiquement.
L'en-tête (`header`) fait 12 caractères au plus.

Chaque question nomme la personne et se comprend seule : l'utilisateur ne voit parfois que la fenêtre de questions.
Si l'utilisateur ne connaît pas une réponse, il la demande à la personne : ne jamais deviner.

## Quand le poser

- **Nouvelle campagne** : les vagues 1 à 4 en entier, après lecture du CV et avant de générer le moindre document.
- **Reprise d'une campagne** (profil.json existe) : la vague 1 et la vague 4. Pour chaque question, mettre en premier la réponse déjà notée, suivie de « (actuel) ».
  Puis une seule question pour les compétences : « Les compétences confirmées le JJ/MM sont-elles toujours exactes ? » (Oui, toujours exactes / Non, je veux les revoir → refaire la vague 3).
  La situation change souvent entre deux lots : diplôme délivré, nouveau score de langue, poste trouvé, nouvelle ville.

## Vague 1 – Situation (4 questions, choix unique)

1. **Diplôme** (`Diplôme`) : « Où en est le diplôme de <Prénom> ? »
   - Diplôme délivré
   - Tout validé, diplôme en attente : préciser quoi en « Autre » (TOEIC, stage, jury…)
   - En dernière année, soutenance à venir
   - Pas de diplôme dans ce domaine
   → Seul « Diplôme délivré » autorise le mot « diplômé » dans les mails, lettres et CV. Sinon écrire la situation exacte, par exemple « élève ingénieur en fin de cursus, diplôme délivré après validation du TOEIC ».
2. **Autorisation de travail** (`Travail FR`) : « <Prénom> peut-il travailler en France à plein temps ? »
   - Oui, sans restriction (nationalité UE ou titre de séjour salarié)
   - Oui, après changement de statut (APS, titre étudiant à faire évoluer)
   - Non, ou à vérifier
3. **Disponibilité** (`Dispo`) : « Quand <Prénom> peut-il commencer ? »
   - Immédiatement
   - Sous 1 mois
   - À une date précise (en « Autre »)
4. **Permis et véhicule** (`Permis`) : « Quelle est sa situation pour le permis ? »
   - Permis B et véhicule
   - Permis B sans véhicule
   - Pas de permis

## Vague 2 – Recherche (4 questions)

1. **Contrats** (`Contrats`, choix multiple) : « Quels contrats <Prénom> accepte-t-il ? » CDI, CDD, Intérim / mission, VIE / alternance / stage.
2. **Mobilité** (`Mobilité`) : « Jusqu'où <Prénom> peut-il aller ? » Sa ville + environ 50 km / Sa région / France entière / France et étranger.
3. **Langues** (`Langues`) : « Quel est son niveau d'anglais, prouvé ou réel ? » Score TOEIC ou autre test (valeur en « Autre ») / Courant (C1 et plus) / Intermédiaire (B1-B2) / Notions.
   → Ne jamais écrire un score ou un niveau qui n'a pas été donné ici.
4. **Prétentions** (`Salaire`) : « Quelles prétentions salariales donner si un formulaire les demande ? » Selon la grille de l'entreprise / Une fourchette (en « Autre ») / Ne pas répondre.

## Vague 3 – Compétences (choix multiples, autant d'appels que nécessaire)

1. Extraire du CV **toutes** les compétences : logiciels, langages, matériels, méthodes, normes, savoir-faire, langues, certifications.
2. Les grouper par catégorie (CAO, Programmation, Normes, Qualité…), 4 compétences au plus par question. Découper une grosse catégorie en plusieurs questions.
3. Chaque question : « Quelles compétences <catégorie> <Prénom> maîtrise-t-il vraiment, au point d'en parler en entretien ? » avec `multiSelect: true`.
4. Une case **non cochée** est retirée de `cv > competences`, de `vocabulaire` et des arguments de mail et de lettre.
   Ce qui est écrit en « Autre » est ajouté, s'il est réel.
5. Terminer par : « Y a-t-il des compétences réelles qui ne sont pas sur le CV ? » (Non / Oui → les écrire en « Autre »).

Pourquoi : chaque compétence retenue sera mise en avant dans des centaines de candidatures adaptées. Une compétence douteuse ressortirait en entretien.

## Vague 4 – Ce lot (4 questions)

1. **Nombre** (`Volume`) : « Combien d'entreprises pour ce lot ? » 100 / 150 / 300.
2. **Secteurs** (`Secteurs`, choix multiple) : 3 ou 4 secteurs tirés du CV et des variantes, en commençant par celui que la personne préfère.
3. **Compte d'envoi** (`Envoi`) : « Depuis quel compte de <Prénom> envoyer ? » Son Gmail / Son Outlook (école ou travail). L'adresse va en « Autre » si besoin. Ce compte doit être ouvert dans Chrome.
4. **Zone** (`Zone`) : « Où chercher les entreprises ? » France entière / Sa région d'abord / Les villes listées en « Autre ».

## Enregistrer les réponses

Écrire les réponses dans `profil.json > questionnaire` :

```json
"questionnaire": {
  "date": "AAAA-MM-JJ",
  "diplome": "...", "travail_fr": "...", "dispo": "...", "permis": "...",
  "contrats": ["CDI", "CDD"], "mobilite": "...", "anglais": "...", "pretentions": "...",
  "competences_confirmees": ["..."], "competences_retirees": ["..."], "competences_ajoutees": ["..."],
  "lot": {"nombre": 150, "secteurs": ["..."], "compte": "...", "zone": "..."}
}
```

Puis reporter ces réponses dans `reponses_formulaires`, `mobilite`, les textes de mail et de lettre et `cv`. Garder l'ancien profil (`profil_avant_JJMM.json`) si quelque chose change.
