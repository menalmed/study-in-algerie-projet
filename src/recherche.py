"""Étape 3 : retrouver les passages utiles avec BM25 (recherche par mots)."""
import re
import unicodedata

from rank_bm25 import BM25Okapi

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

    def couverture(self, question, resultats):
        """Part des mots de la question présents dans les passages retrouvés (0 à 1)."""
        demandes = set(mots(question))
        ids = {r["id"] for r in resultats}
        presents = set()
        for passage, liste in zip(self.passages, self.mots_passages):
            if passage["id"] in ids:
                presents.update(liste)
        return len(demandes & presents) / len(demandes) if demandes else 0.0
