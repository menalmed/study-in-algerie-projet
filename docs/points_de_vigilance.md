# Réponse aux points de vigilance (retour du 28/12)

Mesures faites sur les serveurs de GitHub. Détail : `evaluation/resultats_recherche.md` et
`evaluation/resultats_refus.md`.

## 1. Une preuve cohérente avec la méthode retenue

Question : « Combien touche un boursier en licence chaque mois ? » Rang du bon passage :

| Méthode | Avant | Avec le lexique |
|---|---|---|
| BM25 | absent des 5 premiers | 1 |
| Sens | 1 | 1 |
| **Hybride (retenue)** | 5 | **1** |

Pourquoi garder l'hybride : sur les 30 questions avec réponse des trois jeux, avec le lexique :

| Méthode | Bon passage en premier | Dans les 5 premiers |
|---|---|---|
| BM25 | 15/30 | 22/30 |
| Sens | 14/30 | **28/30** |
| **Hybride** | **18/30** | **28/30** |

Ces chiffres sont **indicatifs** : 10 questions par jeu, donc une question change le résultat de 10 points.

## 2. La page du ministère sur l'équivalence

Cause : la page dit « diplôme étranger », la question dit « baccalauréat ».

Solution : avant la recherche, la question est reformulée avec un petit lexique de 18 mots
(`corpus/lexique.json`), par exemple « baccalauréat » ajoute « diplôme étranger ». Les documents ne sont
pas modifiés.

| Mesure (hybride) | Sans lexique | Avec lexique |
|---|---|---|
| Rang de la page du ministère (Q02) | absente | **1** |
| 12 questions annotées, 5 premiers | 7/10 | **10/10** |
| Jeu de contrôle, 5 premiers | 9/10 | 9/10 |

**Limite** : le lexique a été écrit en regardant les 12 questions. Le gain ne se retrouve pas sur les
questions de contrôle. Le lexique corrige donc des écarts de vocabulaire connus, il n'améliore pas
la recherche en général. Il faut l'enrichir quand un nouvel écart est repéré.

## 3. Refuser sans modèle

L'ancienne règle réunissait les mots de 5 passages : « moyenne » venait de l'un, « médecine » d'un autre.
La nouvelle note demande qu'**un seul passage** réunisse les mots importants. Un mot rare compte plus.

- note sous 0,35 : refus ;
- entre 0,35 et 0,55 : extraits montrés avec « Je ne suis pas sûr que les documents répondent » ;
- au-dessus : extraits.

La question sur la moyenne pour entrer en médecine obtient 0,30 : elle est **refusée**. Jeu de contrôle :

| Questions | Refus | Doute signalé | Extraits |
|---|---|---|---|
| 10 sans réponse | 5 | 5 | **0** |
| 10 avec réponse | 2 | 1 | 7 |

**Limites** : 2 questions sur 10 sont refusées à tort (« Où manger quand on est étudiant ? »), car la note
compare des mots et non le sens. Sur le jeu de réglage, 2 questions sans réponse sur 10 passent encore,
par exemple le permis de conduire, cité dans une page sur les visas. Les seuils ont été choisis sur le jeu
de réglage, mais les notes du jeu de contrôle avaient déjà été affichées : ce contrôle n'est pas parfaitement
indépendant.
