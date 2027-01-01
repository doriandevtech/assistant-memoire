# Récapitulatif des étapes : assistant mémoire de projet (RAG)

Le projet a été développé du 30/12/2026 au 01/01/2027, une branche et une pull request par changement. Ce dépôt en publie le résultat sans l'historique de développement.

Les chiffres détaillés et les limites sont dans le [bilan](BILAN.md).

| Étape | Contenu | Résultat |
|---|---|---|
| 1. Corpus | 13 documents Markdown fictifs (projet Orion), avec des cas difficiles voulus | fait |
| 2. Découpage | passages rattachés à leur document et à leur section | 62 passages |
| 3. Recherche | index d'embeddings local et recherche des passages les plus proches | fait |
| 4. Réponses | citations des sources et refus hors corpus, puis ajout d'un modèle local gratuit | fait, réponses locales à vérifier |
| 5. Évaluation | 38 questions sur la recherche, le refus et les réponses locales | partielle : API Claude non mesurée |
| 6. Documentation | README avec sorties réelles et bilan | fait |

## Travaux transverses

- **Garde-fous :** hooks qui protègent la branche `main` et imposent une relecture avant commit, PR et fusion.
- **Corrections :** compatibilité des hooks avec Python 3.9.
- **Intégration continue :** tests, style, audit des dépendances, tests des hooks et évaluation de la recherche.

## Suite possible

Lecture des PDF et des DOCX, serveur MCP : voir les issues du dépôt.
