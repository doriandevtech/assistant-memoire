from assistant_memoire_rag.decoupage import Passage
from assistant_memoire_rag.embeddings import (
    PREFIXE_PASSAGE,
    PREFIXE_REQUETE,
    preparer_passage,
    preparer_requete,
    texte_a_indexer,
)


def _passage(section: str | None, titre: str = "Mon document") -> Passage:
    return Passage(
        identifiant="doc.md#1",
        fichier="doc.md",
        titre_document=titre,
        section=section,
        numero=1,
        texte="Le corps du passage.",
    )


def test_texte_a_indexer_inclut_titre_et_section():
    assert texte_a_indexer(_passage("Contexte")) == (
        "Mon document · Contexte\nLe corps du passage."
    )


def test_texte_a_indexer_sans_section_garde_le_titre_seul():
    assert texte_a_indexer(_passage(None)) == "Mon document\nLe corps du passage."


def test_texte_a_indexer_sans_titre_ni_section_garde_le_texte():
    assert texte_a_indexer(_passage(None, titre="")) == "Le corps du passage."


def test_prefixes_e5_appliques_au_bon_endroit():
    assert preparer_passage("texte") == PREFIXE_PASSAGE + "texte"
    assert preparer_requete("question") == PREFIXE_REQUETE + "question"
    assert PREFIXE_PASSAGE == "passage: "
    assert PREFIXE_REQUETE == "query: "
