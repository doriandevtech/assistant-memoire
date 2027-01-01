"""Correspondance de mots entre la question et un passage. Fonctions pures, sans dépendance.

Second contrôle contre le hors corpus : le score d'embedding ne sépare pas les deux cas
(voir ``reponse.py``), mais une question qui ne partage aucun mot utile avec le meilleur passage
est très probablement hors sujet. Les mots sont comparés sur leurs cinq premières lettres, sans
accents, pour absorber les pluriels et les conjugaisons.
"""

from __future__ import annotations

import re
import unicodedata

RADICAL = 5
LONGUEUR_MINI = 3

MOTS_VIDES = frozenset(
    """
    a au aux avec ce ces cet cette dans de des du d donc elle elles en entre est et
    ete etre fait faire il ils la le les leur leurs mais ne ni non ou par
    pas pour plus qu quand que quel quelle quelles quels quoi qui sans se ses son sa sont
    sur un une vers combien comment pourquoi
    """.split()
)


def _sans_accents(texte: str) -> str:
    decompose = unicodedata.normalize("NFD", texte.lower())
    return "".join(c for c in decompose if unicodedata.category(c) != "Mn")


def mots_utiles(texte: str) -> set[str]:
    """Radicaux des mots significatifs : sans mots vides, sans mots trop courts."""
    radicaux = set()
    for mot in re.findall(r"[a-z0-9]+", _sans_accents(texte)):
        if len(mot) >= LONGUEUR_MINI and mot not in MOTS_VIDES:
            radicaux.add(mot[:RADICAL])
    return radicaux


def aucun_mot_commun(question: str, texte: str) -> bool:
    """Vrai si la question n'a aucun mot utile en commun avec le texte.

    Une question sans mot utile (ex. « Quoi ? ») renvoie faux : on ne peut pas la juger
    sur les mots, donc on laisse le modèle décider.
    """
    attendus = mots_utiles(question)
    if not attendus:
        return False
    return attendus.isdisjoint(mots_utiles(texte))
