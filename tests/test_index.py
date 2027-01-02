import json
import os

import numpy as np
import pytest

from assistant_memoire_rag.decoupage import Passage
from assistant_memoire_rag.index import (
    FICHIER_INDEX,
    Index,
    IndexAbsent,
    charger,
    empreinte_corpus,
    sauvegarder,
)


def _passage(numero: int, texte: str = "un texte") -> Passage:
    return Passage(
        identifiant=f"doc.md#{numero}",
        fichier="doc.md",
        titre_document="Doc",
        section="Section",
        numero=numero,
        texte=texte,
    )


def _index(passages: list[Passage]) -> Index:
    return Index(
        passages=passages,
        vecteurs=np.eye(len(passages), 3, dtype=np.float32),
        modele="faux/encodeur",
        revision="test",
        empreinte=empreinte_corpus(passages),
    )


def test_aller_retour_sauvegarde_chargement(tmp_path):
    passages = [_passage(1, "premier"), _passage(2, "second, avec accents é")]
    index = _index(passages)

    sauvegarder(index, tmp_path)
    relu = charger(tmp_path)

    assert relu.passages == passages
    assert np.array_equal(relu.vecteurs, index.vecteurs)
    assert relu.modele == "faux/encodeur"
    assert relu.revision == "test"
    assert relu.empreinte == index.empreinte


def test_sauvegarde_remplace_l_index_precedent_sans_fichier_temporaire(tmp_path):
    sauvegarder(_index([_passage(1), _passage(2)]), tmp_path)
    sauvegarder(_index([_passage(1)]), tmp_path)

    assert len(charger(tmp_path).passages) == 1
    assert [p.name for p in tmp_path.iterdir()] == [FICHIER_INDEX]


def test_coupure_en_pleine_ecriture_garde_l_ancien_index_coherent(tmp_path, monkeypatch):
    sauvegarder(_index([_passage(1), _passage(2)]), tmp_path)

    def ecriture_coupee(fichier, **kwargs):
        # Une partie des octets arrive sur le disque, puis l'écriture s'interrompt.
        fichier.write(b"PK\x03\x04 debut d'un index tronque")
        raise OSError("coupure simulée pendant l'écriture")

    monkeypatch.setattr(np, "savez", ecriture_coupee)
    with pytest.raises(OSError):
        sauvegarder(_index([_passage(1)]), tmp_path)

    monkeypatch.undo()
    relu = charger(tmp_path)
    assert len(relu.passages) == 2
    assert relu.vecteurs.shape[0] == 2
    assert [p.name for p in tmp_path.iterdir()] == [FICHIER_INDEX]


def test_echec_au_remplacement_garde_l_ancien_index(tmp_path, monkeypatch):
    sauvegarder(_index([_passage(1), _passage(2)]), tmp_path)

    def remplacement_refuse(source, cible):
        raise OSError("remplacement refusé simulé")

    monkeypatch.setattr(os, "replace", remplacement_refuse)
    with pytest.raises(OSError):
        sauvegarder(_index([_passage(1)]), tmp_path)

    monkeypatch.undo()
    assert len(charger(tmp_path).passages) == 2
    assert [p.name for p in tmp_path.iterdir()] == [FICHIER_INDEX]


def test_index_absent_leve_index_absent(tmp_path):
    with pytest.raises(IndexAbsent):
        charger(tmp_path / "rien")


def test_metadonnees_incoherentes_avec_les_vecteurs_leve_une_erreur(tmp_path):
    metadonnees = json.dumps(
        {
            "modele": "m",
            "revision": "r",
            "empreinte": "e",
            "passages": [
                {
                    "identifiant": "doc.md#1",
                    "fichier": "doc.md",
                    "titre_document": "Doc",
                    "section": None,
                    "numero": 1,
                    "texte": "a",
                },
                {
                    "identifiant": "doc.md#2",
                    "fichier": "doc.md",
                    "titre_document": "Doc",
                    "section": None,
                    "numero": 2,
                    "texte": "b",
                },
            ],
        }
    )
    np.savez(
        tmp_path / FICHIER_INDEX,
        vecteurs=np.zeros((1, 3), dtype=np.float32),
        metadonnees=np.array(metadonnees),
    )

    with pytest.raises(ValueError, match="incohérent"):
        charger(tmp_path)


def test_metadonnees_mal_formees_leve_une_erreur_propre(tmp_path):
    np.savez(
        tmp_path / FICHIER_INDEX,
        vecteurs=np.zeros((1, 3), dtype=np.float32),
        metadonnees=np.array(json.dumps({"autre": 1})),
    )

    with pytest.raises(ValueError, match="illisible"):
        charger(tmp_path)


def test_sauvegarde_refuse_des_vecteurs_desalignes(tmp_path):
    index = Index(
        passages=[_passage(1), _passage(2)],
        vecteurs=np.zeros((1, 3), dtype=np.float32),
        modele="m",
        revision="r",
        empreinte="e",
    )
    with pytest.raises(ValueError):
        sauvegarder(index, tmp_path)


def test_empreinte_change_avec_le_texte_et_l_ordre():
    base = [_passage(1, "a"), _passage(2, "b")]
    assert empreinte_corpus(base) == empreinte_corpus([_passage(1, "a"), _passage(2, "b")])
    assert empreinte_corpus(base) != empreinte_corpus([_passage(1, "a"), _passage(2, "c")])
    assert empreinte_corpus(base) != empreinte_corpus(list(reversed(base)))


def _archive_sans_vecteurs(chemin):
    with open(chemin, "wb") as f:
        np.savez(f, metadonnees=np.array("{}"))


def _metadonnees_pas_json(chemin):
    with open(chemin, "wb") as f:
        np.savez(f, vecteurs=np.zeros((1, 3)), metadonnees=np.array("{"))


@pytest.mark.parametrize(
    "abimer",
    [
        lambda chemin: chemin.write_bytes(b""),
        lambda chemin: chemin.write_bytes(b"abc\n"),
        lambda chemin: chemin.write_bytes(b"PK\x03\x04 tronque"),
        _archive_sans_vecteurs,
        _metadonnees_pas_json,
    ],
    ids=["vide", "texte", "zip tronque", "sans vecteurs", "json invalide"],
)
def test_index_abime_demande_de_reindexer(tmp_path, abimer):
    abimer(tmp_path / FICHIER_INDEX)

    with pytest.raises(ValueError, match="illisible.*indexer") as info:
        charger(tmp_path)

    assert "pickle" not in str(info.value)


@pytest.mark.parametrize(
    "vecteurs", [np.array(1.0), np.zeros(1)], ids=["scalaire", "une dimension"]
)
def test_vecteurs_de_mauvaise_forme_demandent_de_reindexer(tmp_path, vecteurs):
    metadonnees = json.dumps({"modele": "m", "revision": "r", "empreinte": "e", "passages": []})
    np.savez(tmp_path / FICHIER_INDEX, vecteurs=vecteurs, metadonnees=np.array(metadonnees))

    with pytest.raises(ValueError, match="illisible.*indexer"):
        charger(tmp_path)
