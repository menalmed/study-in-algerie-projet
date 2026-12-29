"""Étape 5 : mesurer la recherche et rejouer les 12 questions.

    python src/evaluation.py                  mots, sens et hybride
    python src/evaluation.py --methodes bm25  une seule méthode
    python src/evaluation.py --reponses       ajoute les réponses de l'assistant

Trois jeux de questions : les 12 annotées, 20 qui ont servi au réglage du lexique et du
seuil de refus, et 20 de contrôle, jamais utilisées pour régler.

Seuls les documents du dépôt sont utilisés : le résultat est le même pour tous.
"""
import argparse
import json
import time

import requests

import llm
from assistant import DECISION, PERTINENCE_MIN, PERTINENCE_SURE, Assistant, mettre_en_forme
from corpus import RACINE, charger_fiches
from extraction import construire_passages, fiches_publiees
from recherche import creer_recherche, pertinence

DOSSIER = RACINE / "evaluation"
K = 5
PAUSE = 20  # secondes entre deux appels : limite de 8 000 jetons par minute


def charger_questions(fichier="questions.json"):
    return json.loads((DOSSIER / fichier).read_text(encoding="utf-8"))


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

    Chaque méthode est mesurée sans, puis avec le lexique. Renvoie {méthode: {question: rang ou None}} et {méthode: {question: identifiants}}.
    """
    rangs, trouves = {}, {}
    for nom, methode, lexique in [(m + s, m, bool(s)) for s in ("", " + lexique") for m in methodes]:
        recherche = creer_recherche(methode, passages, titres, reformulation=lexique)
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


def resume(resultats, titre):
    """Une ligne par méthode : bon passage en premier, dans les 3 et dans les 5 premiers."""
    lignes = [f"## {titre}", "", "| Méthode | 1er | 3 premiers | 5 premiers |", "|---|---|---|---|"]
    for nom, rangs in resultats.items():
        bons = [f"{sum(1 for r in rangs.values() if r and r <= s)}/{len(rangs)}" for s in (1, 3, K)]
        lignes.append(f"| {nom} | " + " | ".join(bons) + " |")
    return "\n".join(lignes)


def zone(note):
    return "refus" if note < PERTINENCE_MIN else "doute" if note < PERTINENCE_SURE else "extraits"


def tableau_refus(jeux, recherche, passages, titres):
    """Ce que fait l'assistant sans modèle, pour les questions avec et sans réponse."""
    bilan = ["| Jeu | Questions | Refus | Doute signalé | Extraits |", "|---|---|---|---|---|"]
    detail = ["| Question | Réponse dans le corpus | Note | Décision |", "|---|---|---|---|"]
    for nom, questions in jeux.items():
        for avec in (True, False):
            zones = []
            for q in questions:
                if bool(q["references"]) != avec or DECISION.search(q["question"]):
                    continue  # une prédiction de décision est refusée avant la recherche
                trouves = recherche.chercher(q["question"], K)
                note = pertinence(q["question"], trouves, passages, titres)
                zones.append(zone(note))
                detail.append(f"| {q['id']} : {q['question']} | {'oui' if avec else 'non'} | {note:.2f} | {zones[-1]} |")
            bilan.append(f"| {nom} | {len(zones)} {'avec' if avec else 'sans'} réponse | "
                         + " | ".join(str(zones.count(z)) for z in ("refus", "doute", "extraits")) + " |")
    return "\n".join(bilan) + "\n\n## Détail\n\n" + "\n".join(detail)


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
    jeux = {"12 annotées": questions, "réglage": charger_questions("questions_reglage.json"),
            "contrôle": charger_questions("questions_controle.json")}
    for nom in ("réglage", "contrôle"):
        rangs_jeu, _ = mesurer(choix.methodes, passages, titres, jeux[nom])
        texte += "\n\n" + resume(rangs_jeu, f"Jeu de {nom} (10 questions avec réponse)")
    print(texte)
    refus = tableau_refus(jeux, creer_recherche(choix.methodes[-1], passages, titres), passages, titres)
    print("\n" + refus)
    (DOSSIER / "resultats_refus.md").write_text(
        f"# Refus sans modèle\n\nRecherche : {choix.methodes[-1]} + lexique. Refus sous {PERTINENCE_MIN}, "
        f"doute signalé sous {PERTINENCE_SURE}.\n\n{refus}\n", encoding="utf-8")
    entete = (f"# Résultats de la recherche\n\n{len(passages)} passages, 10 questions avec réponse. "
              "Chaque case donne le rang auquel l'information complète est trouvée.\n\n")
    (DOSSIER / "resultats_recherche.md").write_text(entete + texte + "\n", encoding="utf-8")

    if choix.reponses:
        assistant = Assistant(passages=passages, methode=choix.methodes[-1])
        blocs = [f"# Réponses de l'assistant\n\nRecherche : {choix.methodes[-1]} + lexique. Modèle : {llm.MODELE}.\n"]
        for q in questions:
            avant = llm.compteur["appels"]
            try:
                resultat = assistant.repondre(q["question"])
            except requests.RequestException as erreur:
                print(q["id"], "ERREUR du modèle, à relancer :", erreur)
                blocs.append(f"## {q['id']} : erreur du modèle, à relancer\n")
                continue
            if llm.compteur["appels"] > avant and not llm.SUR_LA_MACHINE:
                time.sleep(PAUSE)
            print(q["id"], resultat["mode"], flush=True)
            blocs.append(f"## {q['id']} ({q['type']}) : {q['question']}\n\n"
                         f"**Attendu** : {q['reponse_attendue']}\n\n"
                         f"**Obtenu** (mode {resultat['mode']}) :\n\n```text\n"
                         f"{mettre_en_forme(assistant, resultat)}\n```\n")
        print("Appels envoyés au modèle commun :", llm.compteur["appels"])
        (DOSSIER / "reponses.md").write_text("\n".join(blocs), encoding="utf-8")


if __name__ == "__main__":
    main()
