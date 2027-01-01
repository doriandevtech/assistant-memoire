import hashlib
import re

import numpy as np
import pytest


class FauxEncodeur:
    """Encodeur déterministe sans modèle : sac de mots haché, pour tester sans téléchargement."""

    modele = "faux/encodeur"
    revision = "test"
    dimension = 128

    def _vecteur(self, texte: str) -> np.ndarray:
        v = np.zeros(self.dimension, dtype=np.float32)
        for mot in re.findall(r"\w+", texte.lower()):
            bucket = int(hashlib.md5(mot.encode("utf-8")).hexdigest(), 16) % self.dimension
            v[bucket] += 1
        norme = np.linalg.norm(v)
        return v / norme if norme else v

    def encoder_passages(self, textes: list[str]) -> np.ndarray:
        if not textes:
            return np.zeros((0, self.dimension), dtype=np.float32)
        return np.stack([self._vecteur(t) for t in textes])

    def encoder_requete(self, texte: str) -> np.ndarray:
        return self._vecteur(texte)


@pytest.fixture
def faux_encodeur() -> FauxEncodeur:
    return FauxEncodeur()
