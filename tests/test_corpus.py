import pytest

from assistant_memoire_rag.corpus import charger_corpus


def test_noms_relatifs_et_ordre_stable(tmp_path):
    (tmp_path / "b.md").write_text("## B\n\nTexte b.\n", encoding="utf-8")
    (tmp_path / "a.md").write_text("## A\n\nTexte a.\n", encoding="utf-8")
    sous = tmp_path / "specs"
    sous.mkdir()
    (sous / "c.md").write_text("## C\n\nTexte c.\n", encoding="utf-8")

    passages = charger_corpus(tmp_path)

    assert [p.fichier for p in passages] == ["a.md", "b.md", "specs/c.md"]
    assert [p.identifiant for p in passages] == ["a.md#1", "b.md#1", "specs/c.md#1"]


def test_ignore_les_fichiers_qui_ne_sont_pas_markdown(tmp_path):
    (tmp_path / "note.txt").write_text("## Non\n\nIgnoré.\n", encoding="utf-8")
    (tmp_path / "doc.md").write_text("## Oui\n\nPris.\n", encoding="utf-8")

    assert [p.fichier for p in charger_corpus(tmp_path)] == ["doc.md"]


def test_dossier_vide_donne_aucun_passage(tmp_path):
    assert charger_corpus(tmp_path) == []


def test_fichier_mal_encode_est_nomme(tmp_path):
    (tmp_path / "note.md").write_bytes("## Été\n\nTexte.\n".encode("latin-1"))

    with pytest.raises(ValueError, match="note.md.*UTF-8"):
        charger_corpus(tmp_path)


def test_ignore_un_lien_qui_sort_du_corpus(tmp_path):
    corpus = tmp_path / "corpus"
    corpus.mkdir()
    (corpus / "doc.md").write_text("## Oui\n\nPris.\n", encoding="utf-8")
    (tmp_path / "prive.md").write_text("## Non\n\nPrivé.\n", encoding="utf-8")
    (corpus / "lien.md").symlink_to(tmp_path / "prive.md")
    (corpus / "interne.md").symlink_to(corpus / "doc.md")

    assert [p.fichier for p in charger_corpus(corpus)] == ["doc.md", "interne.md"]


def test_lien_en_boucle_donne_une_erreur_geree_par_la_cli(tmp_path):
    (tmp_path / "boucle.md").symlink_to("boucle.md")

    with pytest.raises((ValueError, OSError), match="boucle.md"):
        charger_corpus(tmp_path)
