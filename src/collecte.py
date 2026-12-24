"""Étape 1 : archiver les documents officiels et compléter leur fiche.

Un document déjà archivé n'est jamais retéléchargé : l'archive garde ainsi
l'état de la page le jour de la collecte.

    python src/collecte.py
"""
import hashlib
import json
import time
from datetime import date

import requests

from corpus import CORPUS, FICHES, charger_fiches, chemin_original, date_affichee


def telecharger(session, fiche):
    # Study in Algeria choisit la langue d'après la session, pas d'après l'adresse.
    if "studyinalgeria.dz/pages/" in fiche["url"]:
        session.get("https://studyinalgeria.dz/change-language/fr", timeout=60)
    reponse = session.get(fiche["url"], timeout=60)
    reponse.raise_for_status()
    contenu = reponse.content
    if fiche["fichier"].endswith(".pdf") and not contenu.startswith(b"%PDF"):
        raise ValueError("le fichier reçu n'est pas un PDF")
    return contenu


def ecrire_tableau(fiches):
    """Produit corpus/FICHES.md, la version lisible des fiches."""
    lignes = [
        "# Fiches du corpus",
        "",
        "Fichier produit par `python src/collecte.py` à partir de `fiches.json` : ne pas le modifier à la main.",
        "",
    ]
    for f in fiches:
        publie = "oui" if f["diffusion"] == "depot" else "non, à télécharger avec `src/collecte.py`"
        lignes += [
            f"## {f['id']} : {f['titre']}",
            "",
            f"- **Organisme** : {f['organisme']}",
            f"- **Adresse** : <{f['url']}>",
            f"- **Date du document** : {date_affichee(f)} ({f['indice_date']})",
            f"- **Date de collecte** : {f.get('date_collecte', 'non collecté')}",
            f"- **Année universitaire** : {f['annee_universitaire'] or 'non précisée'}",
            f"- **Fichier d'origine** : `{f['fichier']}` (dans le dépôt : {publie})",
            f"- **Empreinte SHA-256** : `{f.get('sha256', '')}`",
        ]
        if f.get("remarque"):
            lignes.append(f"- **Remarque** : {f['remarque']}")
        lignes.append("")
    (CORPUS / "FICHES.md").write_text("\n".join(lignes), encoding="utf-8")


def main():
    fiches = charger_fiches()
    session = requests.Session()
    session.headers["User-Agent"] = "Mozilla/5.0 (projet universitaire, collecte ponctuelle)"
    for fiche in fiches:
        chemin = chemin_original(fiche)
        if chemin.exists():
            empreinte = hashlib.sha256(chemin.read_bytes()).hexdigest()
            etat = "déjà archivé" if empreinte == fiche.get("sha256") else "ATTENTION : fichier modifié"
            print(fiche["id"], etat)
            continue
        try:
            contenu = telecharger(session, fiche)
        except (requests.RequestException, ValueError) as erreur:
            print(fiche["id"], "ÉCHEC :", erreur)
            continue
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_bytes(contenu)
        fiche["sha256"] = hashlib.sha256(contenu).hexdigest()
        fiche["date_collecte"] = date.today().isoformat()
        print(fiche["id"], "archivé,", len(contenu), "octets")
        time.sleep(1)  # on ne surcharge pas les sites
    FICHES.write_text(json.dumps(fiches, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ecrire_tableau(fiches)


if __name__ == "__main__":
    main()
