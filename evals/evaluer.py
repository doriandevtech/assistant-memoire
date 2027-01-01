"""Mesure la recherche et le refus avant appel, avec le vrai modèle d'embeddings.

Aucun modèle de génération n'est appelé : l'évaluation est gratuite. Elle ne dit donc rien
de la justesse des réponses rédigées ni des citations.

Trois catégories de questions dans ``questions.json`` :
  - ``corpus`` : la réponse est dans le corpus, un document attendu est indiqué ;
  - ``sans_reponse`` : proche du projet, mais le corpus ne répond pas ;
  - ``sans_rapport`` : sans lien avec le projet.

Usage, depuis la racine du projet, après ``assistant-memoire-rag indexer`` :
    ./venv/bin/python evals/evaluer.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from assistant_memoire_rag.embeddings import EncodeurE5
from assistant_memoire_rag.evaluation import atteint_seuil, compter_refus, document_trouve, taux
from assistant_memoire_rag.index import charger
from assistant_memoire_rag.recherche import top_k
from assistant_memoire_rag.reponse import SEUIL_MINIMUM, refus_avant_appel

RACINE = Path(__file__).resolve().parents[1]
# Part minimale des questions du corpus dont le document attendu est dans les 5 premiers.
OBJECTIF_RECHERCHE = 0.80
KS = (1, 3, 5)
CATEGORIES = {
    "corpus": "Réponse dans le corpus",
    "sans_reponse": "Sans réponse, proches du projet",
    "sans_rapport": "Sans rapport avec le projet",
}


def main() -> int:
    index = charger(RACINE / "index")
    questions = json.loads((RACINE / "evals" / "questions.json").read_text("utf-8"))
    encodeur = EncodeurE5()
    if (encodeur.modele, encodeur.revision) != (index.modele, index.revision):
        print("L'index ne correspond pas au modèle courant. Relancez indexer.", file=sys.stderr)
        return 1

    mesures = []
    for item in questions:
        resultats = top_k(
            encodeur.encoder_requete(item["question"]), index.vecteurs, index.passages, max(KS)
        )
        motif = refus_avant_appel(item["question"], resultats)
        mesures.append((item, resultats, motif))

    du_corpus = [m for m in mesures if m[0]["categorie"] == "corpus"]
    total = len(du_corpus)
    reussites = {}
    print(f"Recherche ({total} questions du corpus)")
    for k in KS:
        trouves = [
            document_trouve([r.passage.fichier for r in res], item["documents"], k)
            for item, res, _ in du_corpus
        ]
        reussites[k] = sum(trouves)
        print(
            f"  document attendu dans les {k} premiers : {reussites[k]}/{total} "
            f"({taux(reussites[k], total):.0%})"
        )
    for item, res, _ in du_corpus:
        if not document_trouve([r.passage.fichier for r in res], item["documents"], max(KS)):
            print(f"  absent des {max(KS)} premiers : {item['question']}")

    print(f"\nRefus avant appel (seuil {SEUIL_MINIMUM:.2f})")
    for categorie, libelle in CATEGORIES.items():
        groupe = [m for m in mesures if m[0]["categorie"] == categorie]
        comptes = compter_refus([motif for _, _, motif in groupe])
        scores = [float(res[0].score) for _, res, _ in groupe]
        print(
            f"  {libelle} ({len(groupe)}), meilleur score de {min(scores):.3f} à {max(scores):.3f}"
        )
        print(
            f"    refusées par le score : {comptes['score']}, par les mots : "
            f"{comptes['mots']}, envoyées au modèle : {comptes['envoyees']}"
        )

    print("\nDétail des questions sans réponse ou sans rapport")
    for item, res, motif in mesures:
        if item["categorie"] != "corpus":
            issue = f"refus ({motif})" if motif else "envoyée au modèle"
            print(f"  {res[0].score:.3f}  {issue:<18} {item['question']}")

    a_tort = [item["question"] for item, _, motif in du_corpus if motif]
    print("\nQuestions du corpus refusées à tort :")
    for question in a_tort or ["(aucune)"]:
        print(f"  - {question}")

    recherche_ok = atteint_seuil(reussites[max(KS)], total, OBJECTIF_RECHERCHE)
    print(
        f"\nCritère recherche (au moins {OBJECTIF_RECHERCHE:.0%} à {max(KS)}) : "
        f"{'atteint' if recherche_ok else 'non atteint'}"
    )
    print(f"Critère aucun refus à tort : {'atteint' if not a_tort else 'non atteint'}")
    return 0 if recherche_ok and not a_tort else 1


if __name__ == "__main__":
    sys.exit(main())
