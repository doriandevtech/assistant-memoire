import pytest

from assistant_memoire_rag.cli import main


@pytest.fixture
def corpus(tmp_path):
    dossier = tmp_path / "corpus"
    dossier.mkdir()
    (dossier / "pilotage.md").write_text(
        "# Pilotage\n\n## Décisions\n\nLa mise en production est repoussée au 29 mars.\n",
        encoding="utf-8",
    )
    (dossier / "tests.md").write_text(
        "# Tests\n\n## Critères\n\nLa recette exige 95 pour cent de scénarios réussis.\n",
        encoding="utf-8",
    )
    return dossier


def _lancer(argv, corpus, index, faux):
    return main(
        ["--corpus", str(corpus), "--index", str(index), *argv],
        fabrique_encodeur=lambda: faux,
    )


def test_indexer_puis_chercher_renvoie_le_bon_document(corpus, tmp_path, faux_encodeur, capsys):
    index = tmp_path / "index"
    assert _lancer(["indexer"], corpus, index, faux_encodeur) == 0
    assert "2 passages indexés" in capsys.readouterr().out

    assert (
        _lancer(
            ["chercher", "La recette exige 95 pour cent de scénarios réussis."],
            corpus,
            index,
            faux_encodeur,
        )
        == 0
    )
    sortie = capsys.readouterr().out
    premier_resultat = sortie.splitlines()[0]
    assert "tests.md#1" in premier_resultat


def test_chercher_sans_index_renvoie_une_erreur_claire(corpus, tmp_path, faux_encodeur, capsys):
    code = _lancer(["chercher", "question"], corpus, tmp_path / "absent", faux_encodeur)

    assert code == 1
    assert "Lancez d'abord la commande indexer" in capsys.readouterr().err


def test_index_perime_affiche_un_avertissement_sans_bloquer(
    corpus, tmp_path, faux_encodeur, capsys
):
    index = tmp_path / "index"
    _lancer(["indexer"], corpus, index, faux_encodeur)
    capsys.readouterr()
    (corpus / "tests.md").write_text("# Tests\n\n## Critères\n\nTexte modifié.\n", encoding="utf-8")

    code = _lancer(["chercher", "recette"], corpus, index, faux_encodeur)

    captures = capsys.readouterr()
    assert code == 0
    assert "ne correspond plus au corpus" in captures.err
    assert captures.out.startswith("1. ")


def test_corpus_vide_refuse_l_indexation(tmp_path, faux_encodeur, capsys):
    vide = tmp_path / "vide"
    vide.mkdir()

    code = _lancer(["indexer"], vide, tmp_path / "index", faux_encodeur)

    assert code == 1
    assert "Aucun passage" in capsys.readouterr().err


def test_k_nul_renvoie_une_erreur(corpus, tmp_path, faux_encodeur, capsys):
    index = tmp_path / "index"
    _lancer(["indexer"], corpus, index, faux_encodeur)

    code = _lancer(["chercher", "recette", "-k", "0"], corpus, index, faux_encodeur)

    assert code == 1
    assert "-k doit être supérieur à 0" in capsys.readouterr().err


def test_modele_different_de_l_index_refuse_la_recherche(corpus, tmp_path, faux_encodeur, capsys):
    index = tmp_path / "index"
    _lancer(["indexer"], corpus, index, faux_encodeur)

    class Autre(type(faux_encodeur)):
        modele = "autre/modele"

    code = main(
        ["--corpus", str(corpus), "--index", str(index), "chercher", "recette"],
        fabrique_encodeur=lambda: Autre(),
    )

    assert code == 1
    assert "autre modèle" in capsys.readouterr().err


def test_argument_inconnu_renvoie_le_code_2(capsys):
    with pytest.raises(SystemExit) as sortie:
        main(["commande-inconnue"], fabrique_encodeur=lambda: None)
    assert sortie.value.code == 2


class _ClientFixe:
    def __init__(self, texte):
        self.texte = texte
        self.appels = 0

    def generer(self, systeme, message):
        self.appels += 1
        return self.texte


def _lancer_repondre(question, corpus, index, faux, client):
    return main(
        ["--corpus", str(corpus), "--index", str(index), "repondre", question],
        fabrique_encodeur=lambda: faux,
        fabrique_client=lambda: client,
    )


def test_repondre_affiche_la_reponse_et_les_sources(corpus, tmp_path, faux_encodeur, capsys):
    index = tmp_path / "index"
    _lancer(["indexer"], corpus, index, faux_encodeur)
    capsys.readouterr()
    client = _ClientFixe("La recette exige 95 pour cent [1].")

    code = _lancer_repondre(
        "La recette exige 95 pour cent de scénarios réussis.", corpus, index, faux_encodeur, client
    )

    sortie = capsys.readouterr().out
    assert code == 0
    assert client.appels == 1
    assert "La recette exige 95 pour cent [1]." in sortie
    assert "Sources :" in sortie
    assert "[1] tests.md#1" in sortie
    assert "À vérifier" not in sortie


def test_repondre_hors_corpus_refuse_sans_appeler_l_api(corpus, tmp_path, faux_encodeur, capsys):
    index = tmp_path / "index"
    _lancer(["indexer"], corpus, index, faux_encodeur)
    capsys.readouterr()
    client = _ClientFixe("ne doit pas être utilisé [1].")

    code = _lancer_repondre("vélo électrique rouge", corpus, index, faux_encodeur, client)

    sortie = capsys.readouterr().out
    assert code == 0
    assert client.appels == 0
    assert "Je ne trouve pas cette information dans le corpus." in sortie
    assert "Sources" not in sortie


def test_repondre_sans_cle_d_api_affiche_une_erreur(
    corpus, tmp_path, faux_encodeur, capsys, monkeypatch
):
    index = tmp_path / "index"
    _lancer(["indexer"], corpus, index, faux_encodeur)
    capsys.readouterr()
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    code = main(
        [
            "--corpus",
            str(corpus),
            "--index",
            str(index),
            "repondre",
            "La recette exige 95 pour cent de scénarios réussis.",
        ],
        fabrique_encodeur=lambda: faux_encodeur,
    )

    assert code == 1
    assert "ANTHROPIC_API_KEY" in capsys.readouterr().err


def test_repondre_citation_invalide_affiche_une_erreur_sans_reponse(
    corpus, tmp_path, faux_encodeur, capsys
):
    index = tmp_path / "index"
    _lancer(["indexer"], corpus, index, faux_encodeur)
    capsys.readouterr()
    client = _ClientFixe("Réponse sans source.")

    code = _lancer_repondre(
        "La recette exige 95 pour cent de scénarios réussis.", corpus, index, faux_encodeur, client
    )

    captures = capsys.readouterr()
    assert code == 1
    assert "Réponse sans source" not in captures.out
    assert "ne cite aucun passage" in captures.err


def test_repondre_local_utilise_le_modele_local_sans_cle(
    corpus, tmp_path, faux_encodeur, capsys, monkeypatch
):
    index = tmp_path / "index"
    _lancer(["indexer"], corpus, index, faux_encodeur)
    capsys.readouterr()
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    client = _ClientFixe("La recette exige 95 pour cent [1].")
    monkeypatch.setattr("assistant_memoire_rag.cli.ClientLocal", lambda: client)

    code = main(
        [
            "--corpus",
            str(corpus),
            "--index",
            str(index),
            "repondre",
            "--local",
            "La recette exige 95 pour cent de scénarios réussis.",
        ],
        fabrique_encodeur=lambda: faux_encodeur,
    )

    assert code == 0
    assert client.appels == 1
    sortie = capsys.readouterr().out
    assert "95 pour cent [1]" in sortie
    assert "À vérifier dans les sources citées." in sortie
