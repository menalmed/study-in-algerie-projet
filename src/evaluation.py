"""Étape 5 : mesurer la recherche et rejouer les 12 questions.

    python src/evaluation.py                  mots, sens et hybride
    python src/evaluation.py --methodes bm25  une seule méthode
    python src/evaluation.py --reponses       ajoute les réponses de l'assistant

Seuls les documents du dépôt sont utilisés : le résultat est le même pour tous.
"""
import argparse
import json
import time

import requests

import llm
from assistant import Assistant, mettre_en_forme
from corpus import RACINE, charger_fiches
from extraction import construire_passages, fiches_publiees
from recherche import creer_recherche

DOSSIER = RACINE / "evaluation"
K = 5
PAUSE = 20  # secondes entre deux appels : limite de 8 000 jetons par minute


def charger_questions():
    return json.loads((DOSSIER / "questions.json").read_text(encoding="utf-8"))


def contient(passage, reference):
    document, citation = reference
    return passage["document"] == document and citation in passage["texte"]


def rang(resultats, references):
    """Rang auquel toutes les informations attendues sont trouvées, sinon None.

    references est une liste d'informations attendues (deux pour une question
    combinée). Pour chacune, plusieurs passages peuvent convenir.
    """
    rangs = []
    for possibles in references:
        trouves = [i for i, p in enumerate(resultats, 1) if any(contient(p, r) for r in possibles)]
        if not trouves:
            return None
        rangs.append(trouves[0])
    return max(rangs)


def mesurer(methodes, passages, titres, questions):
    """Pour les questions qui ont une réponse : le rang obtenu et les passages trouvés.

    Renvoie {méthode: {question: rang ou None}} et {méthode: {question: identifiants}}.
    """
    rangs, trouves = {}, {}
    for nom in methodes:
        recherche = creer_recherche(nom, passages, titres)
        rangs[nom], trouves[nom] = {}, {}
        for q in questions:
            if q["references"]:
                resultats = recherche.chercher(q["question"], K)
                rangs[nom][q["id"]] = rang(resultats, q["references"])
                trouves[nom][q["id"]] = [p["id"] for p in resultats]
    return rangs, trouves


def tableau_passages(trouves):
    noms = list(trouves)
    lignes = ["| Question | " + " | ".join(noms) + " |", "|---" * (len(noms) + 1) + "|"]
    for question in trouves[noms[0]]:
        lignes.append(f"| {question} | " + " | ".join(", ".join(trouves[n][question]) for n in noms) + " |")
    return "\n".join(lignes)


def tableau(resultats, questions):
    noms = list(resultats)
    lignes = ["| Question | Type | " + " | ".join(noms) + " |", "|---" * (len(noms) + 2) + "|"]
    for q in questions:
        if q["references"]:
            rangs = [str(resultats[n][q["id"]] or "absent") for n in noms]
            lignes.append(f"| {q['id']} : {q['question']} | {q['type']} | " + " | ".join(rangs) + " |")
    total = len(resultats[noms[0]])
    for seuil in (1, 3, K):
        bons = [sum(1 for r in resultats[n].values() if r and r <= seuil) for n in noms]
        lignes.append(f"| **Bon passage dans les {seuil} premiers** | | "
                      + " | ".join(f"**{b}/{total}**" for b in bons) + " |")
    return "\n".join(lignes)


def main():
    options = argparse.ArgumentParser()
    options.add_argument("--methodes", nargs="+", default=["bm25", "sens", "hybride"])
    options.add_argument("--reponses", action="store_true")
    choix = options.parse_args()

    questions = charger_questions()
    passages = construire_passages(fiches_publiees())
    titres = {f["id"]: f["titre"] for f in charger_fiches()}
    rangs, trouves = mesurer(choix.methodes, passages, titres, questions)
    texte = (tableau(rangs, questions) + "\n\n## Les 5 passages trouvés, dans l'ordre\n\n"
             + tableau_passages(trouves))
    print(texte)
    entete = (f"# Résultats de la recherche\n\n{len(passages)} passages, 10 questions avec réponse. "
              "Chaque case donne le rang auquel l'information complète est trouvée.\n\n")
    (DOSSIER / "resultats_recherche.md").write_text(entete + texte + "\n", encoding="utf-8")

    if choix.reponses:
        assistant = Assistant(passages=passages, methode=choix.methodes[-1])
        blocs = [f"# Réponses de l'assistant\n\nRecherche : {choix.methodes[-1]}.\n"]
        for q in questions:
            avant = llm.compteur["appels"]
            try:
                resultat = assistant.repondre(q["question"])
            except requests.RequestException as erreur:
                print(q["id"], "ERREUR du modèle, à relancer :", erreur)
                blocs.append(f"## {q['id']} : erreur du modèle, à relancer\n")
                continue
            if llm.compteur["appels"] > avant:
                time.sleep(PAUSE)
            print(q["id"], resultat["mode"])
            blocs.append(f"## {q['id']} ({q['type']}) : {q['question']}\n\n"
                         f"**Attendu** : {q['reponse_attendue']}\n\n"
                         f"**Obtenu** (mode {resultat['mode']}) :\n\n```text\n"
                         f"{mettre_en_forme(assistant, resultat)}\n```\n")
        print("Appels envoyés au modèle commun :", llm.compteur["appels"])
        (DOSSIER / "reponses.md").write_text("\n".join(blocs), encoding="utf-8")


if __name__ == "__main__":
    main()
