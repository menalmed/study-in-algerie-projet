"""Recherche par mots-clés (BM25). La recherche par le sens viendra au compte rendu 2."""
import math
import re
import unicodedata

from rank_bm25 import BM25Okapi

MOTS_VIDES = set("""a ai au aux avec ce ces cette comment dans de des du elle en est et eu
faire faut il ils je la le les leur leurs ma me mes mon ne nous on ont ou par pas pour qu que
quel quelle quelles quels qui sa se ses son sont sur ta tu un une vous y d l s c j n m
the of in to and is are for what how""".split())


def mots(texte):
    """Minuscules, sans accents, sans mots vides, pluriel simple retiré."""
    texte = unicodedata.normalize("NFD", texte.lower())
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    resultat = []
    for mot in re.findall(r"\w+", texte):
        if mot not in MOTS_VIDES:
            resultat.append(mot[:-1] if len(mot) > 3 and mot[-1] in "sx" else mot)
    return resultat


class Recherche:
    def __init__(self, passages):
        self.passages = passages
        self.mots_passages = [mots(p["texte"]) for p in passages]
        self.bm25 = BM25Okapi(self.mots_passages) if passages else None

    def poids(self, terme):
        """Un mot rare compte plus qu'un mot fréquent ; un mot absent du corpus compte le plus."""
        presence = sum(terme in contenu for contenu in self.mots_passages)
        return math.log(1 + len(self.passages) / (1 + presence))

    def chercher(self, question, k=5):
        """Renvoie les k meilleurs passages, avec leur score et leur couverture.

        couverture = part des mots de la question présents dans le passage, pondérée par
        leur rareté. Elle va de 0 à 1, contrairement au score BM25 : on peut donc lui
        fixer un seuil.
        """
        termes = set(mots(question))
        if not self.bm25 or not termes:
            return []
        poids = {t: self.poids(t) for t in termes}
        scores = self.bm25.get_scores(list(termes))
        resultats = []
        for passage, contenu, score in zip(self.passages, self.mots_passages, scores):
            couverture = sum(poids[t] for t in termes & set(contenu)) / sum(poids.values())
            if couverture > 0:
                resultats.append({**passage, "score": float(score), "couverture": couverture})
        resultats.sort(key=lambda r: r["score"], reverse=True)
        return resultats[:k]
