"""Repérer les sources qui donnent des valeurs différentes pour la même information.

Les sujets surveillés sont décrits dans corpus/sujets_compares.json :
- question : mots qui montrent que la question porte sur ce sujet ;
- contexte / sauf : mots cherchés dans les deux premières lignes du passage, pour
  ne pas mélanger, par exemple, les photos de l'inscription et celles de la bourse ;
- valeur : la forme de l'information à relever.

Les valeurs sont lues dans les passages à chaque lancement : un document ajouté au
corpus est donc comparé lui aussi.
"""
import json
import re

from corpus import CORPUS, date_affichee

SUJETS = CORPUS / "sujets_compares.json"
EN_CHIFFRES = {"un": "1", "une": "1", "deux": "2", "trois": "3", "quatre": "4", "cinq": "5", "six": "6"}


def normaliser(valeur):
    """« 03 », « trois » et « 3 » désignent la même valeur."""
    valeur = EN_CHIFFRES.get(valeur.lower(), valeur)
    if valeur.isdigit():
        return valeur.lstrip("0")
    return re.sub(r" \(\d+\)", "", valeur).replace("(", "").replace(")", "")  # « six (06) mois »


def relever(sujet, passages, fiches):
    """Une version par document : valeur, date, établissement et passage."""
    versions = {}
    for p in passages:
        debut = " ".join(p["texte"].splitlines()[:2])
        if not re.search(sujet["contexte"], debut, re.IGNORECASE):
            continue
        if sujet["sauf"] and re.search(sujet["sauf"], debut, re.IGNORECASE):
            continue
        trouve = re.search(sujet["valeur"], " ".join(p["texte"].split()), re.IGNORECASE)
        if trouve and p["document"] not in versions:
            fiche = fiches[p["document"]]
            valeur = trouve.group(1) if trouve.groups() else trouve.group()
            versions[p["document"]] = {
                "valeur": normaliser(valeur),
                "document": p["document"],
                "passage": p["id"],
                "etablissement": fiche["etablissement"],
                "date": fiche["date_document"],
                "date_affichee": date_affichee(fiche),
                "url": fiche["url"],
            }
    # La plus récente d'abord ; un document sans date passe en dernier.
    return sorted(versions.values(), key=lambda v: v["date"] or "", reverse=True)


def etablissement_concerne(question, versions, fiches):
    """L'établissement nommé dans la question, ou le seul qui parle du sujet."""
    noms = {f["etablissement"]: f["noms"] for f in fiches.values()}
    presents = {v["etablissement"] for v in versions}
    for etablissement in sorted(presents):
        if re.search(noms[etablissement], question, re.IGNORECASE):
            return etablissement
    return presents.pop() if len(presents) == 1 else None


def comparer(question, cites, passages, fiches):
    """Désaccords utiles pour cette question.

    Un désaccord est utile si la question porte sur le sujet, ou si un passage cité
    contient l'une des valeurs en désaccord.
    """
    ids_cites = {p["id"] for p in cites}
    desaccords = []
    for sujet in json.loads(SUJETS.read_text(encoding="utf-8")):
        versions = relever(sujet, passages, fiches)
        if len({v["valeur"] for v in versions}) < 2:
            continue
        demande = bool(re.search(sujet["question"], question, re.IGNORECASE))
        if not demande and not ids_cites & {v["passage"] for v in versions}:
            continue
        concerne = etablissement_concerne(question, versions, fiches)
        # La liste est triée par date : la première version datée est la plus récente.
        priorite = next((v for v in versions if v["etablissement"] == concerne and v["date"]), None)
        desaccords.append({"sujet": sujet["sujet"], "demande": demande,
                           "versions": versions, "priorite": priorite})
    return desaccords


def decrire(desaccord):
    """Texte montré à l'utilisateur, et donné au modèle commun."""
    lignes = [f"SOURCES EN DÉSACCORD : {desaccord['sujet']}"]
    for v in desaccord["versions"]:
        lignes.append(f"- {v['valeur']} : {v['etablissement']}, {v['date_affichee']} [{v['passage']}] {v['url']}")
    p = desaccord["priorite"]
    if p:
        lignes.append(f"Priorité : {p['valeur']}, source datée la plus récente de l'établissement concerné "
                      f"({p['etablissement']}, {p['date_affichee']}).")
    else:
        lignes.append("Priorité : suivez la valeur de l'établissement où vous vous inscrivez "
                      "(nommez-le dans la question).")
    return "\n".join(lignes)
