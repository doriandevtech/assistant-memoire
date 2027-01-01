"""Calculs de l'évaluation de la recherche et du refus. Fonctions pures, sans modèle ni fichier.

Le script ``evals/evaluer.py`` s'occupe de charger les données et d'afficher les
résultats ; le calcul proprement dit est ici, pour être testé.
"""

from __future__ import annotations

import re
import unicodedata


def document_trouve(fichiers: list[str], attendus: list[str], k: int) -> bool:
    """Vrai si un des documents attendus figure parmi les ``k`` premiers fichiers.

    ``fichiers`` est dans l'ordre de pertinence. Lève ``ValueError`` si ``k`` est inférieur à 1.
    """
    if k < 1:
        raise ValueError("k doit être supérieur à 0.")
    return any(fichier in attendus for fichier in fichiers[:k])


def taux(reussites: int, total: int) -> float:
    """Proportion de réussites. Lève ``ValueError`` si ``total`` est nul."""
    if total < 1:
        raise ValueError("Aucune question évaluée : le taux n'est pas défini.")
    return reussites / total


def atteint_seuil(reussites: int, total: int, seuil: float) -> bool:
    """Vrai si le taux de réussites atteint ``seuil`` (borne incluse)."""
    return taux(reussites, total) >= seuil


def compter_refus(motifs: list[str | None]) -> dict[str, int]:
    """Répartit les questions entre refus par le score, refus par les mots et envoi au modèle.

    ``motifs`` contient un élément par question : ``"score"``, ``"mots"`` ou None (envoyée).
    Lève ``ValueError`` sur un autre motif.
    """
    comptes = {"score": 0, "mots": 0, "envoyees": 0}
    for motif in motifs:
        if motif not in ("score", "mots", None):
            raise ValueError(f"Motif de refus inconnu : {motif!r}")
        comptes[motif or "envoyees"] += 1
    return comptes


def _normaliser(texte: str) -> str:
    decompose = unicodedata.normalize("NFD", texte.lower())
    return " ".join("".join(c for c in decompose if unicodedata.category(c) != "Mn").split())


def faits_presents(texte: str, faits: list[list[str]]) -> bool:
    """Vrai si chaque groupe de ``faits`` a au moins une variante dans ``texte``.

    Les numéros de citation entre crochets sont ignorés. La comparaison se fait sur des mots
    entiers, sans casse ni accents. Contrôle grossier : il ne détecte ni les inventions ni les
    négations. Lève ``ValueError`` si ``faits`` est vide.
    """
    if not faits:
        raise ValueError("Aucun fait attendu : la réponse n'est pas évaluable.")
    propre = _normaliser(re.sub(r"\[[\d\s,;]+\]", " ", texte))
    return all(
        any(
            re.search(rf"(?<!\w){re.escape(_normaliser(variante))}(?!\w)", propre)
            for variante in groupe
        )
        for groupe in faits
    )
