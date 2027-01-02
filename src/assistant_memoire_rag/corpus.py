"""Lecture du corpus sur disque. Seule couche de ce module à toucher aux fichiers."""

from __future__ import annotations

from pathlib import Path

from assistant_memoire_rag.decoupage import Passage, decouper_document


def charger_corpus(dossier: Path) -> list[Passage]:
    """Lit tous les Markdown du dossier (récursivement) et renvoie leurs passages.

    Les fichiers sont triés par chemin, pour que la numérotation soit stable d'un lancement
    à l'autre. Le nom d'un fichier est son chemin relatif à ``dossier``, en séparateurs ``/``.

    Un lien symbolique qui pointe hors du dossier est ignoré : son contenu pourrait sinon
    partir à l'API avec les passages. Lève ``ValueError`` sur un fichier qui n'est pas en UTF-8.
    """
    racine = dossier.resolve()
    passages: list[Passage] = []
    for chemin in sorted(dossier.rglob("*.md")):
        nom = chemin.relative_to(dossier).as_posix()
        try:
            cible = chemin.resolve()
        except RuntimeError as erreur:  # Python 3.12 ; ensuite, la lecture lève OSError.
            raise ValueError(f"« {nom} » est un lien symbolique en boucle.") from erreur
        if not cible.is_relative_to(racine):
            continue
        try:
            contenu = chemin.read_text(encoding="utf-8")
        except UnicodeDecodeError as erreur:
            raise ValueError(f"« {nom} » n'est pas encodé en UTF-8.") from erreur
        passages.extend(decouper_document(nom, contenu))
    return passages
