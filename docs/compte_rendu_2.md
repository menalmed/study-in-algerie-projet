# Compte rendu 2 (à compléter après l'exécution du notebook)

## Ce qui a été réalisé

- **Passages** : 74 passages courts (130 mots visés) dans `corpus/passages.json`, chacun avec son
  document, sa page, sa date et sa source.
- **12 questions annotées** dans `evaluation/questions.json` : 8 directes, 1 datée, 1 combinée et 2 hors
  périmètre. Elles ont été écrites avant la mesure et non modifiées ensuite. Un test vérifie que
  chaque passage de référence existe bien dans les documents.
- **Trois recherches** : par mots (BM25), par le sens (`multilingual-e5-small`) et hybride (fusion des rangs).
- **Assistant** au format (a) réponse courte, (b) explication, (c) documents et dates, (d) confiance et limites.
- **Refus** : prédiction d'une décision, information absente, réponse du modèle sans citation valable.
- **Contrôle des inventions** : un nombre écrit par le modèle mais absent des passages est signalé.

## Résultats de la recherche

| Bon passage | BM25 | Sens | Hybride |
|---|---|---|---|
| en premier | 3/10 | à mesurer | à mesurer |
| dans les 3 premiers | 6/10 | à mesurer | à mesurer |
| dans les 5 premiers | 6/10 | à mesurer | à mesurer |

Les 4 échecs de BM25 :

| Question | Pourquoi |
|---|---|
| Q02, équivalence du baccalauréat | la page du ministère parle de « diplôme étranger », pas de baccalauréat |
| Q05, « combien touche un boursier » | le document dit « montant mensuel de la bourse » |
| Q07, « chambre en cité universitaire » | le document dit « hébergement » |
| Q10, visa et candidature | question combinée : les deux informations doivent être trouvées |

## Difficultés

- BM25 échoue quand la question n'emploie pas les mots du document.
- Sans le modèle commun, la question Q12 (moyenne pour entrer en médecine) n'est pas refusée : ses mots
  existent dans le corpus, mais pas la réponse. Seul un modèle qui lit les passages peut le voir.
- La page du ministère sur les bourses ne nomme pas la licence et n'a pas de date.

## Usage de l'IA

Claude Code a été utilisé pour écrire le code, les tests, les 12 questions et ce brouillon.
