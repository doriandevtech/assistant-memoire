---
name: pr-review
description: Faire la revue d'une pull request ou de modifications en cours sur assistant-memoire-projet, en français, par ordre de gravité (fidélité des réponses aux sources, corpus fictif, citations, tests, conventions). À utiliser quand l'utilisateur demande de relire, reviewer ou vérifier une PR ou un diff avant fusion.
---

# Revue de PR : assistant-memoire-projet

## 1. Récupérer le diff

- PR existante : `gh pr view <numéro>` puis `gh pr diff <numéro>`.
- Modifications locales : `git diff main...HEAD` (ou `git diff` si rien n'est commité).
- Lire les fichiers complets autour des changements, pas seulement le diff.

## 2. Ordre de priorité

Classer chaque constat dans un de ces niveaux, du plus grave au plus léger.

### a. Données et confidentialité

- Aucun document réel dans `corpus/`. Tout contenu doit être fictif.
- Les règles de confidentialité des instructions locales sont respectées.
- Le README doit toujours indiquer que les données sont fictives et que ce qui est lu part vers Claude.
- Aucun index, clé d'API ni fichier de données lourd committé (`index/`, `.env`).

### b. Réponses et citations (dès que le code existe)

- Toute réponse cite au moins un passage du corpus.
- Si la réponse n'est pas dans le corpus, l'assistant le dit au lieu de deviner.
- Les citations pointent vers un fichier et une section qui existent.
- Une information absente du corpus ne doit pas être inventée (ex. le budget du projet Orion).

### c. Découpage, index et recherche

- Le découpage conserve les métadonnées (fichier, section).
- La recherche renvoie les k passages les plus proches, dans l'ordre de pertinence.
- Les fonctions de calcul restent pures autant que possible, sans lecture de l'horloge.

### d. Tests et évaluation

- Tout découpage et tout calcul nouveau a un test, y compris les cas limites.
- Un bug corrigé a un test qui échouait avant la correction.
- Les résultats d'évaluation dans le README sont des sorties réelles.
- Lancer `pytest` et noter le résultat.

### e. Conventions

- Code, docstrings, messages et aide en français. Pas de tirets cadratins dans les textes.
- Annotations de types sur les fonctions publiques.
- Aucune dépendance ajoutée sans accord (`pyproject.toml`).
- Titre de PR et messages de commit au format `type(périmètre): description`.

## 3. Format du rapport

Répondre en français, dans cet ordre :

1. **Verdict** : approuver, demander des modifications, ou bloquer (une seule phrase).
2. **Constats** : une liste par niveau (a à e), du plus grave au plus léger. Pour chaque constat : fichier et ligne, ce qui ne va pas, et pourquoi c'est un problème.
3. **Vérifications faites** : tests et lint lancés, et leur résultat, fichiers relus.
4. **Ce qui n'a pas été vérifié**.

Ne pas signaler de style qui n'est pas dans les conventions ci-dessus. Ne pas proposer de refactoring qui ne corrige pas un défaut.

## 4. Publier la revue

Ne poster de commentaire sur la PR (`gh pr review`, `gh pr comment`) que si l'utilisateur le demande.
