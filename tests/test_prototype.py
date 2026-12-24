"""Tests du code sur des textes FICTIFS : ils ne font pas partie du corpus."""
import json
import sys
from pathlib import Path

import pymupdf
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from assistant import REFUS, REFUS_PREDICTION, repondre
from passages import charger_passages, decouper
from recherche import Recherche


def fiche(numero, fichier, date):
    return {"id": numero, "titre": f"Document fictif {numero}", "organisme": "Test",
            "url": "https://example.org", "type": "officiel", "fichier": fichier,
            "date_document": date, "annee_universitaire": None}


@pytest.fixture
def recherche(tmp_path):
    originaux = tmp_path / "originaux"
    originaux.mkdir()
    (originaux / "a.html").write_text(
        "<nav>menu</nav><p>Le dossier de bourse fictif contient un formulaire bleu.</p>",
        encoding="utf-8")
    (originaux / "c.html").write_text("<p>La bibliothèque ouvre le matin.</p>", encoding="utf-8")
    pdf = pymupdf.open()
    pdf.new_page()
    pdf.new_page().insert_text((50, 50), "Inscription fictive : deux photos vertes.")
    pdf.save(originaux / "b.pdf")
    fiches = [fiche("A", "a.html", None), fiche("B", "b.pdf", "2025-01-01"),
              fiche("C", "c.html", None), fiche("D", "absent.pdf", None)]
    (tmp_path / "fiches.json").write_text(json.dumps(fiches), encoding="utf-8")
    return Recherche(charger_passages(tmp_path))


def test_decoupage_ne_perd_aucun_mot():
    for taille in (1, 119, 120, 121, 210, 211, 500):
        mots = [str(i) for i in range(taille)]
        assert set(" ".join(decouper(" ".join(mots))).split()) == set(mots)
    assert decouper("") == []


def test_page_du_pdf_conservee(recherche):
    premier = recherche.chercher("photos inscription")[0]
    assert (premier["fiche"]["id"], premier["page"]) == ("B", 2)
    assert all("menu" not in p["texte"] for p in recherche.passages)


def test_extrait_cite_sa_source_et_date_inconnue(recherche):
    r = repondre("Que contient le dossier de bourse ?", recherche, lambda c, m: None)
    assert r["statut"] == "extrait"
    assert "Document fictif A" in r["sources"][0][1] and "date inconnue" in r["sources"][0][1]


def test_refus(recherche):
    jamais = lambda c, m: pytest.fail("le modèle ne doit pas être appelé")
    assert repondre("Serai-je acceptée en master ?", recherche, jamais)["texte"] == REFUS_PREDICTION
    assert repondre("Quelle est la capitale du Japon ?", recherche, jamais)["texte"] == REFUS


@pytest.mark.parametrize("sortie", ["INTROUVABLE", "Un formulaire.", "Un formulaire [9]."])
def test_reponse_sans_citation_valide_refusee(recherche, sortie):
    assert repondre("dossier de bourse", recherche, lambda c, m: sortie)["texte"] == REFUS


def test_reponse_citee_acceptee(recherche):
    r = repondre("dossier de bourse", recherche, lambda c, m: "Un formulaire bleu [1].")
    assert r["statut"] == "reponse" and len(r["sources"]) == 1


def test_mot_absent_du_corpus_fait_baisser_la_couverture(recherche):
    connu = recherche.chercher("dossier bourse")[0]["couverture"]
    inconnu = recherche.chercher("dossier Japon")[0]["couverture"]
    assert connu == 1 and inconnu < 0.5
