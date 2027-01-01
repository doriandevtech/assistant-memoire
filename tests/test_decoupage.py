from pathlib import Path

import pytest

from assistant_memoire_rag.decoupage import TAILLE_MAX_DEFAUT, decouper_document

CORPUS = Path(__file__).resolve().parents[1] / "corpus"


def test_une_section_donne_un_passage_dans_l_ordre():
    texte = "# Titre\n\n## Un\n\nTexte un.\n\n## Deux\n\nTexte deux.\n"
    passages = decouper_document("doc.md", texte)

    assert [p.section for p in passages] == ["Un", "Deux"]
    assert [p.texte for p in passages] == ["Texte un.", "Texte deux."]


def test_metadonnees_renseignees():
    texte = "# Mon document\n\n## Contexte\n\nDu texte.\n"
    (passage,) = decouper_document("specs/doc.md", texte)

    assert passage.fichier == "specs/doc.md"
    assert passage.titre_document == "Mon document"
    assert passage.section == "Contexte"
    assert passage.numero == 1
    assert passage.identifiant == "specs/doc.md#1"


def test_sous_section_est_un_passage_a_part():
    texte = "## Parent\n\nIntro.\n\n### Enfant\n\nDétail.\n"
    passages = decouper_document("doc.md", texte)

    assert [p.section for p in passages] == ["Parent", "Enfant"]


def test_section_vide_n_est_pas_un_passage():
    texte = "## Vide\n\n## Plein\n\nDu texte.\n"
    passages = decouper_document("doc.md", texte)

    assert [p.section for p in passages] == ["Plein"]


def test_document_sans_section_donne_un_passage_sans_section():
    texte = "# Titre seul\n\nDu texte sans titre de section.\n"
    (passage,) = decouper_document("doc.md", texte)

    assert passage.section is None
    assert passage.titre_document == "Titre seul"
    assert passage.texte == "Du texte sans titre de section."


def test_document_vide_ne_donne_aucun_passage():
    assert decouper_document("doc.md", "# Titre\n\n\n") == []


def test_section_trop_longue_est_coupee_sur_les_paragraphes():
    paragraphe = "Phrase courte. " * 30  # environ 450 caractères
    texte = f"## Longue\n\n{paragraphe.strip()}\n\n{paragraphe.strip()}\n\n{paragraphe.strip()}\n"
    passages = decouper_document("doc.md", texte, taille_max=500)

    assert len(passages) > 1
    assert all(p.section == "Longue" for p in passages)
    assert all(len(p.texte) <= 500 for p in passages)


def test_paragraphe_sans_espace_est_coupe_brutalement():
    texte = "## Bloc\n\n" + "x" * 250 + "\n"
    passages = decouper_document("doc.md", texte, taille_max=100)

    assert all(len(p.texte) <= 100 for p in passages)
    assert "".join(p.texte for p in passages) == "x" * 250


def test_aucun_passage_ne_depasse_la_taille_maximale():
    corps = " ".join(["mot"] * 2000)
    passages = decouper_document("doc.md", f"## Grand\n\n{corps}\n", taille_max=300)

    assert passages
    assert all(len(p.texte) <= 300 for p in passages)


def test_identifiants_uniques_et_numeros_croissants():
    texte = "## A\n\n" + ("mot " * 400) + "\n\n## B\n\nFin.\n"
    passages = decouper_document("doc.md", texte, taille_max=200)

    identifiants = [p.identifiant for p in passages]
    assert len(identifiants) == len(set(identifiants))
    assert [p.numero for p in passages] == list(range(1, len(passages) + 1))


def test_taille_max_invalide_leve_une_erreur():
    with pytest.raises(ValueError):
        decouper_document("doc.md", "## A\n\nTexte.", taille_max=0)


def test_taille_par_defaut_raisonnable():
    assert TAILLE_MAX_DEFAUT == 1000


@pytest.mark.skipif(not CORPUS.is_dir(), reason="corpus absent")
def test_chaque_document_du_corpus_donne_des_passages_valides():
    fichiers = sorted(CORPUS.glob("*.md"))
    assert fichiers, "le corpus ne contient aucun Markdown"

    identifiants: set[str] = set()
    for chemin in fichiers:
        passages = decouper_document(chemin.name, chemin.read_text(encoding="utf-8"))
        assert passages, f"{chemin.name} ne donne aucun passage"
        for passage in passages:
            assert passage.texte.strip(), f"passage vide dans {chemin.name}"
            assert len(passage.texte) <= TAILLE_MAX_DEFAUT
            assert passage.identifiant not in identifiants
            identifiants.add(passage.identifiant)
