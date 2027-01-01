"""Encodage des textes en vecteurs.

Les fonctions de préparation sont pures et testées sans modèle. ``EncodeurE5`` est la seule
partie qui charge le modèle local ; l'import de ``sentence_transformers`` y est tardif, pour
que les tests et la CLI d'aide ne le chargent pas.
"""

from __future__ import annotations

from typing import Protocol

import numpy as np

from assistant_memoire_rag.decoupage import Passage

PREFIXE_PASSAGE = "passage: "
PREFIXE_REQUETE = "query: "


def texte_a_indexer(passage: Passage) -> str:
    """Texte encodé pour un passage : titre du document et section, puis le texte.

    Le titre et la section sont inclus pour que la recherche retrouve un passage à partir
    du sujet du document, même si le texte seul ne le dit pas.
    """
    entete = " · ".join(x for x in (passage.titre_document, passage.section) if x)
    return f"{entete}\n{passage.texte}" if entete else passage.texte


def preparer_passage(texte: str) -> str:
    """Préfixe attendu par e5 pour un document. Obligatoire, même pour du français."""
    return PREFIXE_PASSAGE + texte


def preparer_requete(texte: str) -> str:
    """Préfixe attendu par e5 pour une question."""
    return PREFIXE_REQUETE + texte


class Encodeur(Protocol):
    """Ce que la CLI attend d'un modèle d'embeddings."""

    modele: str
    revision: str
    dimension: int

    def encoder_passages(self, textes: list[str]) -> np.ndarray: ...

    def encoder_requete(self, texte: str) -> np.ndarray: ...


class EncodeurE5:
    """Modèle local ``intfloat/multilingual-e5-small`` (MIT, 384 dimensions, 512 tokens).

    La révision est épinglée : un changement de poids sur le dépôt distant ne doit pas
    modifier silencieusement les résultats.
    """

    modele = "intfloat/multilingual-e5-small"
    revision = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
    dimension = 384

    def __init__(self) -> None:
        from sentence_transformers import SentenceTransformer

        self._modele = SentenceTransformer(self.modele, revision=self.revision)

    def encoder_passages(self, textes: list[str]) -> np.ndarray:
        if not textes:
            return np.zeros((0, self.dimension), dtype=np.float32)
        vecteurs = self._modele.encode(
            [preparer_passage(t) for t in textes], normalize_embeddings=True, batch_size=16
        )
        return np.asarray(vecteurs, dtype=np.float32)

    def encoder_requete(self, texte: str) -> np.ndarray:
        vecteur = self._modele.encode(preparer_requete(texte), normalize_embeddings=True)
        return np.asarray(vecteur, dtype=np.float32)
