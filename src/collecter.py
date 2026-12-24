"""Archive les documents de corpus/fiches.json et complète leurs fiches.

    python src/collecter.py            télécharge les documents manquants
    python src/collecter.py --etat     affiche seulement l'état du corpus

Un fichier déposé à la main dans corpus/originaux/ (sous le nom indiqué dans la
fiche) est pris en compte de la même façon. La date du document n'est JAMAIS
devinée : elle se remplit à la main, après lecture. Sinon : « date inconnue ».
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import requests

RACINE = Path(__file__).resolve().parent.parent
FICHES = RACINE / "corpus" / "fiches.json"
ORIGINAUX = RACINE / "corpus" / "originaux"
MINIMUM_OFFICIELS = 8


def telecharger(fiche, chemin):
    """Enregistre le document original. Refuse une réponse qui n'a pas le bon format."""
    session = requests.Session()
    if "url_langue" in fiche:   # Study in Algeria : le français se choisit par une page à part
        session.get(fiche["url_langue"], timeout=60)
    reponse = session.get(fiche["url"], timeout=60)
    reponse.raise_for_status()
    est_pdf = reponse.content.startswith(b"%PDF")
    if (chemin.suffix == ".pdf") != est_pdf:
        raise ValueError("le fichier reçu n'a pas le format attendu")
    chemin.write_bytes(reponse.content)


def completer(fiche, chemin):
    """Ajoute l'empreinte ; la date de collecte change seulement si le fichier change."""
    empreinte = hashlib.sha256(chemin.read_bytes()).hexdigest()
    if fiche["sha256"] != empreinte:
        fiche["sha256"] = empreinte
        fiche["date_collecte"] = date.today().isoformat()


def main():
    fiches = json.loads(FICHES.read_text(encoding="utf-8"))
    for fiche in fiches:
        chemin = ORIGINAUX / fiche["fichier"]
        if not chemin.exists() and "--etat" not in sys.argv:
            try:
                telecharger(fiche, chemin)
            except (requests.RequestException, ValueError) as erreur:
                print(f"  échec {fiche['id']} : {erreur}")
        if chemin.exists():
            completer(fiche, chemin)
        etat = "archivé " if chemin.exists() else "MANQUANT"
        print(f"{fiche['id']} {etat} {fiche['date_document'] or 'date inconnue'} | {fiche['titre']}")

    if "--etat" not in sys.argv:
        FICHES.write_text(json.dumps(fiches, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    nombre = sum(f["type"] == "officiel" and (ORIGINAUX / f["fichier"]).exists() for f in fiches)
    print(f"\nDocuments officiels archivés : {nombre} (minimum demandé : {MINIMUM_OFFICIELS})")


if __name__ == "__main__":
    main()
