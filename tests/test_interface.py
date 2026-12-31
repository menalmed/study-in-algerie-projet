"""L'interface web, sans navigateur, sans réseau et sans clé."""
import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

import assistant as module_assistant  # noqa: E402

APP = str(RACINE / "app.py")


@pytest.fixture
def page(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setattr(module_assistant, "methode_disponible", lambda: "bm25")
    page = AppTest.from_file(APP, default_timeout=60).run()
    assert not page.exception
    return page


def demander(page, question):
    page.text_input[0].set_value(question)
    page.button[-1].click().run()
    assert not page.exception
    return page


def test_format_impose_et_passages(page):
    demander(page, "Quels papiers faut-il pour obtenir la carte de séjour ?")
    assert [s.value[:3] for s in page.subheader] == ["(a)", "(b)", "(c)", "(d)"]
    assert "5 passages" in page.expander[0].label
    assert any("Ouvrir le document officiel" in m.value for m in page.markdown)


def test_reponse_enregistree_sans_installation(page):
    demander(page, "Quels papiers faut-il pour obtenir la carte de séjour ?")
    assert "certificat de scolarité" in page.success[0].value


def test_refus_sans_reponse(page):
    demander(page, "Est-ce que je serai admis à l'université ?")
    assert "prédire" in page.error[0].value
    assert not page.subheader


def test_desaccord_affiche_avec_priorite(page):
    demander(page, "Combien de photos d'identité pour s'inscrire à Tizi-Ouzou ?")
    assert {"3", "1", "4"} <= set(page.dataframe[0].value["Valeur"])
    assert any("priorité : **3**" in m.value for m in page.markdown)


def test_bouton_exemple(page):
    page.button[0].click().run()
    assert not page.exception
    assert page.subheader


def test_question_vide(page):
    demander(page, "   ")
    assert not page.subheader and not page.error
