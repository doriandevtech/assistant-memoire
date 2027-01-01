# CLAUDE.md : assistant-memoire-projet

Niveau 3 de l'auto-formation IA. Assistant documentaire local (RAG) en Python : il répond à des questions sur des documents de projet et cite ses sources.

## Règles

- Écrire en français, ton direct, sans tirets cadratins.
- Proposer un plan court et attendre la validation avant de coder une étape.
- Ne pas committer ni ajouter de dépendance sans demande explicite.
- Corpus fictif uniquement.
- Tout calcul et tout découpage a un test.
- Skills obligatoires, imposés par `.claude/hooks/exiger_skills.py` : `commit-message` avant chaque commit (y compris merge, revert et cherry-pick), `pr-prepare` avant chaque PR, `pr-review` avant chaque fusion de PR. Claude les lance de lui-même, sans attendre qu'on le demande, et relance `pr-review` si un commit est ajouté après la revue.
- Dès qu'une PR est fusionnée, supprimer sa branche dans la foulée, en local et sur GitHub, sans attendre qu'on le demande (ex. `gh pr merge <numéro> --merge --delete-branch`). Ne supprimer que la branche de cette PR. Le hook refuse une fusion sans `--delete-branch`.

## Décisions de cadrage

- Python 3.12, `pyproject.toml`, `ruff`, `pytest`.
- Embeddings locaux (sentence-transformers, modèle multilingue).
- Index stocké sur disque (numpy, fichiers dans `index/`, ignoré par git).
- Formats : Markdown uniquement pour la v1. PDF et DOCX dans les issues.
- Interface : ligne de commande. Serveur MCP dans les issues.
- Génération : API Claude, `claude-sonnet-5-6`, appelée en bibliothèque standard (pas de SDK, aucune dépendance ajoutée).
- Génération locale gratuite (`repondre --local`) : `Qwen/Qwen3-1.7B`, réponses à vérifier.
- Aucun coût : pas de clé `ANTHROPIC_API_KEY` définie, aucun appel réel à l'API. Tests avec un faux client uniquement. Ne proposer aucune action payante sans le dire.
- Refus hors corpus avant appel : score sous 0,80, ou aucun mot utile en commun avec le meilleur passage. Ne pas recaler le seuil sur quelques exemples : mesurer à l'étape 5.

## Avancement

- [x] Étape 1 : corpus fictif (13 documents Markdown, projet Orion, environ 2 500 mots)
- [x] Étape 2 : découpage en passages avec métadonnées (62 passages sur le corpus)
- [x] Étape 3 : index d'embeddings et recherche top-k (modèle e5 local, 17 questions : 88 % au premier rang, 94 % à 3, 100 % à 5 ; PR 6 fusionnée le 30/12/2026)
- [x] Étape 4 : réponse avec citations, refus hors corpus (PR 9 ; validée par Dorian le 31/12/2026 sur les réponses du modèle local, PR 15. Note : l'API Claude n'a jamais été essayée ; le modèle local fait des erreurs, 12/22 justes et bien sourcées)
- [ ] Étape 5 : évaluation (partie gratuite faite, PR 14 : 38 questions, dont 30 sur le projet et 8 sans rapport ; document attendu à 5 : 22/22 ; 7 des 8 questions sans réponse proches du projet passent les contrôles avant appel. Réponses rédigées mesurées avec le modèle local seulement, issue #8 : 12/22 justes et bien sourcées à la relecture. API Claude non mesurée)
- [x] Étape 6 : README avec sorties réelles et bilan (`BILAN.md`), validés par Dorian le 01/01/2027 (PR 16)

## Hooks

- Ils tournent avec le `python3` du système (3.9 ici), pas celui de `venv` : garder `from __future__ import annotations` et laisser `tests/test_hook_skills.py` les lancer avec `python3`.
- Ne jamais committer sur `main` : créer d'abord une branche.
