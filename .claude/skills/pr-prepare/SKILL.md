---
name: pr-prepare
description: Préparer une pull request pour assistant-memoire-projet : branche dédiée, vérification du corpus fictif et des tests, commits au format du projet, titre et description. À utiliser quand l'utilisateur demande d'ouvrir une PR, de préparer une PR ou de pousser une branche pour revue.
---

# Préparer une pull request : assistant-memoire-projet

Cible : `main`. Ne jamais pousser directement sur `main`.

## 1. Vérifier l'état local

```bash
git status
git branch --show-current
git log --oneline main..HEAD
```

- Si la branche courante est `main` : créer une branche avant tout (étape 2).
- Si `git status` montre des fichiers non voulus, les exclure. Ne jamais ajouter `index/`, `.venv/`, `venv/` ni de secrets.

## 2. Créer la branche

Nom : `type/sujet-court` en minuscules, avec les mêmes types que les commits (`feat`, `fix`, `test`, `refactor`, `docs`, `chore`).

```bash
git switch -c feat/nom-du-sujet
```

## 3. Vérifier le corpus

Avant toute PR qui touche `corpus/` :
- le contenu est entièrement fictif ;
- les règles de confidentialité des instructions locales sont respectées ;
- le README indique toujours que les données sont fictives.

## 4. Tests

Quand le code existe :

```bash
./venv/bin/python -m pytest -q
./venv/bin/ruff check .
./venv/bin/ruff format --check .
```

Ce sont les vérifications de la CI (`.github/workflows/`). Si le formatage échoue, lancer `./venv/bin/ruff format .`, puis committer.

Une PR ne s'ouvre pas si l'une de ces vérifications échoue.

## 5. Commits

Utiliser le skill `commit-message` pour chaque commit. Un commit = un changement cohérent.

```bash
git log --format='%s' main..HEAD
```

Chaque première ligne doit respecter `type(périmètre): description`.

## 6. Pousser

```bash
git push -u origin HEAD
```

## 7. Ouvrir la PR

Titre : la première ligne du commit si la PR n'en contient qu'un, sinon un résumé du lot au même format.

Corps (modèle) :

```markdown
## Résumé

- Ce qui change, en une ligne par point.
- Le pourquoi, si ce n'est pas évident.

## Vérifications

- Tests, lint et formatage lancés, avec leur résultat (ou « pas encore de code »).
- Corpus relu : fictif, sans mention sensible.

## Points d'attention

- Format de données modifié (à signaler).
- Rien à signaler si ce n'est pas le cas.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

```bash
gh pr create --base main --head <branche> --title "<titre>" --body "<corps>"
```

## 8. Avant de pousser et d'ouvrir la PR

Demander confirmation à l'utilisateur : pousser une branche et ouvrir une PR sont des actions visibles hors de la machine. Ne pas les faire sans son accord explicite.
