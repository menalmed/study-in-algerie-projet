"""Transforme les documents archivés en passages courts qui gardent leur source."""
import json
from pathlib import Path

import pymupdf
from bs4 import BeautifulSoup

RACINE = Path(__file__).resolve().parent.parent
TAILLE = 120         # nombre de mots par passage
CHEVAUCHEMENT = 30   # mots répétés, pour ne pas couper une information en deux


def lire_pages(chemin):
    """Renvoie [(numéro de page, texte)]. Une page web n'a pas de numéro : None."""
    if chemin.suffix == ".pdf":
        with pymupdf.open(chemin) as pdf:
            return [(numero, page.get_text()) for numero, page in enumerate(pdf, start=1)]
    soupe = BeautifulSoup(chemin.read_bytes(), "html.parser")
    for balise in soupe(["script", "style", "nav", "header", "footer"]):
        balise.decompose()
    return [(None, soupe.get_text(" "))]


def decouper(texte):
    """Découpe un texte en fenêtres de TAILLE mots qui se chevauchent."""
    mots = texte.split()
    pas = TAILLE - CHEVAUCHEMENT
    fin = max(len(mots) - CHEVAUCHEMENT, 1)
    return [" ".join(mots[i:i + TAILLE]) for i in range(0, fin, pas)] if mots else []


def charger_passages(corpus=RACINE / "corpus"):
    """Lit les fiches et découpe chaque document présent dans originaux/."""
    passages = []
    for fiche in json.loads((corpus / "fiches.json").read_text(encoding="utf-8")):
        chemin = corpus / "originaux" / fiche["fichier"]
        if not chemin.exists():
            continue
        avant = len(passages)
        for page, texte in lire_pages(chemin):
            for morceau in decouper(texte):
                passages.append({"texte": morceau, "page": page, "fiche": fiche})
        if len(passages) == avant:
            print(f"Attention : aucun texte extrait de {fiche['fichier']} (PDF scanné ?)")
    return passages
