"""Étape 2 : transformer les documents en passages courts.

Chaque passage garde son document, sa page, sa date et sa source.

    python src/extraction.py      (écrit corpus/passages.json)
"""
import json
import re

import pdfplumber
from bs4 import BeautifulSoup, Comment

from corpus import CORPUS, charger_fiches, chemin_original, date_affichee

MOTS_MAX = 130  # taille visée d'un passage
MOTS_MIN = 12  # en dessous, un passage est joint au suivant (titre isolé)
PASSAGES = CORPUS / "passages.json"
# Début d'une section : « A - Bourse », « 2) Formalités », « 1. Concernant », une question...
TITRE = re.compile(r"^([A-G] ?- |\d\) |\d\. |Pour une candidature|Période \d).*|.*\?$")
BLOCS = ["p", "div", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6",
         "tr", "td", "th", "table", "section", "article", "summary", "details"]


def nettoyer(texte):
    """Une information par ligne, sans espaces en trop ni lignes vides."""
    texte = re.sub("[\u200b\ufeff]", "", texte)  # caractères invisibles
    lignes = (" ".join(ligne.split()) for ligne in texte.splitlines())
    return "\n".join(ligne for ligne in lignes if ligne)


def texte_html(chemin):
    page = BeautifulSoup(chemin.read_bytes(), "html.parser")
    for balise in page(["script", "style", "nav", "header", "footer"]):
        balise.decompose()
    for commentaire in page.find_all(string=lambda s: isinstance(s, Comment)):
        commentaire.extract()
    # Un retour à la ligne dans le code HTML n'est qu'un espace...
    for morceau in page.find_all(string=True):
        morceau.replace_with(re.sub(r"\s+", " ", morceau))
    # ... les vrais changements de ligne viennent des balises de bloc.
    for balise in page.find_all(BLOCS):
        balise.insert_before("\n")
        balise.insert_after("\n")
    for balise in page.find_all("br"):
        balise.replace_with("\n")
    return nettoyer(page.get_text())


def garder_partie_utile(texte, fiche):
    """Coupe le texte entre les repères « debut » et « fin » de la fiche."""
    if fiche.get("debut"):
        position = texte.find(fiche["debut"])
        if position < 0:
            raise ValueError(f"{fiche['id']} : repère « debut » introuvable, la page a changé")
        texte = texte[position:]
    if fiche.get("fin"):
        position = texte.find(fiche["fin"])
        if position < 0:
            raise ValueError(f"{fiche['id']} : repère « fin » introuvable, la page a changé")
        texte = texte[:position]
    return texte


def pages_pdf(chemin, colonnes):
    """Texte de chaque page ; un dépliant est lu colonne par colonne."""
    with pdfplumber.open(chemin) as pdf:
        for numero, page in enumerate(pdf.pages, start=1):
            page = page.dedupe_chars()  # les titres ombrés sont écrits deux fois
            gauche, haut, _, bas = page.bbox  # l'origine n'est pas toujours (0, 0)
            largeur = page.width / colonnes
            textes = []
            for c in range(colonnes):
                zone = page.crop((gauche + c * largeur, haut, gauche + (c + 1) * largeur, bas), strict=False)
                textes.append(zone.extract_text() or "")
            yield numero, nettoyer("\n".join(textes))


def pages_document(fiche):
    """Liste de (numéro de page, texte). Une page web n'a pas de numéro : None."""
    if fiche.get("transcription"):
        texte = (CORPUS / "transcriptions" / fiche["transcription"]).read_text(encoding="utf-8")
        return [(1, nettoyer(texte))]
    chemin = chemin_original(fiche)
    if chemin.suffix == ".pdf":
        return list(pages_pdf(chemin, fiche.get("colonnes", 1)))
    return [(None, garder_partie_utile(texte_html(chemin), fiche))]


def nombre_mots(lignes):
    return sum(len(ligne.split()) for ligne in lignes)


def decouper(texte, mots_max=MOTS_MAX):
    """Coupe à chaque titre de section, puis dès que mots_max mots sont dépassés.

    Une section trop longue donne plusieurs passages, qui commencent tous par son
    titre : un passage lu seul reste compréhensible.
    """
    passages, courant, titre = [], [], None
    for ligne in texte.splitlines():
        if TITRE.match(ligne):
            if nombre_mots(courant) >= MOTS_MIN:
                passages.append(courant)
                courant = []
            titre = ligne
        elif courant and nombre_mots(courant + [ligne]) > mots_max:
            # Une ligne « ... comme suit : » part avec la liste qu'elle annonce.
            annonce = [courant.pop()] if courant[-1].endswith(":") and len(courant) > 1 else []
            passages.append(courant)
            courant = [titre] if titre else []
            courant += [a for a in annonce if a != titre]
        courant.append(ligne)
    if courant:
        passages.append(courant)
    return ["\n".join(p) for p in passages]


def fiches_publiees():
    return [f for f in charger_fiches() if f["diffusion"] == "depot"]


def construire_passages(fiches=None):
    passages = []
    for fiche in fiches or charger_fiches():
        if not chemin_original(fiche).exists():
            continue  # document « local » non téléchargé
        numero = 0
        for page, texte in pages_document(fiche):
            for morceau in decouper(texte):
                numero += 1
                passages.append({
                    "id": f"{fiche['id']}-{numero:02d}",
                    "document": fiche["id"],
                    "page": page,
                    "date": date_affichee(fiche),
                    "source": fiche["url"],
                    "texte": morceau,
                })
    return passages


if __name__ == "__main__":
    # Seuls les documents publiables sont écrits dans le dépôt.
    resultat = construire_passages(fiches_publiees())
    PASSAGES.write_text(json.dumps(resultat, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(resultat), "passages écrits dans", PASSAGES)
