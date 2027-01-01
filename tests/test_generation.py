import json
import urllib.error

import pytest

from assistant_memoire_rag import generation
from assistant_memoire_rag.generation import ClientClaude, ErreurApi, extraire_texte


class FausseReponse:
    """Imite la réponse de urlopen : lue avec json.load, utilisable en ``with``."""

    def __init__(self, donnees: dict) -> None:
        self._octets = json.dumps(donnees).encode("utf-8")

    def read(self) -> bytes:
        return self._octets

    def __enter__(self):
        return self

    def __exit__(self, *exc) -> bool:
        return False


def _remplacer_urlopen(monkeypatch, reponse=None, erreur=None):
    captures: dict = {}

    def faux_urlopen(requete, timeout):
        captures["requete"] = requete
        captures["timeout"] = timeout
        if erreur is not None:
            raise erreur
        return reponse

    monkeypatch.setattr(generation.urllib.request, "urlopen", faux_urlopen)
    return captures


def test_extraire_texte_ignore_les_blocs_de_reflexion():
    donnees = {
        "stop_reason": "end_turn",
        "content": [
            {"type": "thinking", "thinking": "réflexion interne"},
            {"type": "text", "text": "Première partie. "},
            {"type": "text", "text": "Seconde partie [1]."},
        ],
    }

    assert extraire_texte(donnees) == "Première partie. Seconde partie [1]."


def test_extraire_texte_refuse_une_reponse_coupee():
    donnees = {"stop_reason": "max_tokens", "content": [{"type": "text", "text": "Début"}]}

    with pytest.raises(ErreurApi, match="coupée"):
        extraire_texte(donnees)


def test_extraire_texte_refuse_une_reponse_sans_texte():
    donnees = {"stop_reason": "end_turn", "content": [{"type": "thinking", "thinking": "x"}]}

    with pytest.raises(ErreurApi, match="aucun texte"):
        extraire_texte(donnees)


def test_cle_vide_est_refusee():
    with pytest.raises(ValueError):
        ClientClaude("")


def test_generer_envoie_la_cle_la_version_et_le_modele(monkeypatch):
    reponse = FausseReponse(
        {"stop_reason": "end_turn", "content": [{"type": "text", "text": "ok"}]}
    )
    captures = _remplacer_urlopen(monkeypatch, reponse=reponse)

    texte = ClientClaude("cle-de-test").generer("système", "message")

    requete = captures["requete"]
    corps = json.loads(requete.data.decode("utf-8"))
    assert texte == "ok"
    assert requete.get_method() == "POST"
    assert requete.full_url == generation.URL_MESSAGES
    assert requete.get_header("X-api-key") == "cle-de-test"
    assert requete.get_header("Anthropic-version") == generation.VERSION_API
    assert corps["model"] == "claude-sonnet-5-6"
    assert corps["system"] == "système"
    assert corps["messages"] == [{"role": "user", "content": "message"}]
    assert captures["timeout"] == generation.DELAI_SECONDES


def test_erreur_http_ne_revele_pas_la_cle(monkeypatch):
    erreur = urllib.error.HTTPError(generation.URL_MESSAGES, 401, "Unauthorized", {}, None)
    _remplacer_urlopen(monkeypatch, erreur=erreur)

    with pytest.raises(ErreurApi, match="401") as info:
        ClientClaude("cle-secrete-123").generer("s", "m")

    assert "cle-secrete-123" not in str(info.value)


def test_erreur_reseau_est_convertie_en_erreur_api(monkeypatch):
    _remplacer_urlopen(monkeypatch, erreur=urllib.error.URLError("pas de réseau"))

    with pytest.raises(ErreurApi, match="injoignable"):
        ClientClaude("cle").generer("s", "m")
