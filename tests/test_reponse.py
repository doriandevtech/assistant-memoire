import pytest

from assistant_memoire_rag.decoupage import Passage
from assistant_memoire_rag.recherche import Resultat
from assistant_memoire_rag.reponse import (
    REFUS,
    SEUIL_MINIMUM,
    ReponseNonVerifiee,
    construire_message,
    numeros_cites,
    refus_avant_appel,
    repondre,
)


def _resultats(scores: list[float]) -> list[Resultat]:
    return [
        Resultat(
            passage=Passage(
                identifiant=f"doc{i + 1}.md#1",
                fichier=f"doc{i + 1}.md",
                titre_document=f"Doc {i + 1}",
                section=f"Section {i + 1}",
                numero=1,
                texte=f"Texte du passage {i + 1}.",
            ),
            score=s,
        )
        for i, s in enumerate(scores)
    ]


class FauxClient:
    def __init__(self, texte: str) -> None:
        self.texte = texte
        self.messages: list[tuple[str, str]] = []

    def generer(self, systeme: str, message: str) -> str:
        self.messages.append((systeme, message))
        return self.texte


def _fabrique(client):
    return lambda: client


def _fabrique_interdite():
    def interdit():
        raise AssertionError("le client ne doit pas être appelé")

    return interdit


def test_score_sous_le_seuil_refuse_sans_appeler_le_modele():
    reponse = repondre("Quel est le passage ?", _resultats([0.5, 0.4]), _fabrique_interdite())

    assert reponse.hors_corpus is True
    assert reponse.texte == REFUS
    assert reponse.sources == []


def test_aucun_passage_refuse_sans_appeler_le_modele():
    reponse = repondre("Quel est le passage ?", [], _fabrique_interdite())

    assert reponse.hors_corpus is True
    assert reponse.texte == REFUS


def test_score_egal_au_seuil_appelle_le_modele():
    client = FauxClient("Réponse [1].")

    reponse = repondre("Quel est le passage ?", _resultats([SEUIL_MINIMUM]), _fabrique(client))

    assert reponse.hors_corpus is False
    assert len(client.messages) == 1


def test_citation_valide_renvoie_la_source_correspondante():
    client = FauxClient("  Le délai est de 3 semaines [2].  ")

    reponse = repondre("Quel est le passage ?", _resultats([0.9, 0.85, 0.8]), _fabrique(client))

    assert reponse.texte == "Le délai est de 3 semaines [2]."
    assert reponse.hors_corpus is False
    assert [r.passage.fichier for r in reponse.sources] == ["doc2.md"]


def test_sources_dans_l_ordre_de_premiere_citation_sans_doublon():
    client = FauxClient("D'abord [2], puis [1], encore [2].")

    reponse = repondre("Quel est le passage ?", _resultats([0.9, 0.85]), _fabrique(client))

    assert [r.passage.fichier for r in reponse.sources] == ["doc2.md", "doc1.md"]


def test_reponse_sans_citation_leve_une_erreur():
    with pytest.raises(ReponseNonVerifiee):
        repondre(
            "Quel est le passage ?",
            _resultats([0.9]),
            _fabrique(FauxClient("Une réponse sans source.")),
        )


@pytest.mark.parametrize("texte", ["Réponse [3].", "Réponse [0].", "Réponse [1] et [9]."])
def test_citation_hors_plage_leve_une_erreur(texte):
    with pytest.raises(ReponseNonVerifiee):
        repondre("Quel est le passage ?", _resultats([0.9, 0.85]), _fabrique(FauxClient(texte)))


def test_refus_formule_par_le_modele_est_reconnu():
    client = FauxClient(f"{REFUS}")

    reponse = repondre("Quel est le passage ?", _resultats([0.9]), _fabrique(client))

    assert reponse.hors_corpus is True
    assert reponse.sources == []


def test_message_numerote_les_passages_et_contient_la_question():
    message = construire_message("Quel est le budget ?", _resultats([0.9, 0.8]))

    assert "[1] doc1.md, Section 1\nTexte du passage 1." in message
    assert "[2] doc2.md, Section 2\nTexte du passage 2." in message
    assert message.endswith("Question : Quel est le budget ?")


def test_message_utilise_le_titre_si_pas_de_section():
    sans_section = Resultat(
        passage=Passage(
            identifiant="doc1.md#1",
            fichier="doc1.md",
            titre_document="Titre du document",
            section=None,
            numero=1,
            texte="Corps.",
        ),
        score=0.9,
    )

    assert "[1] doc1.md, Titre du document" in construire_message("q", [sans_section])


@pytest.mark.parametrize(
    ("texte", "attendu"),
    [
        ("Rien ici.", []),
        ("[2] puis [1]", [2, 1]),
        ("[1][1][3]", [1, 3]),
        ("[a] et [x]", []),
        ("[0]", [0]),
    ],
)
def test_numeros_cites(texte, attendu):
    assert numeros_cites(texte) == attendu


def test_le_seuil_est_passe_en_argument_et_respecte():
    client = FauxClient("Réponse [1].")

    reponse = repondre("Quel est le passage ?", _resultats([0.6]), _fabrique(client), seuil=0.5)

    assert reponse.hors_corpus is False


def test_question_sans_mot_commun_refuse_sans_appeler_le_modele():
    resultats = _resultats([0.95])  # texte : « Texte du passage 1. »
    reponse = repondre(
        "Quelle est la recette de la tarte aux pommes ?",
        resultats,
        _fabrique_interdite(),
    )

    assert reponse.hors_corpus is True
    assert reponse.texte == REFUS


def test_question_avec_un_mot_commun_appelle_le_modele():
    client = FauxClient("Réponse [1].")

    reponse = repondre("Quel est le passage 1 ?", _resultats([0.95]), _fabrique(client))

    assert reponse.hors_corpus is False
    assert len(client.messages) == 1


@pytest.mark.parametrize(
    ("texte", "attendu"),
    [("[1, 3]", [1, 3]), ("[2;1]", [2, 1]), ("[ 1 , 2 ] puis [2]", [1, 2])],
)
def test_numeros_cites_groupes(texte, attendu):
    assert numeros_cites(texte) == attendu


def test_numero_hors_plage_dans_une_citation_groupee_leve_une_erreur():
    client = FauxClient("Réponse [1, 7].")

    with pytest.raises(ReponseNonVerifiee):
        repondre("Quel est le passage ?", _resultats([0.9, 0.85]), _fabrique(client))


def test_refus_avant_appel_sans_passage_ou_score_bas():
    assert refus_avant_appel("Quoi ?", []) == "score"
    assert refus_avant_appel("Quoi ?", _resultats([0.79])) == "score"


def test_refus_avant_appel_sans_mot_commun():
    assert refus_avant_appel("Tarte aux pommes ?", _resultats([0.90])) == "mots"


def test_refus_avant_appel_laisse_passer_a_la_borne():
    # Question sans mot utile : seul le score décide.
    assert refus_avant_appel("Quoi ?", _resultats([0.80])) is None
