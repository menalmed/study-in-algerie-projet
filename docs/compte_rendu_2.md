# Compte rendu 2 : recherche documentaire, évaluation et réponses sourcées

## Ce qui a été réalisé

- **Passages** : 74 passages courts (130 mots visés) dans `corpus/passages.json`, chacun avec son
  document, sa page, sa date et sa source.
- **12 questions annotées** dans `evaluation/questions.json` : 8 directes, 1 datée, 1 combinée et 2 hors
  périmètre. Elles ont été écrites avant la mesure. Seule Q02 a changé
  ensuite : l'enseignant a demandé d'y mettre le cas exact de l'équivalence du baccalauréat. Un test vérifie que
  chaque passage de référence existe bien dans les documents.
- **Trois recherches** : par mots (BM25), par le sens (`multilingual-e5-small`) et hybride (fusion des rangs).
- **Assistant** au format (a) réponse courte, (b) explication, (c) documents et dates, (d) confiance et limites.
- **Refus** : prédiction d'une décision, information absente, réponse du modèle sans citation valable.
- **Contrôle des inventions** : un nombre écrit par le modèle mais absent des passages est signalé.

## Corrections demandées par l'enseignant (retour du 27/12)

1. **Sources contradictoires** : l'assistant affiche toutes les valeurs avec leur source et leur date.
   Il donne la priorité à la source datée la plus récente de l'établissement concerné. Exemple :
   « Combien de photos d'identité pour s'inscrire à Tizi-Ouzou ? » donne 3, 1 et 4, avec priorité à 3
   (UMMTO, 24/06/2026).
2. **Documents sans date** : 3 des 6 ont été datés grâce au plan du site du ministère (D06 : 02/03/2022,
   D07 : 08/07/2024, D08 : 04/09/2023). Les 3 autres sont marqués « date non précisée ».
3. **Équivalence du baccalauréat** : c'est la question Q02, avec D07 comme source attendue. BM25 ne la
   trouve pas dans les 5 premiers résultats, et la recherche par le sens non plus (analyse ci-dessous).

## Résultats de la recherche

Mesure faite le 28/12/2026 avec GitHub Actions (détail : `evaluation/resultats_recherche.md`).

| Bon passage | BM25 | Sens | Hybride |
|---|---|---|---|
| en premier | 3/10 | 2/10 | **4/10** |
| dans les 3 premiers | **6/10** | 5/10 | 5/10 |
| dans les 5 premiers | 6/10 | **7/10** | **7/10** |

**Choix : la recherche hybride.** L'assistant utilise les 5 premiers passages. Sur ce critère, le sens et
l'hybride sont à égalité (7/10), et l'hybride met plus souvent le bon passage en premier (4 contre 2).
L'écart avec BM25 est d'une seule question sur 10 : c'est une tendance, pas une preuve.

### Trois erreurs analysées

- **Q02, équivalence du baccalauréat** : la page attendue du ministère (D07) manque avec les trois méthodes.
  Elle parle de « diplôme étranger », jamais de baccalauréat. La recherche par le sens retrouve
  quand même un passage utile que BM25 manque : la liste des pièces de l'équivalence du bac dans le
  dépliant UMMTO (D03-03, rang 2).
- **Q07, chambre en cité universitaire** : le document dit « hébergement ». Le sens le trouve (rang 4),
  BM25 non, et la fusion le fait sortir des 5 premiers : l'hybride peut perdre un bon résultat.
- **Q10, visa et candidature** : question double. BM25 trouve la partie visa, le sens trouve la partie
  candidature, aucune méthode ne trouve les deux. Une piste est de couper la question en deux.

À l'inverse, Q05 (« combien touche un boursier ») passe d'absent avec BM25 au rang 1 avec le sens.

## Difficultés

- **Modèle commun pas encore essayé** : la page de connexion de Groq affiche une erreur, donc pas de clé.
  Le code est testé avec un faux modèle. Sans clé, l'assistant montre des extraits non rédigés.
- **Google Colab indisponible** (« backend non attribué ») : la mesure a été faite avec GitHub Actions.
- Sans le modèle commun, la question Q12 (moyenne pour entrer en médecine) n'est pas refusée : ses mots
  existent dans le corpus, mais pas la réponse. Seul un modèle qui lit les passages peut le voir.
- La page du ministère sur les bourses ne nomme pas la licence et date de mars 2022.

## Usage de l'IA

Claude Code a été utilisé pour écrire le code, les tests, les 12 questions et ce compte rendu, et pour
lancer les mesures.
