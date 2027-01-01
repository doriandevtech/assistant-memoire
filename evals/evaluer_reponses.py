"""Mesure les réponses rédigées par le modèle local. Gratuit, sans API.

Chaque question suit le même chemin que ``assistant-memoire-rag repondre --local``. Toutes les
réponses sont écrites dans ``evals/reponses_locales.md`` pour être relues.

Usage, depuis la racine du projet, après ``assistant-memoire-rag indexer`` :
    ./venv/bin/python evals/evaluer_reponses.py
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from assistant_memoire_rag.embeddings import EncodeurE5
from assistant_memoire_rag.evaluation import faits_presents, taux
from assistant_memoire_rag.generation import ErreurApi
from assistant_memoire_rag.generation_locale import MODELE_LOCAL, ClientLocal
from assistant_memoire_rag.index import charger
from assistant_memoire_rag.recherche import top_k
from assistant_memoire_rag.reponse import ReponseNonVerifiee, refus_avant_appel, repondre

RACINE = Path(__file__).resolve().parents[1]
# Critères fixés avant la première mesure.
OBJECTIF_FAITS = 0.70
OBJECTIF_REFUS = 5 / 7


class Temoin:
    """Garde le dernier texte brut du modèle, même si la réponse est ensuite rejetée."""

    def __init__(self, client: ClientLocal) -> None:
        self.client = client
        self.brut = ""

    def generer(self, systeme: str, message: str) -> str:
        self.brut = self.client.generer(systeme, message)
        return self.brut


def main() -> int:
    index = charger(RACINE / "index")
    questions = json.loads((RACINE / "evals" / "questions.json").read_text("utf-8"))
    encodeur = EncodeurE5()
    if (encodeur.modele, encodeur.revision) != (index.modele, index.revision):
        print("L'index ne correspond pas au modèle courant. Relancez indexer.", file=sys.stderr)
        return 1
    temoin = Temoin(ClientLocal())

    lignes = [f"# Réponses du modèle local `{MODELE_LOCAL}`", ""]
    bilan = []
    debut = time.monotonic()
    for item in questions:
        question = item["question"]
        resultats = top_k(encodeur.encoder_requete(question), index.vecteurs, index.passages, 5)
        avant = refus_avant_appel(question, resultats)
        temoin.brut = ""
        depart = time.monotonic()
        try:
            reponse = repondre(question, resultats, lambda: temoin)
            issue = "refus" if reponse.hors_corpus else "répondue"
            texte = reponse.texte
        except (ReponseNonVerifiee, ErreurApi) as erreur:
            issue, texte = "rejetée", f"{erreur} Texte du modèle : {temoin.brut or '(aucun)'}"
        juste = issue == "répondue" and bool(item.get("faits"))
        juste = juste and faits_presents(texte, item["faits"])
        bilan.append((item["categorie"], avant, issue, juste))
        mention = ""
        if item["categorie"] == "corpus":
            mention = ", faits présents" if juste else ", faits absents"
        lignes += [
            f"## {question}",
            "",
            f"{item['categorie']}, {issue}{' avant appel' if avant else ''}{mention}, "
            f"{time.monotonic() - depart:.0f} s",
            "",
            texte,
            "",
        ]
        print(f"{issue:<9} {'juste' if juste else '':<6} {question}", flush=True)

    du_corpus = [b for b in bilan if b[0] == "corpus"]
    justes = sum(b[3] for b in du_corpus)
    proches = [b for b in bilan if b[0] == "sans_reponse" and not b[1]]
    refus = sum(b[2] == "refus" for b in proches)
    resume = [
        f"Questions du corpus avec les faits attendus : {justes}/{len(du_corpus)} "
        f"({taux(justes, len(du_corpus)):.0%})",
        "Questions du corpus refusées : "
        f"{sum(b[2] == 'refus' for b in du_corpus)}, rejetées : "
        f"{sum(b[2] == 'rejetée' for b in du_corpus)}",
        f"Questions proches sans réponse atteignant le modèle : {len(proches)}, "
        f"refusées : {refus}, rejetées : {sum(b[2] == 'rejetée' for b in proches)}, "
        f"répondues : {sum(b[2] == 'répondue' for b in proches)}",
        f"Durée totale : {time.monotonic() - debut:.0f} s",
    ]
    (RACINE / "evals" / "reponses_locales.md").write_text(
        "\n".join(lignes[:2] + resume + [""] + lignes[2:]), "utf-8"
    )
    print("\n".join(resume))
    atteint = taux(justes, len(du_corpus)) >= OBJECTIF_FAITS
    atteint = atteint and bool(proches) and taux(refus, len(proches)) >= OBJECTIF_REFUS
    print(f"Critères : {'atteints' if atteint else 'non atteints'}")
    return 0 if atteint else 1


if __name__ == "__main__":
    sys.exit(main())
