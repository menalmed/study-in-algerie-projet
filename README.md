# Study in Algeria : assistant pour les étudiants mauritaniens

Projet 3 du module RCR (M1 IA, Université Constantine 2). L'assistant répond aux questions
pratiques d'un étudiant mauritanien qui veut étudier en Algérie. Il cite toujours le document
officiel utilisé et sa date, ou dit qu'il ne trouve pas l'information.

> Information indicative, à confirmer auprès de l'établissement ou de l'ambassade.
> Ce n'est pas un service officiel.

## État du projet

| Étape | Contenu | État |
|---|---|---|
| Compte rendu 1 | Documents archivés avec leurs fiches, prototype minimal | fait |
| Compte rendu 2 | 12 questions annotées, comparaison BM25 / embeddings, format imposé de la réponse | à faire |
| Compte rendu 3 | Interface web, comparaison avec une IA seule, rapport, présentation | à faire |

## Installation

Python 3.11 ou plus récent.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

## Utilisation

Télécharger les documents absents du dépôt (facultatif, voir [corpus/README.md](corpus/README.md)) :

```bash
python src/collecte.py
```

Poser une question :

```bash
python src/assistant.py "Quelles pièces fournir pour la carte de séjour ?"
```

- **Sans clé**, l'assistant affiche les trois extraits officiels les plus proches, avec leurs sources.
- **Avec une clé Groq**, le modèle commun `openai/gpt-oss-120b` rédige la réponse à partir des
  passages retrouvés. La clé se met dans la variable d'environnement `GROQ_API_KEY`, jamais dans le code :

```bash
export GROQ_API_KEY="..."      # Windows PowerShell : $env:GROQ_API_KEY="..."
```

Les réponses du modèle sont gardées dans `cache/llm_cache.json` : la même question ne consomme pas
un deuxième appel.

Lancer les tests (sans réseau ni clé) :

```bash
python -m pytest
```

## Fonctionnement

```
question
   |
   |-- demande de prédire une décision ? ----------> refus
   v
BM25 : les 5 passages les plus proches
   |
   |-- moins de la moitié des mots retrouvés ? ----> refus
   v
modèle commun (ou extraits si pas de clé)
   |
   |-- aucune citation d'un passage fourni ? ------> refus
   v
réponse + documents cités avec leur date
```

| Fichier | Rôle |
|---|---|
| `corpus/fiches.json` | La fiche de chaque document |
| `corpus/FICHES.md` | Les mêmes fiches, en version lisible |
| `src/collecte.py` | Télécharge et archive les documents |
| `src/extraction.py` | Transforme PDF et pages web en passages courts |
| `src/recherche.py` | Recherche par mots (BM25) |
| `src/llm.py` | Appel au modèle commun, avec cache |
| `src/assistant.py` | Répond, cite ou refuse |
| `tests/` | Vérifications automatiques |

## Ajouter un document

1. Ajouter sa fiche dans `corpus/fiches.json` (sans `sha256` ni `date_collecte`).
2. Lancer `python src/collecte.py`.

Pour une page web, `debut` et `fin` sont les phrases entre lesquelles se trouve le texte utile.
