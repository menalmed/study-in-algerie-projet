"""Lecture des fiches du corpus et chemins des fichiers du projet."""
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CORPUS = RACINE / "corpus"
FICHES = CORPUS / "fiches.json"


def charger_fiches():
    return json.loads(FICHES.read_text(encoding="utf-8"))


def chemin_original(fiche):
    """Un document « depot » est publié dans Git, un document « local » ne l'est pas."""
    dossier = "originaux" if fiche["diffusion"] == "depot" else "originaux_locaux"
    return CORPUS / dossier / fiche["fichier"]


def date_affichee(fiche):
    return fiche["date_document"] or "date non précisée"
