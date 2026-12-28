# Compte rendu 2 (à compléter après l'exécution du notebook)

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
   trouve pas dans les 5 premiers résultats ; l'écart avec la recherche par le sens reste à mesurer.

## Résultats de la recherche

| Bon passage | BM25 | Sens | Hybride |
|---|---|---|---|
| en premier | 3/10 | à mesurer | à mesurer |
| dans les 3 premiers | 6/10 | à mesurer | à mesurer |
| dans les 5 premiers | 6/10 | à mesurer | à mesurer |

Les 4 échecs de BM25 :

| Question | Pourquoi |
|---|---|
| Q02, équivalence du baccalauréat | source attendue D07 ; la page du ministère parle de « diplôme étranger », pas de baccalauréat |
| Q05, « combien touche un boursier » | le document dit « montant mensuel de la bourse » |
| Q07, « chambre en cité universitaire » | le document dit « hébergement » |
| Q10, visa et candidature | question combinée : les deux informations doivent être trouvées |

## Difficultés

- BM25 échoue quand la question n'emploie pas les mots du document.
- Sans le modèle commun, la question Q12 (moyenne pour entrer en médecine) n'est pas refusée : ses mots
  existent dans le corpus, mais pas la réponse. Seul un modèle qui lit les passages peut le voir.
- La page du ministère sur les bourses ne nomme pas la licence et date de mars 2022.

## Usage de l'IA

Claude Code a été utilisé pour écrire le code, les tests, les 12 questions et ce brouillon.
