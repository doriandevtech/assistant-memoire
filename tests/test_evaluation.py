import json
from pathlib import Path

import pytest

from assistant_memoire_rag.evaluation import (
    atteint_seuil,
    compter_refus,
    document_trouve,
    faits_presents,
    taux,
)

RACINE = Path(__file__).resolve().parents[1]


def test_document_trouve_au_premier_rang():
    assert document_trouve(["a.md", "b.md"], ["a.md"], k=1) is True


def test_document_trouve_seulement_au_rang_k_exact():
    fichiers = ["x.md", "y.md", "a.md"]
    assert document_trouve(fichiers, ["a.md"], k=2) is False
    assert document_trouve(fichiers, ["a.md"], k=3) is True


def test_document_absent_des_resultats():
    assert document_trouve(["x.md", "y.md"], ["a.md"], k=5) is False


def test_plusieurs_documents_attendus_suffit_d_un_seul():
    assert document_trouve(["y.md", "b.md"], ["a.md", "b.md"], k=2) is True


def test_liste_de_resultats_vide_donne_faux():
    assert document_trouve([], ["a.md"], k=5) is False


def test_attendus_vides_donne_faux():
    assert document_trouve(["a.md"], [], k=1) is False


def test_k_nul_ou_negatif_leve_une_erreur():
    with pytest.raises(ValueError):
        document_trouve(["a.md"], ["a.md"], k=0)
    with pytest.raises(ValueError):
        document_trouve(["a.md"], ["a.md"], k=-1)


def test_taux_proportion_simple():
    assert taux(14, 16) == pytest.approx(0.875)
    assert taux(0, 4) == 0.0


def test_taux_sans_question_leve_une_erreur():
    with pytest.raises(ValueError):
        taux(0, 0)


def test_seuil_atteint_a_la_borne_incluse():
    assert atteint_seuil(4, 5, 0.80) is True


def test_seuil_non_atteint_juste_en_dessous():
    assert atteint_seuil(3, 4, 0.80) is False


def test_compter_refus_repartit_par_motif():
    motifs = ["score", None, "mots", "score", None, None]
    assert compter_refus(motifs) == {"score": 2, "mots": 1, "envoyees": 3}


def test_compter_refus_sans_question():
    assert compter_refus([]) == {"score": 0, "mots": 0, "envoyees": 0}


def test_compter_refus_motif_inconnu_leve_une_erreur():
    with pytest.raises(ValueError):
        compter_refus(["autre"])


def test_le_jeu_de_questions_est_coherent():
    questions = json.loads((RACINE / "evals" / "questions.json").read_text("utf-8"))
    categories = [q["categorie"] for q in questions]
    assert {c: categories.count(c) for c in set(categories)} == {
        "corpus": 22,
        "sans_reponse": 8,
        "sans_rapport": 8,
    }
    assert len({q["question"] for q in questions}) == len(questions)
    for q in questions:
        assert bool(q["documents"]) == (q["categorie"] == "corpus"), q["question"]
        assert bool(q.get("faits")) == (q["categorie"] == "corpus"), q["question"]
        for document in q["documents"]:
            assert (RACINE / "corpus" / document).is_file(), document


def test_faits_presents_exige_chaque_groupe():
    faits = [["95"], ["bloquante", "bloquantes"]]
    assert faits_presents("95 % et aucune anomalie Bloquante.", faits) is True
    assert faits_presents("95 % des scénarios.", faits) is False


def test_faits_presents_ignore_accents_et_retours_a_la_ligne():
    assert faits_presents("Le budget n'est PAS\ndetaille.", [["pas détaillé"]]) is True


def test_faits_presents_compare_des_mots_entiers():
    assert faits_presents("Objectif : 300 ms.", [["30"]]) is False


def test_faits_presents_ignore_les_citations():
    assert faits_presents("Le niveau est élevé [6].", [["6"]]) is False


def test_faits_vides_leve_une_erreur():
    with pytest.raises(ValueError):
        faits_presents("texte", [])
