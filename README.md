# Projet 3 : assistant d'accueil des étudiants mauritaniens en Algérie

Projet individuel du module RCR (M1 IA, Université Constantine 2).
L'assistant répond aux questions pratiques
(inscription, équivalence, visa, séjour, hébergement) en citant un document officiel et sa
date, ou dit qu'il ne trouve pas l'information.

**Information indicative, à confirmer auprès de l'établissement ou de l'ambassade.
Ce n'est pas un service officiel.**

## Installation et utilisation

Depuis la racine du dépôt :

```bash
pip install -r requirements.txt
```

```bash
python src/collecter.py
```

```bash
python src/assistant.py "Quelle est la date limite de dépôt des candidatures ?"
```

```bash
python -m pytest
```

Pour une réponse rédigée par `openai/gpt-oss-120b`, définir la variable d'environnement
`GROQ_API_KEY` (jamais dans le code ni dans Git). Sans clé, l'assistant affiche l'extrait le
plus proche et sa source. Les réponses du modèle sont gardées dans `cache_llm/`.

## Fonctionnement

| Fichier | Rôle |
|---|---|
| `corpus/fiches.json` | Une fiche par document : titre, organisme, adresse, dates, année universitaire |
| `src/collecter.py` | Archive les originaux, note la date de collecte et l'empreinte SHA-256 |
| `src/passages.py` | Extrait le texte, découpe en passages de 120 mots (30 en commun) |
| `src/recherche.py` | Classe les passages avec BM25 et calcule leur couverture |
| `src/modele.py` | Appelle le modèle commun, avec cache |
| `src/assistant.py` | Refuse ou répond ; rejette toute réponse sans citation valide |

Le refus se fait à trois endroits : question qui demande de prédire une décision ; aucun
passage ne couvre au moins 50 % de la question ; réponse du modèle sans citation valide.

Ajouter un document : le déposer dans `corpus/originaux/`, ajouter sa fiche dans
`corpus/fiches.json`, puis relancer `python src/collecter.py`.

## Corpus : 11 documents officiels

| Id | Document | Organisme | Date | Original dans Git |
|---|---|---|---|---|
| D01 | Guide « Étudier en Algérie » | MESRS / ambassade à Berne | 2025-04-06 (métadonnées) | oui |
| D02 | Dossier de candidature | Study in Algeria | 2025-03-20 | non |
| D03 | Frais de formation | Study in Algeria | 2025-03-20 | non |
| D04 | Échéancier | Study in Algeria | 2025-03-20, modifié depuis | non |
| D05 | Barème des frais | Study in Algeria | 2026-02-16 (métadonnées) | non |
| D06 | Vie étudiante | Study in Algeria | 2025-03-20 | non |
| D07 | Inscription des étudiants étrangers | UMMTO | 2026-06-22 | oui |
| D08 | Dépliant d'inscription | UMMTO | 2023 | oui |
| D09 | Visa d'entrée | Ambassade à Berne | date inconnue | oui |
| D10 | Communiqué sur la durée de séjour | Ambassade à Berne | 2026-12-15 | oui |
| D11 | Plateforme des équivalences | MESRS | date inconnue | oui |

**Conditions d'utilisation.** Les fichiers `robots.txt` des quatre sites autorisent l'accès aux
pages collectées. studyinalgeria.dz interdit cependant de reproduire son contenu sans accord
écrit. Ce dépôt étant public, ces cinq originaux n'y sont pas : `collecter.py` les télécharge.

**Contradictions repérées**

- D04 donne deux dates limites : 30 juin 2026, puis une prolongation au 15 septembre 2026.
- D03 annonce les frais 2026-2027, mais le barème lié (D05) porte 2025-2026.

## Limites actuelles

- BM25 ne connaît pas les synonymes. Trois questions légitimes sont refusées à tort :
  « Combien coûte une licence en sciences humaines ? », « Comment demander l'équivalence du
  baccalauréat ? », « Quels cycles d'études sont ouverts dans le programme Study in Algeria ? ».
- Le seuil de 50 % est une valeur de départ, à régler avec les 12 questions annotées.
- La rédaction par le modèle est testée avec des réponses simulées, pas encore avec l'API Groq.
- Les pages sur le visa viennent de l'ambassade en Suisse, pas de celle de Nouakchott.
- D10 est un scan : son texte contient des erreurs de reconnaissance.

## Suite

Compte rendu 2 : 12 questions annotées, recherche par embeddings et comparaison avec BM25.
Compte rendu 3 : interface web, comparaison avec l'IA seule, rapport et présentation.
