"""Index d'embeddings sur disque, dans un seul fichier ``index.npz``.

Les vecteurs et les métadonnées (passages, modèle, empreinte) sont dans le même fichier. Une
écriture ne peut donc pas laisser des vecteurs d'un index avec les passages d'un autre : soit
le fichier est remplacé en entier, soit l'ancien reste en place.
"""

from __future__ import annotations

import hashlib
import json
import os
import zipfile
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import IO

import numpy as np

from assistant_memoire_rag.decoupage import Passage

FICHIER_INDEX = "index.npz"


class IndexAbsent(Exception):
    """Aucun index utilisable dans le dossier demandé."""


@dataclass(frozen=True)
class Index:
    passages: list[Passage]
    vecteurs: np.ndarray
    modele: str
    revision: str
    empreinte: str


def empreinte_corpus(passages: list[Passage]) -> str:
    """Empreinte SHA-256 des passages : change dès qu'un passage ou une section change."""
    h = hashlib.sha256()
    for passage in passages:
        for champ in (
            passage.identifiant,
            passage.titre_document,
            passage.section or "",
            passage.texte,
        ):
            h.update(champ.encode("utf-8"))
            h.update(b"\x1f")
        h.update(b"\x1e")
    return h.hexdigest()


def sauvegarder(index: Index, dossier: Path) -> None:
    """Écrit l'index dans ``dossier``, en remplaçant l'éventuel index précédent."""
    if len(index.passages) != index.vecteurs.shape[0]:
        raise ValueError("Le nombre de vecteurs ne correspond pas au nombre de passages.")

    dossier.mkdir(parents=True, exist_ok=True)
    metadonnees = json.dumps(
        {
            "modele": index.modele,
            "revision": index.revision,
            "empreinte": index.empreinte,
            "passages": [asdict(p) for p in index.passages],
        },
        ensure_ascii=False,
    )
    _ecrire_atomique(
        dossier / FICHIER_INDEX,
        lambda f: np.savez(
            f,
            vecteurs=index.vecteurs,
            metadonnees=np.array(metadonnees),
        ),
    )


def charger(dossier: Path) -> Index:
    """Charge l'index.

    Lève ``IndexAbsent`` s'il n'existe pas, ``ValueError`` s'il est illisible ou incohérent.
    """
    chemin = dossier / FICHIER_INDEX
    if not chemin.is_file():
        raise IndexAbsent(f"Aucun index dans « {dossier} ». Lancez d'abord la commande indexer.")

    # Le message d'origine de numpy peut conseiller « allow_pickle=True », ce qui permettrait à
    # un fichier piégé d'exécuter du code : on le remplace toujours.
    try:
        with np.load(chemin, allow_pickle=False) as fichier:
            vecteurs = fichier["vecteurs"]
            donnees = json.loads(str(fichier["metadonnees"]))
            passages = [Passage(**p) for p in donnees["passages"]]
            modele = donnees["modele"]
            revision = donnees["revision"]
            empreinte = donnees["empreinte"]
        if vecteurs.ndim != 2:
            raise ValueError("Les vecteurs doivent former un tableau à deux dimensions.")
    except (EOFError, KeyError, TypeError, ValueError, zipfile.BadZipFile) as erreur:
        raise ValueError(
            f"Index illisible dans « {dossier} ». Relancez la commande indexer."
        ) from erreur

    if len(passages) != vecteurs.shape[0]:
        raise ValueError("Index incohérent : passages et vecteurs ne correspondent pas.")
    return Index(
        passages=passages,
        vecteurs=vecteurs,
        modele=modele,
        revision=revision,
        empreinte=empreinte,
    )


def _ecrire_atomique(chemin: Path, ecrire: Callable[[IO[bytes]], object]) -> None:
    """Écrit dans un fichier temporaire, puis remplace ``chemin`` d'un coup.

    En cas d'échec, le temporaire est supprimé et l'ancien fichier reste intact.
    """
    temporaire = chemin.with_name(chemin.name + ".tmp")
    try:
        with open(temporaire, "wb") as f:
            ecrire(f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporaire, chemin)
    except BaseException:
        temporaire.unlink(missing_ok=True)
        raise
