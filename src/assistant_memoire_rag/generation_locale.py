"""Génération avec un modèle local, sans API ni clé.

Modèle ``Qwen/Qwen3-1.7B`` (Apache 2.0, environ 4,1 Go), téléchargé au premier usage puis lu
depuis le cache. La révision est épinglée. ``torch`` et ``transformers`` sont installés avec
``sentence-transformers``.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

from assistant_memoire_rag.generation import ErreurApi

MODELE_LOCAL = "Qwen/Qwen3-1.7B"
REVISION = "70d244cc86ccca08cf5af4e1e306ecf908b1ad5e"
MAX_TOKENS_LOCAL = 400

_REFLEXION = re.compile(r"<think>.*?</think>", re.DOTALL)


class ErreurGeneration(ErreurApi):
    """Le modèle local n'a pas produit de réponse utilisable."""


def nettoyer(texte: str) -> str:
    """Retire les blocs de réflexion et les espaces en trop.

    Lève ``ErreurGeneration`` s'il ne reste rien, ou si une réflexion n'est pas terminée.
    """
    propre = _REFLEXION.sub("", texte).strip()
    if not propre or "<think>" in propre:
        raise ErreurGeneration("Le modèle local n'a produit aucune réponse.")
    return propre


def _charger() -> tuple[Any, Any]:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    appareil = "mps" if torch.backends.mps.is_available() else "cpu"
    decoupeur = AutoTokenizer.from_pretrained(MODELE_LOCAL, revision=REVISION)
    modele = AutoModelForCausalLM.from_pretrained(MODELE_LOCAL, revision=REVISION, dtype="auto")
    return decoupeur, modele.to(appareil).eval()


class ClientLocal:
    """Implémente ``ClientGeneration`` avec un modèle chargé sur la machine."""

    def __init__(self, chargeur: Callable[[], tuple[Any, Any]] = _charger) -> None:
        self._decoupeur, self._modele = chargeur()

    def generer(self, systeme: str, message: str) -> str:
        entrees = self._decoupeur.apply_chat_template(
            [{"role": "system", "content": systeme}, {"role": "user", "content": message}],
            add_generation_prompt=True,
            enable_thinking=False,
            return_tensors="pt",
            return_dict=True,
        ).to(self._modele.device)
        # Sans tirage aléatoire : la même question donne la même réponse.
        sortie = self._modele.generate(**entrees, max_new_tokens=MAX_TOKENS_LOCAL, do_sample=False)
        nouveaux = sortie[0][len(entrees["input_ids"][0]) :]
        if len(nouveaux) >= MAX_TOKENS_LOCAL:
            raise ErreurGeneration("La réponse a été coupée par la limite de tokens.")
        return nettoyer(self._decoupeur.decode(nouveaux, skip_special_tokens=True))
