import pytest

from assistant_memoire_rag.lexique import aucun_mot_commun, mots_utiles


def test_mots_vides_et_mots_courts_sont_ecartes():
    assert mots_utiles("Quel est le budget de la mise en production ?") == {
        "budge",
        "mise",
        "produ",
    }


def test_accents_et_casse_sont_ignores():
    assert mots_utiles("RÉCETTE") == mots_utiles("recette")


def test_pluriel_et_conjugaison_partagent_le_radical():
    assert mots_utiles("recettes") == mots_utiles("recette")


def test_question_et_passage_sans_mot_commun():
    assert aucun_mot_commun(
        "Quelle est la recette de la tarte aux pommes ?",
        "Le budget du projet est détaillé dans la charte.",
    )


def test_un_seul_mot_commun_suffit_a_ne_pas_refuser():
    assert not aucun_mot_commun(
        "Quel est le budget du projet Orion ?",
        "Le budget du projet est détaillé dans la charte.",
    )


def test_question_sans_mot_utile_n_est_pas_jugee():
    assert not aucun_mot_commun("Quoi ?", "Un texte quelconque.")


@pytest.mark.parametrize("texte", ["", "   "])
def test_texte_vide_n_a_aucun_mot_en_commun(texte):
    assert aucun_mot_commun("budget du projet", texte)
