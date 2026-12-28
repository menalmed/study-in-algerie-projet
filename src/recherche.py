"""Étape 3 : retrouver les passages utiles à une question.

Trois méthodes, avec la même fonction chercher(question, k) :
- RechercheBM25 : par mots ;
- RechercheSens : par le sens, avec des embeddings multilingues ;
- RechercheHybride : combinaison des deux classements.
"""
import hashlib
import re
import unicodedata

import numpy as np
from rank_bm25 import BM25Okapi

from corpus import RACINE

MODELE_SENS = "intfloat/multilingual-e5-small"
VECTEURS = RACINE / "cache" / "vecteurs.npz"

MOTS_VIDES = set("""
a ai ait alors au aucun aussi autre aux avec avoir c ce ceci cela ces cet cette chaque comment d
dans de des dois doit donc du elle elles en entre es est et etre eu faire fait faut il ils j je l
la le les leur lors lui m ma mais me mes moi mon n ne nos notre nous on ont ou par pas peut peux
plus pour puis qu quand que quel quelle quelles quels qui quoi s sa sans se ses si son sont sous
sur t te toi ton tu un une vers vos votre vous y
""".split())


def mots(texte):
    """Minuscules, sans accents, sans mots vides, pluriel simple retiré."""
    texte = unicodedata.normalize("NFD", texte.lower())
    texte = "".join(c for c in texte if unicodedata.category(c) != "Mn")
    resultat = []
    for mot in re.findall(r"[a-z0-9]+", texte):
        if mot in MOTS_VIDES:
            continue
        if len(mot) > 3 and mot[-1] in "sx":
            mot = mot[:-1]
        resultat.append(mot)
    return resultat


class RechercheBM25:
    def __init__(self, passages, titres):
        """titres : titre de chaque document, ajouté au passage pour donner le contexte."""
        self.passages = passages
        self.mots_passages = [mots(titres[p["document"]] + " " + p["texte"]) for p in passages]
        self.bm25 = BM25Okapi(self.mots_passages)

    def chercher(self, question, k=5):
        scores = self.bm25.get_scores(mots(question))
        ordre = sorted(range(len(scores)), key=lambda i: -scores[i])[:k]
        return [dict(self.passages[i], score=float(scores[i])) for i in ordre if scores[i] > 0]


class RechercheSens:
    """Compare le vecteur de la question à celui de chaque passage.

    Avec moins de 100 passages, un simple produit numpy suffit : pas besoin de FAISS.
    """

    def __init__(self, passages, titres, encodeur=None, fichier=VECTEURS):
        self.passages = passages
        self.encodeur = encodeur  # remplaçable dans les tests
        self.fichier = fichier
        self.memoire = {}
        if fichier.exists():
            with np.load(fichier) as contenu:
                self.memoire = {cle: contenu[cle] for cle in contenu.files}
        # E5 a été entraîné avec les préfixes « query: » et « passage: ».
        textes = ["passage: " + titres[p["document"]] + "\n" + p["texte"] for p in passages]
        self.vecteurs = self._vecteurs(textes)

    def _vecteurs(self, textes):
        """Vecteurs de longueur 1, calculés une seule fois puis gardés sur disque."""
        cles = [hashlib.sha256((MODELE_SENS + texte).encode()).hexdigest() for texte in textes]
        manquants = {c: t for c, t in zip(cles, textes) if c not in self.memoire}
        if manquants:
            if self.encodeur is None:
                from sentence_transformers import SentenceTransformer  # long à charger
                self.encodeur = SentenceTransformer(MODELE_SENS)
            nouveaux = self.encodeur.encode(list(manquants.values()), normalize_embeddings=True)
            self.memoire.update(zip(manquants, np.asarray(nouveaux, dtype="float32")))
            self.fichier.parent.mkdir(exist_ok=True)
            np.savez_compressed(self.fichier, **self.memoire)
        return np.array([self.memoire[c] for c in cles])

    def chercher(self, question, k=5):
        # Vecteurs de longueur 1 : le produit scalaire est le cosinus de l'angle.
        scores = self.vecteurs @ self._vecteurs(["query: " + question])[0]
        ordre = np.argsort(-scores, kind="stable")[:k]
        return [dict(self.passages[i], score=float(scores[i])) for i in ordre]


class RechercheHybride:
    """Fusion des rangs (RRF) : un passage bien classé par les deux méthodes remonte.

    On additionne 1 / (60 + rang), car les scores des deux méthodes ne sont pas
    comparables entre eux. 60 est la valeur habituelle de cette méthode.
    """

    def __init__(self, *methodes):
        self.methodes = methodes

    def chercher(self, question, k=5):
        points, passages = {}, {}
        for methode in self.methodes:
            for rang, p in enumerate(methode.chercher(question, 20), start=1):
                points[p["id"]] = points.get(p["id"], 0) + 1 / (60 + rang)
                passages[p["id"]] = p
        ordre = sorted(points, key=lambda i: -points[i])[:k]
        return [dict(passages[i], score=points[i]) for i in ordre]


def couverture(question, resultats, titres):
    """Part des mots de la question présents dans les passages retrouvés (0 à 1)."""
    demandes = set(mots(question))
    presents = set()
    for p in resultats:
        presents.update(mots(titres[p["document"]] + " " + p["texte"]))
    return len(demandes & presents) / len(demandes) if demandes else 0.0


def creer_recherche(methode, passages, titres):
    if methode == "bm25":
        return RechercheBM25(passages, titres)
    if methode == "sens":
        return RechercheSens(passages, titres)
    if methode == "hybride":
        return RechercheHybride(RechercheBM25(passages, titres), RechercheSens(passages, titres))
    raise ValueError(f"méthode inconnue : {methode}")
