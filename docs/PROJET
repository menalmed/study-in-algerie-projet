# Compte rendu 1 (brouillon à relire et à compléter)

Les passages entre crochets sont à compléter par l'étudiante ou l'étudiant.

## Ce qui a été réalisé

- **Corpus** : 13 documents officiels collectés le 24/12/2026, dont 10 archivés dans le dépôt. Chaque
  document a sa fiche (titre, organisme, adresse, date, date de collecte, année universitaire).
  Les documents datés vont de 2023 à 2026. Les documents sans date sont signalés « date inconnue ».
- **Prototype de bout en bout** : extraction du texte, découpage en 91 passages (76 sans les
  3 documents locaux), recherche BM25, réponse avec le document cité, sa date et son adresse.
- **Refus** : l'assistant refuse de prédire une décision et refuse quand moins de la moitié des mots
  de la question se trouvent dans les passages.
- **Tests** : 16 tests automatiques, sans réseau ni clé.

## Preuve

- Dépôt : <https://github.com/menalmed/study-in-algerie-projet>
- Exemple : `python src/assistant.py "Quelles pièces pour la carte de séjour ?"` renvoie en premier la
  section « D - Carte de séjour » du dépliant de l'UMMTO (2023, page 2).

## Difficultés

- **Sources contradictoires** : 1, 3 ou 4 photos d'identité selon le document ; frais intitulés
  2025-2026 dans le PDF et 2026-2027 sur la page du site.
- **Documents sans date** : 6 documents sur 13.
- **Droits** : studyinalgeria.dz interdit la republication, ses 3 documents ne sont pas dans le dépôt.
- **Documents difficiles à lire** : un communiqué scanné (retranscrit) et un dépliant en 3 colonnes.
- **Limite de BM25** : pour « Comment obtenir l'équivalence du baccalauréat ? », la page du ministère
  sur les équivalences (D07) n'est pas dans les 5 premiers résultats, car elle parle de « diplôme
  étranger » et non de « baccalauréat ». La recherche par le sens sera testée à l'étape suivante.
- **Seuil de refus** : il compare seulement des mots. Une question du domaine sans réponse dans le
  corpus peut donc recevoir des extraits peu utiles.
- [Vos propres difficultés]

## Modèle de langage

Le code d'appel à `openai/gpt-oss-120b` est écrit et testé avec un faux modèle.
[À faire : essayer avec votre clé Groq et noter le nombre d'appels.]

## Usage de l'IA

Claude Code a été utilisé pour repérer et télécharger les documents, écrire le code, les tests et ce
brouillon. [Indiquer ce que vous avez relu, vérifié ou modifié vous-même.]

## Question à l'enseignant

[Proposition : le site Study in Algeria interdit la republication de ses pages. Faut-il rendre le
dépôt privé et y inclure ces documents, ou garder leur téléchargement par script ?]
