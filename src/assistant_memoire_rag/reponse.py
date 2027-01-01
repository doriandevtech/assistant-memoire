"""Réponse citée à partir des passages trouvés, avec refus hors corpus.

Fonctions pures : la question et les passages entrent, la réponse sort. L'appel réseau est
derrière le protocole ``ClientGeneration`` : la logique est testée avec un faux client, et
l'implémentation HTTP est dans ``generation.py``.

Trois garde-fous : un seuil plancher et une correspondance de mots, qui évitent d'appeler le
modèle, puis une vérification des numéros cités après génération. Une réponse sans citation
valide n'est jamais rendue.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

from assistant_memoire_rag.lexique import aucun_mot_commun
from assistant_memoire_rag.recherche import Resultat

# Plancher de sécurité, pas un critère de refus. Mesuré avec intfloat/multilingual-e5-small :
# les questions du corpus ont un meilleur score entre 0,816 et 0,905 ; neuf questions hors
# corpus entre 0,758 et 0,815. Un seuil à 0,80 laisse donc passer des questions hors corpus
# jusqu'au modèle : le refus repose sur la réponse de Claude, puis sur le contrôle des citations.
SEUIL_MINIMUM = 0.80
REFUS = "Je ne trouve pas cette information dans le corpus."

SYSTEME = f"""Tu réponds à une question à partir des passages numérotés fournis.

Règles :
- Chaque affirmation s'appuie sur un passage. Cite son numéro entre crochets, par exemple [2].
- Utilise uniquement les passages fournis. N'invente aucun fait, aucun chiffre, aucun nom.
- Si les passages ne contiennent pas la réponse, réponds exactement : « {REFUS} »
- Réponds en français, de façon directe et brève.

Exemple de forme attendue, sans rapport avec les passages : « La salle est réservée le mardi [2]. »
Termine toujours chaque phrase de ta réponse par le numéro du passage utilisé."""

# Un numéro ([2]) ou plusieurs dans les mêmes crochets ([1, 3] ou [1;3]).
_CITATION = re.compile(r"\[(\s*\d+(?:\s*[,;]\s*\d+)*\s*)\]")


class ClientGeneration(Protocol):
    """Ce qu'il faut pour générer : un système, un message, un texte en retour."""

    def generer(self, systeme: str, message: str) -> str: ...


class ReponseNonVerifiee(Exception):
    """Le modèle a répondu sans citation valide : la réponse n'est pas rendue."""


@dataclass(frozen=True)
class Reponse:
    texte: str
    # Passages cités, dans l'ordre de première citation. Vide si le corpus ne répond pas.
    sources: list[Resultat]
    hors_corpus: bool


def construire_message(question: str, resultats: list[Resultat]) -> str:
    """Passages numérotés à partir de 1, puis la question. Le numéro est celui du rang."""
    blocs = []
    for rang, resultat in enumerate(resultats, start=1):
        p = resultat.passage
        titre = p.section or p.titre_document
        blocs.append(f"[{rang}] {p.fichier}, {titre}\n{p.texte.strip()}")
    passages = "\n\n".join(blocs)
    return f"Passages :\n\n{passages}\n\nQuestion : {question}"


def numeros_cites(texte: str) -> list[int]:
    """Numéros entre crochets, sans doublon, dans l'ordre d'apparition."""
    vus: list[int] = []
    for correspondance in _CITATION.finditer(texte):
        for numero in map(int, re.findall(r"\d+", correspondance.group(1))):
            if numero not in vus:
                vus.append(numero)
    return vus


def refus_avant_appel(
    question: str, resultats: list[Resultat], seuil: float = SEUIL_MINIMUM
) -> str | None:
    """Motif de refus sans appeler le modèle, ou None si la question doit lui être envoyée.

    ``"score"`` : aucun passage, ou meilleur score sous ``seuil``. ``"mots"`` : aucun mot utile
    en commun avec le meilleur passage. Le score est contrôlé en premier.
    """
    if not resultats or resultats[0].score < seuil:
        return "score"
    if aucun_mot_commun(question, resultats[0].passage.texte):
        return "mots"
    return None


def repondre(
    question: str,
    resultats: list[Resultat],
    fabrique_client: Callable[[], ClientGeneration],
    seuil: float = SEUIL_MINIMUM,
) -> Reponse:
    """Répond à la question à partir des passages, ou refuse.

    Refuse sans appeler le modèle si le meilleur score est sous ``seuil``, ou si la question
    n'a aucun mot utile en commun avec le meilleur passage. Le client n'est créé qu'après ces
    deux contrôles.

    Lève ``ReponseNonVerifiee`` si le texte généré ne cite pas de passage valide, ou cite un numéro
    qui n'existe pas.
    """
    if refus_avant_appel(question, resultats, seuil):
        return Reponse(texte=REFUS, sources=[], hors_corpus=True)

    client = fabrique_client()
    texte = client.generer(SYSTEME, construire_message(question, resultats)).strip()
    if REFUS in texte:
        return Reponse(texte=REFUS, sources=[], hors_corpus=True)

    numeros = numeros_cites(texte)
    if not numeros:
        raise ReponseNonVerifiee("La réponse ne cite aucun passage.")
    if any(n < 1 or n > len(resultats) for n in numeros):
        raise ReponseNonVerifiee("La réponse cite un passage qui n'existe pas.")

    return Reponse(
        texte=texte,
        sources=[resultats[n - 1] for n in numeros],
        hors_corpus=False,
    )
