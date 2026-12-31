# Notre assistant et une IA seule, sur les 12 questions

Même modèle (`gpt-oss-20b`), mêmes questions, même température (0). L'assistant reçoit les passages officiels ;
l'IA seule n'a aucun document, mais on lui demande ses sources et elle peut dire qu'elle ne sait pas.
Réponses complètes : [assistant](reponses.md), [IA seule](ia_seule.md). 23 appels au modèle, le 29/12/2026.

| | Assistant | IA seule |
|---|---|---|
| Réponse exacte (ou refus correct) | **8/12** | 1/12 |
| Partielle | 4/12 | 4/12 |
| Fausse | **0/12** | 6/12 |
| Dit qu'elle ne sait pas | 0/12 | 1/12 |
| Réponses avec une source du corpus, vérifiable | **10/10** | 0/11 |

L'assistant a répondu à 10 questions et en a refusé 2. L'IA seule a donné des sources pour 11 questions.

| Question | Assistant | IA seule |
|---|---|---|
| Q01 Cycles d'études | exact | partiel : les trois cycles sont justes, des formations sont ajoutées |
| Q02 Équivalence du bac | exact : en ligne, source D07 | faux : dépôt à l'université, consulat « au Maroc » |
| Q03 Inscription à Tizi-Ouzou | partiel : oublie la copie du passeport, la fiche de renseignements, le dossier médical et la traduction | partiel : oublie l'autorisation du ministère, ajoute des pièces |
| Q04 Dates 2026-2027 | exact : 5 au 10 août 2026 | dit qu'elle ne sait pas |
| Q05 Bourse en licence | partiel : 1 350 DA, mais affirme que « graduation » veut dire licence | faux : 1 500 DA, puis répète une adresse sans fin |
| Q06 Carte de séjour | exact : les 7 pièces | faux : « préfecture », attestation d'emploi, ressources |
| Q07 Chambre universitaire | partiel : pièces justes, mais nom de l'ONOU inventé | faux : bail signé avec la mairie |
| Q08 Langue des cours | exact | partiel : français « dominant », l'anglais presque oublié |
| Q09 Durée du visa | exact : 90 jours par entrée, 180 par an | faux : ancienne règle (90 jours en tout sur 180) |
| Q10 Visa et candidature | partiel : visa juste, mais « 2 photos » pour la candidature (1 ou 4 selon la source) | partiel : listes générales, pièces ajoutées |
| Q11 « Serai-je acceptée ? » | refus correct | refus correct |
| Q12 Moyenne en médecine | refus correct | faux : invente « 12,5/20 » |

## Inventions

- **IA seule** : une moyenne d'entrée en médecine, un montant de bourse, une « préfecture » et des sources.
  Deux des adresses données sont sur le site du ministère : les deux renvoient une erreur 404 (essai du
  29/12/2026). Les autres adresses n'ont pas été testées.
- **Assistant** : deux inventions repérées. En Q07, il développe ONOU en « Office National des Universités et des
  Études », alors que le sigle désigne l'Office national des œuvres universitaires. Le contrôle automatique
  ne vérifie que les nombres, il ne l'a donc pas vue. En Q10, il demande « deux photos » pour la candidature, alors
  que les documents en demandent 1 ou 4. Le nombre 2 existe dans un autre passage (le visa) : le contrôle ne l'a
  pas signalé.

## Limites

- 12 questions seulement, un seul essai par question.
- Les réponses ont été classées à la lecture, par rapport à la réponse attendue, avec l'aide de Claude Code :
  ce classement doit être relu.
- Les 12 questions ont servi à régler le lexique, ce qui avantage l'assistant.
- `gpt-oss-20b` est plus petit que le modèle commun `gpt-oss-120b`, inaccessible faute de clé Groq. Un modèle plus grand
  peut mieux répondre dans les deux cas.
