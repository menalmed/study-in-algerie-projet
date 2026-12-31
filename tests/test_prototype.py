"""Tests sans réseau et sans clé : python -m pytest"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import assistant as module_assistant
import llm
from assistant import Assistant, mettre_en_forme
from contradictions import normaliser, relever
from corpus import charger_fiches, chemin_original, date_affichee
from evaluation import charger_questions, contient, rang
from extraction import PASSAGES, construire_passages, decouper, fiches_publiees
from recherche import RechercheBM25, RechercheHybride, RechercheSens, creer_recherche

PUBLIES = [f for f in charger_fiches() if f["diffusion"] == "depot"]


@pytest.fixture(scope="module")
def assistant():
    return Assistant()


@pytest.fixture
def sans_modele(monkeypatch):
    monkeypatch.setattr(module_assistant, "appeler", lambda messages: None)


def faux_modele(monkeypatch, **changements):
    reponse = {"trouve": True, "reponse_courte": "Réponse", "explication": "Explication",
               "passages": [], "contradiction": ""} | changements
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
    "Vais-je obtenir mon visa ?",
    "Quelle est la recette du couscous aux légumes ?",
    "Quelle moyenne au bac faut-il pour entrer en médecine à Constantine ?",
])
def test_refus(assistant, sans_modele, question):
    resultat = assistant.repondre(question)
    assert resultat["mode"] == "refus" and not resultat["cites"]


def test_reponse_du_modele_avec_citation(assistant, monkeypatch):
    question = "Quelles pièces fournir pour la carte de séjour ?"
    premier = assistant.recherche.chercher(question, 5)[0]["id"]
    faux_modele(monkeypatch, passages=[premier])
    resultat = assistant.repondre(question)
    assert resultat["mode"] == "modele" and [p["id"] for p in resultat["cites"]] == [premier]


@pytest.mark.parametrize("passages", [[], ["D99-01"]])
def test_reponse_du_modele_sans_source_valable_refusee(assistant, monkeypatch, passages):
    faux_modele(monkeypatch, passages=passages)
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


def test_question_pratique_non_refusee(assistant, sans_modele):
    assert assistant.repondre("Comment vais-je obtenir la carte de séjour ?")["mode"] == "extrait"


def test_format_impose_et_limites(assistant, monkeypatch):
    question = "Quelles pièces fournir pour la carte de séjour ?"
    premier = assistant.recherche.chercher(question, 5)[0]["id"]
    faux_modele(monkeypatch, passages=[premier], reponse_courte="Il faut 777 documents.")
    resultat = assistant.repondre(question)
    texte = mettre_en_forme(assistant, resultat)
    assert all(partie in texte for partie in ("(a)", "(b)", "(c)", "(d)", "à confirmer"))
    assert resultat["confiance"] == "faible" and "777" in resultat["limites"][0]


def test_contradiction_signalee(assistant, monkeypatch):
    question = "Quelles pièces fournir pour la carte de séjour ?"
    premier = assistant.recherche.chercher(question, 5)[0]["id"]
    faux_modele(monkeypatch, passages=[premier], contradiction="deux versions")
    resultat = assistant.repondre(question)
    assert "deux versions" in resultat["limites"][0] and resultat["confiance"] != "élevée"


def test_12_questions_annotees():
    questions = charger_questions()
    types = [q["type"] for q in questions]
    assert len(questions) == 12
    assert types.count("hors périmètre") == 2 and types.count("datée") == 1
    passages = construire_passages(PUBLIES)
    for q in questions:
        assert q["reponse_attendue"]
        for possibles in q["references"]:
            for reference in possibles:
                assert any(contient(p, reference) for p in passages), (q["id"], reference)


def test_passages_json_a_jour():
    assert json.loads(PASSAGES.read_text(encoding="utf-8")) == construire_passages(PUBLIES)


def test_rang_question_combinee():
    resultats = [{"document": "A", "texte": "un"}, {"document": "B", "texte": "deux"}]
    assert rang(resultats, [[["A", "un"]], [["B", "deux"]]]) == 2
    assert rang(resultats, [[["A", "un"]], [["C", "trois"]]]) is None


class FauxEncodeur:
    """Vecteurs choisis à la main : « logement » et « hébergement » sont proches."""
    appels = 0

    def encode(self, textes, normalize_embeddings):
        self.appels += len(textes)
        return np.array([[1.0, 0.0] if "logement" in t or "hébergement" in t else [0.0, 1.0] for t in textes])


def test_recherche_par_le_sens_et_hybride(tmp_path):
    titres = {"X": "Titre"}
    passages = [{"id": "X-1", "document": "X", "texte": "dossier hébergement"},
                {"id": "X-2", "document": "X", "texte": "bourse mensuelle"},
                {"id": "X-3", "document": "X", "texte": "visa"}]
    encodeur, fichier = FauxEncodeur(), tmp_path / "v.npz"
    sens = RechercheSens(passages, titres, encodeur, fichier)
    assert sens.chercher("un logement", 1)[0]["id"] == "X-1"
    avant = encodeur.appels
    # Un deuxième lancement relit les vecteurs du disque.
    sens = RechercheSens(passages, titres, encodeur, fichier)
    assert sens.chercher("un logement", 1)[0]["id"] == "X-1" and encodeur.appels == avant
    hybride = RechercheHybride(RechercheBM25(passages, titres), sens)
    assert hybride.chercher("un logement", 1)[0]["id"] == "X-1"


def test_date_non_precisee_affichee(assistant):
    sans_date = [f for f in PUBLIES if not f["date_document"]]
    assert sans_date and all(date_affichee(f) == "date non précisée" for f in sans_date)
    fiches = (PASSAGES.parent / "FICHES.md").read_text(encoding="utf-8")
    assert "date non précisée" in fiches and "date inconnue" not in fiches


@pytest.fixture(scope="module")
def assistant_publie():
    """Même corpus pour tous, avec ou sans les documents locaux."""
    return Assistant(passages=construire_passages(PUBLIES))


def test_contradiction_photos_priorite_a_l_etablissement(assistant_publie, sans_modele):
    resultat = assistant_publie.repondre("Combien de photos d'identité pour s'inscrire à Tizi-Ouzou ?")
    desaccord = resultat["desaccords"][0]
    assert {v["valeur"] for v in desaccord["versions"]} == {"1", "3", "4"}
    assert (desaccord["priorite"]["document"], desaccord["priorite"]["valeur"]) == ("D04", "3")
    texte = mettre_en_forme(assistant_publie, resultat)
    for attendu in ("2026-06-24", "2022-03-02", "date non précisée", "Priorité : 3"):
        assert attendu in texte


def test_contradiction_sans_etablissement_ne_choisit_pas(assistant_publie, sans_modele):
    resultat = assistant_publie.repondre("Combien de photos d'identité faut-il pour l'inscription ?")
    assert resultat["desaccords"][0]["priorite"] is None
    assert "nommez-le" in mettre_en_forme(assistant_publie, resultat)


def test_contradiction_duree_visa(assistant_publie, sans_modele):
    resultat = assistant_publie.repondre("Combien de jours puis-je rester avec un visa ?")
    assert resultat["desaccords"][0]["priorite"]["document"] == "D09"


def test_photos_d_une_autre_demarche_pas_melangees(assistant_publie, sans_modele):
    assert assistant_publie.repondre("Combien de photos pour la carte de séjour ?")["desaccords"] == []


def test_contradiction_transmise_au_modele(assistant_publie, monkeypatch):
    recus = []
    monkeypatch.setattr(module_assistant, "appeler", lambda messages: recus.append(messages))
    assistant_publie.repondre("Combien de photos d'identité pour s'inscrire à Tizi-Ouzou ?")
    assert "SOURCES EN DÉSACCORD" in recus[0][1]["content"]


def test_nouveau_document_compare_automatiquement(assistant_publie):
    sujet = json.loads((PASSAGES.parent / "sujets_compares.json").read_text(encoding="utf-8"))[0]
    fiches = {"N1": dict(PUBLIES[0], date_document="2027-01-01")}
    passages = [{"id": "N1-01", "document": "N1", "texte": "Dossier d'inscription\n- cinq (05) photos d'identité"}]
    assert relever(sujet, passages, fiches)[0]["valeur"] == "5"


def test_valeurs_equivalentes():
    assert normaliser("03") == normaliser("trois") == "3"
    assert normaliser("90 jours cumulés sur une période de six (06) mois").endswith("six mois")


def test_lexique_trouve_la_page_des_equivalences():
    passages, titres = construire_passages(fiches_publiees()), {f["id"]: f["titre"] for f in charger_fiches()}
    question = "Comment obtenir l'équivalence du baccalauréat ?"
    sans, avec = (creer_recherche("bm25", passages, titres, reformulation=r).chercher(question) for r in (False, True))
    assert "D07" not in [p["document"] for p in sans]
    assert avec[0]["document"] == "D07"


def test_doute_signale(assistant, sans_modele, monkeypatch):
    monkeypatch.setattr(module_assistant, "pertinence", lambda *a: 0.45)
    assert "pas sûr" in assistant.repondre("Quelles pièces pour la carte de séjour ?")["courte"]


def test_reponses_enregistrees_sans_embeddings_ni_cle(monkeypatch):
    """Les 10 questions avec réponse donnent la réponse déjà rédigée, sans rien installer de plus."""
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setattr(llm, "SUR_LA_MACHINE", False)
    monkeypatch.setattr(llm, "MODELE", "gpt-oss:20b")
    assistant = Assistant(construire_passages(fiches_publiees()), rejouer=True)
    questions = [q["question"] for q in charger_questions() if q["references"]]
    assert len(questions) == 10
    assert {assistant.repondre(q)["mode"] for q in questions} == {"modele"}


def test_autre_question_va_a_la_recherche_de_secours(assistant):
    question = "Peut-on envoyer le dossier de visa par la poste ?"
    rejeu = Assistant(assistant.passages, rejouer=True)
    assert rejeu.recherche.chercher(question) == assistant.recherche.chercher(question)
