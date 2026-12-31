# Assistant d'accueil et d'orientation des étudiants mauritaniens en Algérie

**Collecte, structuration et réponses sourcées**

Projet 3 du module RCR, Master 1 Intelligence Artificielle, Université Constantine 2 – Abdelhamid Mehri.

L'assistant répond aux questions
pratiques d'un étudiant mauritanien qui veut étudier en Algérie. Il cite toujours le document
officiel utilisé et sa date, ou dit qu'il ne trouve pas l'information.

> Information indicative, à confirmer auprès de l'établissement ou de l'ambassade.
> Ce n'est pas un service officiel.

## État du projet

| Étape | Contenu | État |
|---|---|---|
| Compte rendu 1 | Documents archivés avec leurs fiches, prototype minimal | fait |
| Compte rendu 2 | 12 questions annotées, comparaison BM25 / embeddings, format imposé de la réponse | fait |
| Compte rendu 3 | Interface web, comparaison avec une IA seule, rapport, présentation | fait : [rapport](docs/rapport_final.pdf), [présentation](docs/presentation.pptx) |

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

Ou ouvrir l'interface web (question, réponse, documents cités, passages retrouvés) :

```bash
streamlit run app.py
```

- **Sans clé**, pour une question qui n'est pas dans le cache, l'assistant affiche les trois extraits officiels les plus proches, avec leurs sources.
- **Avec une clé Groq**, le modèle commun `openai/gpt-oss-120b` rédige la réponse à partir des
  passages retrouvés. La clé se met dans la variable d'environnement `GROQ_API_KEY`, jamais dans le code :

```bash
export GROQ_API_KEY="..."      # Windows PowerShell : $env:GROQ_API_KEY="..."
```

La recherche hybride est utilisée par défaut si `pip install -r requirements-sens.txt` a été fait,
sinon la recherche par mots. Pour choisir : `--methode bm25`, `sens` ou `hybride`.

### Modèle utilisé pour les résultats

Le modèle commun `openai/gpt-oss-120b` n'a pas pu être utilisé : la création de la clé Groq échoue. Avec l'accord
de l'enseignant pour un modèle équivalent, les résultats ont été obtenus avec **`gpt-oss-20b`**, de la même famille,
lancé avec Ollama sur les serveurs de GitHub, sans compte ni clé : onglet **Actions**, **Mesures**,
**Run workflow**, puis cocher la case du modèle.

Sans clé, l'assistant rejoue ces réponses depuis le cache, pour les 12 questions de l'évaluation. Si
`requirements-sens.txt` n'est pas installé, il reprend aussi le classement hybride enregistré
(`cache/classements.json`) : les mêmes réponses s'affichent. Pour un autre service au même format :
`LLM_URL` (adresse) et `LLM_MODELE` (nom du modèle).

Les réponses du modèle sont gardées dans `cache/llm_cache.json` : la même question ne consomme pas
un deuxième appel.

Mesurer la recherche sur les 12 questions :

```bash
python src/evaluation.py --methodes bm25     # sans modèle d'embeddings
python src/evaluation.py --reponses          # bm25, sens, hybride, puis les réponses
```

Sans rien installer : onglet **Actions** du dépôt, **Mesures**, **Run workflow**, ou bien ouvrir
[le notebook dans Google Colab](https://colab.research.google.com/github/menalmed/study-in-algerie-projet/blob/main/notebooks/partie2_colab.ipynb).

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
question reformulée avec le lexique (« chambre » -> « hébergement »)
   v
recherche : les 5 passages les plus proches
   |
   |-- avec clé : le modèle commun rédige
   |      |-- information absente, ou aucune citation d'un passage fourni ? --> refus
   |
   |-- sans clé : extraits
   |      |-- note de pertinence sous 0,35 ? -------------------------------> refus
   |      |-- entre 0,35 et 0,55 ? ----------------> extraits avec un avertissement
   v
(a) réponse courte  (b) explication  (c) documents et dates  (d) confiance et limites
```

| Fichier | Rôle |
|---|---|
| `corpus/fiches.json` | La fiche de chaque document |
| `corpus/FICHES.md` | Les mêmes fiches, en version lisible |
| `src/collecte.py` | Télécharge et archive les documents |
| `src/extraction.py` | Transforme PDF et pages web en passages courts |
| `corpus/passages.json` | Les passages, avec leur source, leur page et leur date |
| `corpus/lexique.json` | Les mots des étudiants et leur équivalent officiel |
| `src/recherche.py` | Recherche par mots (BM25), par le sens (E5) et hybride, note de pertinence |
| `cache/` | Les réponses du modèle et les classements hybrides des questions de l'évaluation |
| `src/llm.py` | Appel au modèle commun, avec cache |
| `src/assistant.py` | Répond, cite ou refuse |
| `src/contradictions.py` | Affiche les valeurs différentes d'une source à l'autre et la priorité |
| `corpus/sujets_compares.json` | Les sujets surveillés pour les contradictions |
| `app.py` | L'interface web |
| `src/evaluation.py` | Mesure la recherche et rejoue les 12 questions |
| `evaluation/questions.json` | Les 12 questions, la réponse attendue et le passage de référence |
| `evaluation/questions_reglage.json` | 20 questions qui ont servi à régler le seuil de refus |
| `evaluation/questions_controle.json` | 20 questions de contrôle, hors réglage |
| `evaluation/resultats_recherche.md` | Le tableau des résultats de recherche |
| `evaluation/resultats_refus.md` | Le tableau des refus |
| `evaluation/comparaison.md` | Notre assistant et une IA seule sur les 12 questions |
| `docs/` | Les comptes rendus, le rapport final et la présentation |
| `src/comparaison.py` | Pose les 12 questions au modèle seul, sans les documents |
| `.github/workflows/mesures.yml` | Lance les tests et les mesures sur GitHub |
| `notebooks/partie2_colab.ipynb` | Lance les mesures dans Google Colab |
| `tests/` | Vérifications automatiques |

## Ajouter un document

1. Ajouter sa fiche dans `corpus/fiches.json` (sans `sha256` ni `date_collecte`).
2. Lancer `python src/collecte.py`, puis `python src/extraction.py`.

Pour une page web, `debut` et `fin` sont les phrases entre lesquelles se trouve le texte utile.
