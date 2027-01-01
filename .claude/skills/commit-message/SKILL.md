---
name: commit-message
description: Rédiger un message de commit pour assistant-memoire-projet, au format `type(périmètre): description` en français. À utiliser quand l'utilisateur demande un message de commit, ou avant de committer des modifications.
---

# Message de commit : assistant-memoire-projet

## Format de la première ligne

`type(périmètre): description`

- En français, à l'impératif, en minuscules, sans point final.
- 72 caractères maximum.
- Exemple : `feat(corpus): ajoute les comptes rendus de réunion fictifs`

## Types autorisés

- `feat` : nouvelle fonctionnalité visible (découpage, recherche, réponse, corpus)
- `fix` : correction d'un bug
- `test` : ajout ou modification de tests uniquement
- `refactor` : réorganisation sans changement de comportement
- `docs` : README, CLAUDE.md, commentaires
- `chore` : configuration, `.gitignore`, `pyproject.toml`, hooks, skills

## Périmètres

- `corpus` : documents fictifs de `corpus/`
- `decoupage` : découpage des documents en passages
- `index` : embeddings et stockage sur disque
- `recherche` : recherche des passages pertinents
- `reponse` : réponses avec citations
- `evals` : questions et réponses attendues
- `cli` : interface en ligne de commande
- `config` : `pyproject.toml`, `.gitignore`, `.claude/`
- `docs` : CLAUDE.md, README

Si le changement touche plusieurs périmètres, choisis celui qui porte l'intention. Si rien ne convient, ne l'invente pas : demande.

## Corps du message

- Optionnel, séparé de la première ligne par une ligne vide.
- Explique le **pourquoi**, pas le **quoi** (le diff montre déjà le quoi).
- Termine par la ligne de co-auteur, séparée du reste par une ligne vide. Indique le modèle qui
  rédige réellement ce commit (ex. `Claude Sonnet 5.6`), jamais un nom recopié d'un ancien commit :

```
Co-Authored-By: Claude <nom et version du modèle> <noreply@anthropic.com>
```

## Avant de rédiger

1. `git status` et `git diff --staged` (ou `git diff` si rien n'est indexé) pour voir ce qui va être committé.
2. Vérifier qu'un seul changement cohérent est présent. Sinon, proposer de découper en plusieurs commits.
3. Vérifier qu'aucun de ces fichiers n'est dans le diff : `.venv/`, `venv/`, `index/`, `__pycache__/`, ni de document qui ne serait pas fictif dans `corpus/`.
4. Quand le code existe, lancer `pytest` et `ruff check` : un commit doit passer les tests et le lint.

## Ne pas committer sans demande

Rédiger le message ne déclenche pas le commit. Ne lance `git commit` que si l'utilisateur le demande explicitement.
