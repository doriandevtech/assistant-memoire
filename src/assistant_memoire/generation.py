"""Client de l'API Messages de Claude, en bibliothèque standard.

Pas de SDK : aucune dépendance ajoutée. La clé vient de la variable d'environnement
``ANTHROPIC_API_KEY`` et n'est jamais écrite dans le code, les messages d'erreur ou les logs.
Chaque appel est payant : il n'est déclenché que par la commande ``repondre``.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

URL_MESSAGES = "https://api.anthropic.com/v1/messages"
VERSION_API = "2026-10-21"
MODELE = "claude-sonnet-5-6"
MAX_TOKENS = 4096
DELAI_SECONDES = 60


class ErreurApi(Exception):
    """L'API n'a pas renvoyé de réponse utilisable."""


def extraire_texte(donnees: dict[str, Any]) -> str:
    """Concatène les blocs ``text`` de la réponse. Ignore les blocs de réflexion.

    Lève ``ErreurApi`` si la réponse a été coupée par la limite de tokens, ou si elle ne
    contient aucun texte.
    """
    if donnees.get("stop_reason") == "max_tokens":
        raise ErreurApi("La réponse a été coupée par la limite de tokens.")
    morceaux = [b.get("text", "") for b in donnees.get("content", []) if b.get("type") == "text"]
    texte = "".join(morceaux).strip()
    if not texte:
        raise ErreurApi("La réponse de l'API ne contient aucun texte.")
    return texte


class ClientClaude:
    """Implémente ``ClientGeneration`` avec l'API Messages."""

    def __init__(self, cle: str, modele: str = MODELE, url: str = URL_MESSAGES) -> None:
        if not cle:
            raise ValueError("La clé d'API est vide.")
        self._cle = cle
        self._modele = modele
        self._url = url

    def generer(self, systeme: str, message: str) -> str:
        corps = json.dumps(
            {
                "model": self._modele,
                "max_tokens": MAX_TOKENS,
                "system": systeme,
                "messages": [{"role": "user", "content": message}],
            }
        ).encode("utf-8")
        requete = urllib.request.Request(
            self._url,
            data=corps,
            method="POST",
            headers={
                "x-api-key": self._cle,
                "anthropic-version": VERSION_API,
                "content-type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(requete, timeout=DELAI_SECONDES) as reponse:
                donnees = json.load(reponse)
        except urllib.error.HTTPError as erreur:
            raise ErreurApi(f"L'API a répondu avec le code {erreur.code}.") from None
        except (urllib.error.URLError, TimeoutError):
            raise ErreurApi("L'API est injoignable ou n'a pas répondu à temps.") from None
        return extraire_texte(donnees)
