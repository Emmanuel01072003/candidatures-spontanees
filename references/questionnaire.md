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

Le CV ne contient souvent qu'une partie de ce que la personne sait faire. Or chaque CV et chaque lettre sont adaptés à l'entreprise : plus la liste de compétences **confirmées** est complète, mieux chaque candidature colle à l'entreprise. Il faut donc proposer presque toutes les compétences que sa formation et son métier impliquent, et pas seulement celles du CV.

### Construire le catalogue (avant de poser les questions)

1. **Du CV** : toutes les compétences écrites (logiciels, langages, matériels, méthodes, normes, savoir-faire, langues, certifications).
2. **De la formation** : le programme officiel de son école et de sa spécialité, ouvert sur le site de l'école (maquette pédagogique, fiche RNCP, plaquette). Chercher avec le nom de l'école et de la spécialité, **jamais avec le nom de la personne**. Relever les cours, les outils enseignés, les méthodes et les normes au programme.
3. **Des métiers visés** : pour chaque variante (famille de postes), les compétences que les offres d'emploi de ce métier demandent le plus souvent (outils, méthodes, normes, réglementation, savoir-être techniques).
4. **De ses expériences** : ce que ses stages et projets impliquent sans l'écrire, par exemple un stage en usine agroalimentaire implique souvent HACCP, BPF, 5S, analyse de dérives et rédaction de modes opératoires.
5. Retirer les doublons et grouper par catégorie (Logiciels, Programmation, Méthodes, Normes et réglementation, Matériels et procédés, Qualité, Sécurité, Gestion de projet, Langues…). Viser 40 à 80 compétences, selon le métier.

### Poser les questions

1. 4 compétences au plus par question, 4 questions par appel. Enchaîner les appels jusqu'à couvrir tout le catalogue, en commençant par les catégories les plus utiles aux variantes.
2. Chaque question : « Parmi ces compétences <catégorie>, lesquelles <Prénom> a-t-il vraiment pratiquées (cours avec projet, stage, travail) et pourrait expliquer en entretien ? » avec `multiSelect: true`.
3. Dans la description de chaque option, préciser son origine : « sur le CV », « au programme de l'école », « demandée dans les offres » ou « liée à son stage chez X ». L'utilisateur sait ainsi ce qui est nouveau.
4. Une case **non cochée** n'est utilisée nulle part : ni CV, ni lettre, ni mail, ni `vocabulaire`. Une compétence du CV non cochée est retirée.
5. Terminer par deux questions :
   - « Y a-t-il des compétences réelles qui manquent encore ? » (Non / Oui, à écrire en « Autre ») ;
   - « Parmi les compétences cochées, lesquelles sont seulement des notions ? » (choix multiple sur les nouvelles ; « Aucune »). Les notions vont dans le CV avec « (notions) » et ne sont jamais mises en avant dans une lettre.

Pourquoi : chaque compétence retenue sera mise en avant dans des centaines de candidatures adaptées, et une compétence non maîtrisée ressortirait en entretien. À l'inverse, une compétence réelle oubliée prive la personne des entreprises qui la cherchent.

### Utiliser le catalogue confirmé

- Ajouter les compétences confirmées absentes du CV dans `cv > competences`, à leur place dans la bonne catégorie.
- Relier chacune aux mots des offres dans `vocabulaire`, pour que `gen_cv.py` et `gen_lm.py` la mettent en avant quand l'activité de l'entreprise (`categorie`) s'y rapporte.
- Signaler dans le rapport les compétences ajoutées au CV d'origine.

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
  "competences_confirmees": ["..."], "competences_retirees": ["..."], "competences_ajoutees": ["..."], "competences_notions": ["..."],
  "lot": {"nombre": 150, "secteurs": ["..."], "compte": "...", "zone": "..."}
}
```

Puis reporter ces réponses dans `reponses_formulaires`, `mobilite`, les textes de mail et de lettre et `cv`. Garder l'ancien profil (`profil_avant_JJMM.json`) si quelque chose change.
