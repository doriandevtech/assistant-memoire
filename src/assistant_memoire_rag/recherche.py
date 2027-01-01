"""Recherche des passages les plus proches d'une question.

Fonction pure : vecteurs et passages entrent, résultats sortent. Les vecteurs sont
normalisés en amont, donc le produit scalaire vaut la similarité cosinus.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from assistant_memoire_rag.decoupage import Passage


@dataclass(frozen=True)
class Resultat:
    passage: Passage
    score: float


def top_k(
    requete: np.ndarray, vecteurs: np.ndarray, passages: list[Passage], k: int
) -> list[Resultat]:
    """Renvoie les ``k`` passages les plus proches, du plus au moins proche.

    En cas d'égalité de score, l'ordre du corpus est conservé. Si ``k`` dépasse le nombre de
    passages, tous sont renvoyés.
    """
    if k < 1:
        raise ValueError("k doit être supérieur à 0.")
    if vecteurs.shape[0] != len(passages):
        raise ValueError("Le nombre de vecteurs ne correspond pas au nombre de passages.")
    if len(passages) == 0:
        return []
    if requete.shape != (vecteurs.shape[1],):
        raise ValueError("La dimension de la question ne correspond pas à l'index.")

    scores = vecteurs @ requete
    ordre = np.argsort(-scores, kind="stable")[:k]
    return [Resultat(passage=passages[i], score=float(scores[i])) for i in ordre]
