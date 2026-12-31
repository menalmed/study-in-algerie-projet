"""Étape 5 : l'interface web de l'assistant.

    streamlit run app.py
"""
import os
import re
import sys
from pathlib import Path

import requests
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent / "src"))

import llm  # noqa: E402
from assistant import AVERTISSEMENT, Assistant, methode_disponible  # noqa: E402
from corpus import date_affichee  # noqa: E402

EXEMPLES = [
    "Quels papiers faut-il pour obtenir la carte de séjour ?",
    "Combien de photos d'identité pour s'inscrire à Tizi-Ouzou ?",
    "Quelles sont les dates des inscriptions définitives pour 2026-2027 à Tizi-Ouzou ?",
    "Quelle moyenne au bac faut-il pour entrer en médecine à Constantine ?",
    "Est-ce que je serai admis à l'université ?",
]
NOMS_METHODES = {"bm25": "par mots (BM25)", "sens": "par le sens (E5)", "hybride": "hybride (mots et sens)"}


@st.cache_resource(show_spinner="Préparation des documents...")
def charger():
    """L'assistant est construit une seule fois, puis gardé en mémoire."""
    methode = methode_disponible()
    try:
        return Assistant(methode=methode, rejouer=methode == "bm25"), methode
    except Exception as erreur:  # modèle d'embeddings impossible à télécharger
        print(f"Recherche {methode} indisponible ({erreur}) : recherche par mots.", file=sys.stderr)
        return Assistant(methode="bm25", rejouer=True), "bm25"


def brut(texte):
    """Affiche le texte tel quel : ses symboles ne deviennent pas de la mise en forme."""
    return re.sub(r"([\\`*_{}\[\]()<>#+\-.!|~$:])", r"\\\1", texte).replace("\n", "  \n")


def montrer_source(assistant, passage):
    fiche = assistant.fiches[passage["document"]]
    page = f", page {passage['page']}" if passage["page"] else ""
    annee = fiche["annee_universitaire"]
    st.markdown(f"**{brut(fiche['titre'])}**{page}  \n{brut(fiche['organisme'])}  \n"
                f"Date : **{brut(date_affichee(fiche))}**"
                + (f", année universitaire {brut(annee)}" if annee else "")
                + f"  \n[Ouvrir le document officiel]({fiche['url']})")


def montrer_desaccord(desaccord):
    st.warning(f"**Sources en désaccord : {brut(desaccord['sujet'])}**")
    st.dataframe(
        [{"Valeur": v["valeur"], "Établissement": v["etablissement"], "Date": v["date_affichee"],
          "Source": v["url"]} for v in desaccord["versions"]],
        hide_index=True, column_config={"Source": st.column_config.LinkColumn(display_text="Ouvrir")})
    p = desaccord["priorite"]
    if p:
        st.markdown(f"À suivre en priorité : **{brut(p['valeur'])}** ({brut(p['etablissement'])}, "
                    f"{brut(p['date_affichee'])}), la source datée la plus récente de l'établissement concerné.")
    else:
        st.markdown("Suivez la valeur de l'établissement où vous vous inscrivez : nommez-le dans la question.")


def montrer_reponse(assistant, resultat):
    if resultat["mode"] == "refus":
        st.error(brut(resultat["courte"]))
    else:
        st.subheader("(a) Réponse courte")
        st.success(brut(resultat["courte"]))

        st.subheader("(b) Explication")
        for desaccord in resultat["desaccords"]:
            montrer_desaccord(desaccord)
        if resultat["mode"] == "extrait":
            for p in resultat["cites"]:
                with st.container(border=True):
                    st.caption(f"Extrait {p['id']}")
                    st.markdown(brut(p["texte"]))
        else:
            st.markdown(brut(resultat["explication"]))

        st.subheader("(c) Documents cités")
        deja = set()
        for p in resultat["cites"]:
            if (p["document"], p["page"]) not in deja:
                deja.add((p["document"], p["page"]))
                montrer_source(assistant, p)

        st.subheader("(d) Confiance et limites")
        st.markdown(f"Confiance : **{resultat['confiance']}**")
        for limite in resultat["limites"]:
            st.markdown(f"- {brut(limite)}")
    if resultat["passages"]:
        with st.expander(f"Les {len(resultat['passages'])} passages retrouvés, dans l'ordre"):
            for rang, p in enumerate(resultat["passages"], 1):
                st.markdown(f"**{rang}. {p['id']}** : {brut(assistant.titres[p['document']])}")
                st.markdown(brut(p["texte"]))
                st.divider()


st.set_page_config(page_title="Étudier en Algérie", page_icon="🎓")
st.title("Étudier en Algérie")
st.markdown("Assistant pour les étudiants mauritaniens : il répond avec les documents officiels et leur date, "
            "ou dit qu'il ne trouve pas.")
st.info(AVERTISSEMENT)

assistant, methode = charger()

with st.sidebar:
    st.header("Fonctionnement")
    st.markdown(f"Recherche : {NOMS_METHODES[methode]}")
    st.markdown(f"Rédaction : {llm.MODELE}" if os.environ.get("GROQ_API_KEY") or llm.SUR_LA_MACHINE
                else f"Rédaction : réponses déjà calculées avec {llm.MODELE} pour les questions de l'évaluation. "
                     "Pour une autre question, les extraits officiels sont affichés.")
    st.header(f"Documents ({len({p['document'] for p in assistant.passages})})")
    for identifiant in sorted({p["document"] for p in assistant.passages}):
        fiche = assistant.fiches[identifiant]
        st.markdown(f"[{brut(fiche['titre'])}]({fiche['url']})  \n{brut(date_affichee(fiche))}")

st.markdown("Exemples :")
for exemple in EXEMPLES:
    if st.button(exemple):
        st.session_state["question"] = exemple
        st.session_state["posee"] = exemple

with st.form("formulaire", border=False):
    question = st.text_input("Votre question", key="question", max_chars=300,
                             help="N'écrivez aucune donnée personnelle (nom, numéro de passeport).")
    if st.form_submit_button("Demander", type="primary"):
        st.session_state["posee"] = question.strip()

posee = st.session_state.get("posee")
if posee:
    try:
        with st.spinner("Recherche dans les documents..."):
            resultat = assistant.repondre(posee)
    except requests.RequestException:
        st.error("Le modèle commun ne répond pas. Réessayez dans quelques secondes.")
    else:
        st.markdown(f"**Question :** {brut(posee)}")
        montrer_reponse(assistant, resultat)
