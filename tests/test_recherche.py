import numpy as np
import pytest

from assistant_memoire_rag.decoupage import Passage
from assistant_memoire_rag.recherche import top_k


def _passages(n: int) -> list[Passage]:
    return [
        Passage(
            identifiant=f"doc.md#{i + 1}",
            fichier="doc.md",
            titre_document="Doc",
            section=None,
            numero=i + 1,
            texte=f"passage {i}",
        )
        for i in range(n)
    ]


def test_renvoie_les_plus_proches_du_plus_proche_au_moins_proche():
    vecteurs = np.array([[1.0, 0.0], [0.0, 1.0], [0.6, 0.8]], dtype=np.float32)
    requete = np.array([0.0, 1.0], dtype=np.float32)

    resultats = top_k(requete, vecteurs, _passages(3), k=2)

    assert [r.passage.identifiant for r in resultats] == ["doc.md#2", "doc.md#3"]
    assert resultats[0].score == pytest.approx(1.0)


def test_egalite_de_score_conserve_l_ordre_du_corpus():
    vecteurs = np.array([[1.0, 0.0], [1.0, 0.0], [1.0, 0.0]], dtype=np.float32)
    requete = np.array([1.0, 0.0], dtype=np.float32)

    resultats = top_k(requete, vecteurs, _passages(3), k=3)

    assert [r.passage.numero for r in resultats] == [1, 2, 3]


def test_k_superieur_au_nombre_de_passages_renvoie_tout():
    vecteurs = np.eye(2, dtype=np.float32)
    resultats = top_k(np.array([1.0, 0.0], dtype=np.float32), vecteurs, _passages(2), k=10)

    assert len(resultats) == 2


def test_index_vide_renvoie_une_liste_vide():
    vecteurs = np.zeros((0, 4), dtype=np.float32)
    assert top_k(np.zeros(4, dtype=np.float32), vecteurs, [], k=5) == []


@pytest.mark.parametrize("k", [0, -1])
def test_k_non_positif_leve_une_erreur(k):
    vecteurs = np.eye(2, dtype=np.float32)
    with pytest.raises(ValueError):
        top_k(np.array([1.0, 0.0], dtype=np.float32), vecteurs, _passages(2), k=k)


def test_dimension_de_la_question_incoherente_leve_une_erreur():
    vecteurs = np.eye(2, dtype=np.float32)
    with pytest.raises(ValueError):
        top_k(np.ones(3, dtype=np.float32), vecteurs, _passages(2), k=1)


def test_vecteurs_et_passages_desalignes_leve_une_erreur():
    vecteurs = np.eye(2, dtype=np.float32)
    with pytest.raises(ValueError):
        top_k(np.array([1.0, 0.0], dtype=np.float32), vecteurs, _passages(3), k=1)
