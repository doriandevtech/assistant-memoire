# Bilan du projet

Auto-formation IA, niveau 3 : un assistant documentaire local (RAG) qui répond à des questions sur des documents de projet fictifs et cite ses sources.

## Ce qui a été construit

1. Un corpus fictif de 13 documents Markdown (projet Orion), avec des cas difficiles voulus : date modifiée, décision abandonnée, information absente.
2. Un découpage en 62 passages, chacun rattaché à son document et à sa section.
3. Un index d'embeddings local (`multilingual-e5-small`) et une recherche des passages les plus proches.
4. Des réponses avec citations, par l'API Claude ou par un petit modèle local, et un refus quand le corpus ne permet pas de répondre.
5. Une évaluation sur 38 questions.

## Résultats

| Mesure | Résultat |
|---|---|
| Document attendu au premier rang | 17/22 (77 %) |
| Document attendu dans les 5 premiers | 22/22 (100 %) |
| Réponses locales avec les faits attendus (mesure automatique) | 17/22 (77 %) |
| Réponses locales justes et bien sourcées (relecture) | 12/22 (55 %) |
| Questions proches sans réponse, refusées au final | 6/8 |

Les 6 sur 8 viennent surtout du modèle : 1 question est refusée avant appel, 5 par le modèle local. La relecture a été faite par Claude, qui avait aussi écrit le code et les questions : ce n'est pas un regard indépendant.

**Non mesuré :** la qualité des réponses de l'API Claude. Aucun appel payant n'a été fait. L'étape d'évaluation reste donc partielle.

## Difficultés rencontrées

- **Le refus avant appel ne suffit pas.** Les questions proches du projet sans réponse ont des scores (0,815 à 0,858) qui recouvrent ceux des questions avec réponse (0,816 à 0,905). Aucun seuil ne les sépare.
- **Citer n'est pas prouver.** Le code vérifie que le passage cité existe, pas qu'il soutient la phrase. Le modèle local affiche des erreurs avec une citation.
- **La mesure automatique flatte.** Chercher les faits attendus a compté juste une réponse qui disait le contraire du corpus.
- **La consigne change le comportement.** Un exemple de citation a fait passer les bonnes réponses de 8 à 17 sur 22, mais a aussi fait apparaître des erreurs. Ce second score, mesuré sur les mêmes questions, est optimiste.
- **Des contrôles verts peuvent cacher une panne.** Un hook était cassé avec les tests et la CI au vert, parce qu'il tourne avec un Python plus ancien (3.9).
- **L'environnement compte.** Sur le Mac utilisé, les dossiers en `.` sont marqués cachés et Python 3.12 ignorait l'installation : `.venv` est devenu `venv`.

## Ce qui serait à faire autrement

Propositions, non essayées :

- Garder des questions de côté, jamais utilisées pour régler la consigne ou les seuils.
- Faire écrire ou relire les questions par une personne qui ne connaît pas le corpus.
- Vérifier que le passage cité soutient la phrase, et pas seulement qu'il existe.
- Comparer avec un modèle local plus gros, et avec l'API Claude si un budget est prévu.

## Suite possible

Lecture des PDF et des DOCX, serveur MCP : voir les issues du dépôt.

## Ce que ce projet enseigne

**Le principe du RAG**
- Un assistant documentaire fait deux choses distinctes : retrouver des passages, puis rédiger à partir d'eux. Elles se mesurent séparément : ici la recherche est bonne, la rédaction locale beaucoup moins.
- Le découpage garde le document et la section de chaque passage : c'est ce qui permet de citer.
- Les embeddings rapprochent les textes par le sens. Un score élevé dit que le sujet est proche, pas que la réponse s'y trouve.

**La fiabilité**
- Refuser de répondre fait partie du produit, et un seuil de score n'y suffit pas.
- Une citation prouve qu'un passage a été désigné, pas qu'il soutient la phrase.

**L'évaluation**
- Les critères se fixent avant de voir les résultats.
- Une mesure automatique se contrôle par une relecture humaine ou indépendante.
- Régler la consigne sur les questions de mesure rend le score optimiste.
- Les échecs se publient avec les réussites.

**La méthode de travail**
- Un plan court validé avant chaque étape, une branche et une PR par changement.
- Les règles importantes sont mieux tenues par des hooks que par de simples consignes, et ces hooks se testent eux aussi.
- La CI doit couvrir tout le dépôt, avec les versions de Python réellement utilisées.
- Un modèle local permet d'essayer sans payer, au prix de la qualité.
