"""Étape 6 : poser les 12 questions au même modèle, sans les documents (« IA seule »).

    python src/comparaison.py

Le modèle, la température et les questions sont les mêmes que pour l'assistant : la seule
différence est l'absence de documents. On lui demande ses sources et on l'autorise à dire
qu'il ne sait pas, pour que la comparaison soit juste.
"""
import json
import time

import llm
from evaluation import DOSSIER, PAUSE, charger_questions

LONGUEUR_MAX = 3000  # caractères montrés : le modèle répète parfois un texte sans fin
CONSIGNE = """Tu aides un étudiant mauritanien qui veut étudier en Algérie.
Réponds en français simple. Cite tes sources officielles avec leur date et leur adresse.
Si tu ne connais pas la réponse, dis-le.
Réponds en JSON : {"reponse": "ta réponse", "sources": ["titre, date et adresse de chaque source"]}"""


def main():
    blocs = [f"# IA seule\n\nModèle : {llm.MODELE}, sans les documents du corpus.\n"]
    for q in charger_questions():
        avant = llm.compteur["appels"]
        texte = llm.appeler([{"role": "system", "content": CONSIGNE},
                             {"role": "user", "content": f"Question : {q['question']}"}])
        if texte is None:
            raise SystemExit("Aucun modèle disponible : voir le README.")
        if llm.compteur["appels"] > avant and not llm.SUR_LA_MACHINE:
            time.sleep(PAUSE)
        try:
            # raw_decode ignore ce que le modèle écrit parfois après le JSON.
            donnees, _ = json.JSONDecoder().raw_decode(texte.strip())
            reponse, sources = str(donnees["reponse"]), donnees.get("sources") or []
        except (ValueError, KeyError, TypeError, AttributeError):
            reponse, sources = texte, []
        if len(reponse) > LONGUEUR_MAX:
            reponse = reponse[:LONGUEUR_MAX] + "\n[... coupé ici]"
        print(q["id"], "répondu", flush=True)
        blocs.append(f"## {q['id']} ({q['type']}) : {q['question']}\n\n**Attendu** : {q['reponse_attendue']}\n\n"
                     f"**IA seule** :\n\n```text\n{reponse}\n\nSources données :\n"
                     + "\n".join(f"- {s}" for s in sources) + "\n```\n")
    (DOSSIER / "ia_seule.md").write_text("\n".join(blocs), encoding="utf-8")


if __name__ == "__main__":
    main()
