import pytest

from assistant_memoire_rag.generation_locale import (
    MAX_TOKENS_LOCAL,
    ClientLocal,
    ErreurGeneration,
    nettoyer,
)


class Entrees(dict):
    def to(self, appareil):
        return self


class FauxDecoupeur:
    def __init__(self, texte):
        self.texte = texte
        self.decodes = None

    def apply_chat_template(self, messages, **options):
        self.messages, self.options = messages, options
        return Entrees(input_ids=[[1, 2, 3]])

    def decode(self, jetons, **options):
        self.decodes = list(jetons)
        return self.texte


class FauxModele:
    device = "cpu"

    def __init__(self, nouveaux):
        self.nouveaux = nouveaux

    def generate(self, **arguments):
        self.arguments = arguments
        return [[1, 2, 3, *self.nouveaux]]


def _client(texte, nouveaux=(7, 8)):
    decoupeur, modele = FauxDecoupeur(texte), FauxModele(list(nouveaux))
    return ClientLocal(lambda: (decoupeur, modele)), decoupeur, modele


def test_generer_ne_decode_que_les_nouveaux_jetons():
    client, decoupeur, modele = _client(" Réponse [1]. ")
    assert client.generer("système", "question") == "Réponse [1]."
    assert decoupeur.decodes == [7, 8]
    assert [m["content"] for m in decoupeur.messages] == ["système", "question"]
    assert decoupeur.options["enable_thinking"] is False
    assert modele.arguments["do_sample"] is False


def test_reponse_coupee_leve_une_erreur():
    client, _, _ = _client("début", nouveaux=[7] * MAX_TOKENS_LOCAL)
    with pytest.raises(ErreurGeneration):
        client.generer("s", "q")


def test_nettoyer_retire_la_reflexion():
    assert nettoyer("<think>\n\n</think>\n\nOui [1].") == "Oui [1]."


@pytest.mark.parametrize("texte", ["", "  ", "<think>sans fin", "<think>a</think>"])
def test_nettoyer_refuse_un_texte_inutilisable(texte):
    with pytest.raises(ErreurGeneration):
        nettoyer(texte)
