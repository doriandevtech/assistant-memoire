"""Interface en ligne de commande : ``indexer``, ``chercher`` et ``repondre``.

Seule couche qui écrit sur stdout et stderr. Pas de logique métier ici.
"""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Callable
from pathlib import Path

from assistant_memoire_rag.corpus import charger_corpus
from assistant_memoire_rag.embeddings import Encodeur, EncodeurE5, texte_a_indexer
from assistant_memoire_rag.generation import ClientClaude, ErreurApi
from assistant_memoire_rag.generation_locale import ClientLocal
from assistant_memoire_rag.index import Index, IndexAbsent, charger, empreinte_corpus, sauvegarder
from assistant_memoire_rag.recherche import Resultat, top_k
from assistant_memoire_rag.reponse import ClientGeneration, ReponseNonVerifiee, repondre

EXTRAIT_MAX = 160
AVERTISSEMENT_LOCAL = "À vérifier dans les sources citées."


def main(
    argv: list[str] | None = None,
    fabrique_encodeur: Callable[[], Encodeur] | None = None,
    fabrique_client: Callable[[], ClientGeneration] | None = None,
) -> int:
    """Point d'entrée. Les fabriques remplacent le modèle et l'API dans les tests.

    Codes de sortie : 0 succès, 1 erreur de données, d'index ou d'API, 2 erreur d'argument.
    """
    parseur = argparse.ArgumentParser(
        prog="assistant-memoire-rag",
        description="Assistant RAG sur des documents de projet, avec les passages cités.",
    )
    parseur.add_argument(
        "--corpus", type=Path, default=Path("corpus"), help="dossier des documents Markdown"
    )
    parseur.add_argument(
        "--index", type=Path, default=Path("index"), help="dossier de l'index sur disque"
    )
    sous = parseur.add_subparsers(dest="commande", required=True)
    sous.add_parser("indexer", help="découpe le corpus et construit l'index")
    recherche = sous.add_parser("chercher", help="cherche les passages les plus proches")
    recherche.add_argument("question", help="la question, entre guillemets")
    recherche.add_argument("-k", type=int, default=5, help="nombre de résultats (défaut : 5)")
    rep = sous.add_parser(
        "repondre", help="répond à la question à partir des passages, avec citations"
    )
    rep.add_argument("question", help="la question, entre guillemets")
    rep.add_argument("-k", type=int, default=5, help="nombre de passages (défaut : 5)")
    rep.add_argument(
        "--local", action="store_true", help="rédige avec un modèle sur la machine, sans API"
    )

    args = parseur.parse_args(argv)
    fabrique = fabrique_encodeur or EncodeurE5
    try:
        if args.commande == "indexer":
            return _indexer(args.corpus, args.index, fabrique)
        if args.commande == "repondre":
            defaut = ClientLocal if args.local else _client_depuis_environnement
            client = fabrique_client or defaut
            return _repondre(
                args.corpus, args.index, args.question, args.k, fabrique, client, args.local
            )
        return _chercher(args.corpus, args.index, args.question, args.k, fabrique)
    except (IndexAbsent, ValueError, OSError, ErreurApi, ReponseNonVerifiee) as erreur:
        print(f"Erreur : {erreur}", file=sys.stderr)
        return 1


def _indexer(corpus: Path, index: Path, fabrique: Callable[[], Encodeur]) -> int:
    passages = charger_corpus(corpus)
    if not passages:
        raise ValueError(f"Aucun passage trouvé dans « {corpus} ».")

    encodeur = fabrique()
    vecteurs = encodeur.encoder_passages([texte_a_indexer(p) for p in passages])
    sauvegarder(
        Index(
            passages=passages,
            vecteurs=vecteurs,
            modele=encodeur.modele,
            revision=encodeur.revision,
            empreinte=empreinte_corpus(passages),
        ),
        index,
    )
    print(f"{len(passages)} passages indexés dans « {index} ».")
    return 0


def _trouver_passages(
    corpus: Path, index: Path, question: str, k: int, fabrique: Callable[[], Encodeur]
) -> list[Resultat]:
    """Charge l'index, vérifie sa cohérence, et renvoie les ``k`` passages les plus proches."""
    if k < 1:
        raise ValueError("-k doit être supérieur à 0.")
    donnees = charger(index)
    if empreinte_corpus(charger_corpus(corpus)) != donnees.empreinte:
        print(
            "Attention : l'index ne correspond plus au corpus. Relancez la commande indexer.",
            file=sys.stderr,
        )

    encodeur = fabrique()
    if (encodeur.modele, encodeur.revision) != (donnees.modele, donnees.revision):
        raise ValueError("L'index a été construit avec un autre modèle. Relancez indexer.")

    return top_k(encodeur.encoder_requete(question), donnees.vecteurs, donnees.passages, k)


def _chercher(
    corpus: Path, index: Path, question: str, k: int, fabrique: Callable[[], Encodeur]
) -> int:
    resultats = _trouver_passages(corpus, index, question, k, fabrique)
    if not resultats:
        print("Aucun passage dans l'index.")
        return 0
    for rang, resultat in enumerate(resultats, start=1):
        p = resultat.passage
        titre = p.section or p.titre_document
        extrait = " ".join(p.texte.split())[:EXTRAIT_MAX]
        print(f"{rang}. [{resultat.score:.3f}] {p.identifiant} : {titre}")
        print(f"   {extrait}")
    return 0


def _client_depuis_environnement() -> ClientGeneration:
    cle = os.environ.get("ANTHROPIC_API_KEY", "")
    if not cle:
        raise ValueError(
            "Clé absente : définissez la variable ANTHROPIC_API_KEY pour utiliser repondre."
        )
    return ClientClaude(cle)


def _repondre(
    corpus: Path,
    index: Path,
    question: str,
    k: int,
    fabrique: Callable[[], Encodeur],
    fabrique_client: Callable[[], ClientGeneration],
    local: bool = False,
) -> int:
    resultats = _trouver_passages(corpus, index, question, k, fabrique)
    reponse = repondre(question, resultats, fabrique_client)
    print(reponse.texte)
    if reponse.sources:
        print()
        print("Sources :")
        for resultat in reponse.sources:
            rang = resultats.index(resultat) + 1
            p = resultat.passage
            print(f"[{rang}] {p.identifiant} : {p.section or p.titre_document}")
        if local:
            print()
            print(AVERTISSEMENT_LOCAL)
    return 0
