"""Découpage d'un document Markdown en passages citables.

Fonctions pures : le texte entre, les passages sortent. Aucune lecture de fichier,
aucune écriture, aucun accès à l'horloge. La lecture du disque est dans une autre couche.

Un passage correspond à une section (titre ``##`` ou ``###``). Une section trop longue
est coupée sur les paragraphes, sans chevauchement entre les morceaux.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

TAILLE_MAX_DEFAUT = 1000

_TITRE_DOCUMENT = re.compile(r"^#\s+(.+?)\s*$")
_TITRE_SECTION = re.compile(r"^#{2,3}\s+(.+?)\s*$")


@dataclass(frozen=True)
class Passage:
    """Un morceau de document, avec les informations nécessaires à une citation."""

    identifiant: str
    fichier: str
    titre_document: str
    section: str | None
    numero: int
    texte: str


def decouper_document(
    nom_fichier: str, contenu: str, taille_max: int = TAILLE_MAX_DEFAUT
) -> list[Passage]:
    """Découpe un document Markdown en passages numérotés dans l'ordre du texte.

    ``nom_fichier`` est le chemin relatif à ``corpus/``. Il entre dans l'identifiant
    (``fichier#numero``), donc il doit être unique dans le corpus.
    """
    if taille_max < 1:
        raise ValueError("taille_max doit être supérieure à 0.")

    titre_document = ""
    sections: list[tuple[str | None, list[str]]] = [(None, [])]

    for ligne in contenu.splitlines():
        if not titre_document:
            titre = _TITRE_DOCUMENT.match(ligne)
            if titre:
                titre_document = titre.group(1)
                continue
        section = _TITRE_SECTION.match(ligne)
        if section:
            sections.append((section.group(1), []))
        else:
            sections[-1][1].append(ligne)

    passages: list[Passage] = []
    for titre_section, lignes in sections:
        corps = "\n".join(lignes).strip()
        if not corps:
            continue
        for morceau in _couper(corps, taille_max):
            numero = len(passages) + 1
            passages.append(
                Passage(
                    identifiant=f"{nom_fichier}#{numero}",
                    fichier=nom_fichier,
                    titre_document=titre_document,
                    section=titre_section,
                    numero=numero,
                    texte=morceau,
                )
            )
    return passages


def _couper(texte: str, taille_max: int) -> list[str]:
    """Coupe un texte en morceaux de ``taille_max`` caractères au plus, sur les paragraphes.

    Un paragraphe plus long que la taille maximale est coupé sur l'espace le plus proche
    de la limite, ou brutalement s'il n'y en a pas.
    """
    if len(texte) <= taille_max:
        return [texte]

    morceaux: list[str] = []
    courant = ""
    for paragraphe in re.split(r"\n\s*\n", texte):
        paragraphe = paragraphe.strip()
        if not paragraphe:
            continue
        for bloc in _couper_paragraphe(paragraphe, taille_max):
            candidat = f"{courant}\n\n{bloc}" if courant else bloc
            if len(candidat) <= taille_max:
                courant = candidat
            else:
                morceaux.append(courant)
                courant = bloc
    if courant:
        morceaux.append(courant)
    return morceaux


def _couper_paragraphe(paragraphe: str, taille_max: int) -> list[str]:
    """Découpe un paragraphe trop long, en privilégiant l'espace le plus proche de la limite."""
    blocs: list[str] = []
    reste = paragraphe
    while len(reste) > taille_max:
        coupe = reste.rfind(" ", 0, taille_max + 1)
        if coupe <= 0:
            coupe = taille_max
        blocs.append(reste[:coupe].strip())
        reste = reste[coupe:].strip()
    if reste:
        blocs.append(reste)
    return blocs
