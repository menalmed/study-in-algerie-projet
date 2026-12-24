"""Tests sans réseau et sans clé : python -m pytest"""
import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import assistant as module_assistant
import llm
from assistant import Assistant
from corpus import charger_fiches, chemin_original
from extraction import construire_passages, decouper

PUBLIES = [f for f in charger_fiches() if f["diffusion"] == "depot"]


@pytest.fixture(scope="module")
def assistant():
    return Assistant()


@pytest.fixture
def sans_modele(monkeypatch):
    monkeypatch.setattr(module_assistant, "appeler", lambda messages: None)


def faux_modele(monkeypatch, **reponse):
    monkeypatch.setattr(module_assistant, "appeler", lambda messages: json.dumps(reponse))


def test_au_moins_8_documents_avec_fiche_complete():
    assert len(PUBLIES) >= 8
    for fiche in PUBLIES:
        for champ in ("titre", "organisme", "url", "indice_date", "date_collecte"):
            assert fiche[champ], (fiche["id"], champ)
        assert "date_document" in fiche and "annee_universitaire" in fiche


def test_archives_intactes():
    for fiche in PUBLIES:
        contenu = chemin_original(fiche).read_bytes()
        assert hashlib.sha256(contenu).hexdigest() == fiche["sha256"], fiche["id"]


def test_deux_annees_differentes():
    assert len({f["date_document"][:4] for f in PUBLIES if f["date_document"]}) >= 2


def test_chaque_document_donne_des_passages_courts():
    passages = construire_passages(PUBLIES)
    assert {p["document"] for p in passages} == {f["id"] for f in PUBLIES}
    assert len({p["id"] for p in passages}) == len(passages)
    assert max(len(p["texte"].split()) for p in passages) <= 200


def test_decoupage_ne_perd_aucune_ligne():
    texte = "1) Titre\n" + "\n".join(f"ligne {i} avec quelques mots" for i in range(100))
    assert set(texte.splitlines()) == {l for p in decouper(texte) for l in p.splitlines()}


@pytest.mark.parametrize("question, document", [
    ("Quelles pièces fournir pour la carte de séjour ?", "D03"),
    ("Quel est le calendrier des inscriptions 2026-2027 ?", "D05"),
    ("Comment demander l'équivalence d'un diplôme étranger ?", "D07"),
    ("Quelle est la durée de séjour autorisée avec un visa ?", "D09"),
])
def test_bon_document_dans_les_5_premiers(assistant, question, document):
    assert document in [p["document"] for p in assistant.recherche.chercher(question, 5)]


def test_reponse_sans_modele_cite_sa_source(assistant, sans_modele):
    resultat = assistant.repondre("Quelles pièces fournir pour la carte de séjour ?")
    assert resultat["mode"] == "extrait" and resultat["cites"]
    assert "https://www.ummto.dz" in assistant.source(resultat["cites"][0])


@pytest.mark.parametrize("question", [
    "Serai-je acceptée en master dans cette université ?",
    "Quelle est la recette du couscous aux légumes ?",
])
def test_refus(assistant, sans_modele, question):
    resultat = assistant.repondre(question)
    assert resultat["mode"] == "refus" and not resultat["cites"]


def test_reponse_du_modele_avec_citation(assistant, monkeypatch):
    question = "Quelles pièces fournir pour la carte de séjour ?"
    premier = assistant.recherche.chercher(question, 5)[0]["id"]
    faux_modele(monkeypatch, trouve=True, reponse="Réponse", passages=[premier])
    resultat = assistant.repondre(question)
    assert resultat["mode"] == "modele" and [p["id"] for p in resultat["cites"]] == [premier]


@pytest.mark.parametrize("passages", [[], ["D99-01"]])
def test_reponse_du_modele_sans_source_valable_refusee(assistant, monkeypatch, passages):
    faux_modele(monkeypatch, trouve=True, reponse="Invention", passages=passages)
    assert assistant.repondre("Quelles pièces fournir pour la carte de séjour ?")["mode"] == "refus"


def test_cache_et_attente_apres_429(monkeypatch, tmp_path):
    class Reponse:
        def __init__(self, code):
            self.status_code, self.headers = code, {"retry-after": "0"}

        def raise_for_status(self):
            assert self.status_code == 200

        def json(self):
            return {"choices": [{"message": {"content": "{}"}}]}

    codes = [429, 200]
    monkeypatch.setenv("GROQ_API_KEY", "cle-de-test")
    monkeypatch.setattr(llm.requests, "post", lambda *a, **k: Reponse(codes.pop(0)))
    cache = tmp_path / "cache.json"
    messages = [{"role": "user", "content": "test"}]
    assert llm.appeler(messages, cache) == "{}" and codes == []
    monkeypatch.delenv("GROQ_API_KEY")
    assert llm.appeler(messages, cache) == "{}"  # rejoué sans clé ni réseau
    assert "cle-de-test" not in cache.read_text()
