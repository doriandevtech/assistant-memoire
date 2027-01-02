# Assistant mémoire de projet (RAG)

`assistant-memoire-rag` est un assistant documentaire RAG (génération augmentée par recherche), local et en ligne de commande : il retrouve les passages utiles dans des documents de projet au format Markdown, puis rédige une réponse qui cite ses sources.

> **Données fictives.** Tout le contenu de `corpus/` est inventé : le projet Orion, les personnes, les dates et les décisions. Aucun document réel n'est utilisé. La commande `repondre` sans `--local` envoie la question et les passages trouvés à l'API Claude : n'ajoutez dans `corpus/` que des documents que vous avez le droit de transmettre.

Projet réalisé dans le cadre de l'auto-formation IA (niveau 3, assistant documentaire RAG). Le [bilan](BILAN.md) en résume les résultats et les difficultés. Le [récapitulatif](RECAPITULATIF.md) retrace les étapes menées.

## À quoi sert l'assistant

Retrouver une information dans des comptes rendus, des spécifications ou un registre des risques,
et savoir d'où elle vient. C'est un projet de démonstration, à essayer sur le corpus fictif ou sur
vos propres documents Markdown. Il n'est pas fait pour prendre une décision sans relire la source.

Ce qu'il ne fait pas : lire les PDF ou les DOCX, tenir une conversation (chaque question est
indépendante), mettre l'index à jour tout seul, gérer des droits d'accès entre utilisateurs.

## Ce qui marche, et ses limites

| Fonction | État |
|---|---|
| Recherche des passages (`chercher`) | Document attendu dans les 5 premiers pour 22 questions sur 22, au premier rang pour 17. |
| Réponse rédigée en local (`repondre --local`) | Gratuite, mais 12 réponses sur 22 seulement sont justes et bien sourcées. À vérifier. |
| Réponse rédigée par l'API Claude (`repondre`) | Écrite et testée avec un faux client, **jamais essayée sur l'API réelle**. |
| Refus des questions hors corpus | Les 8 questions sans rapport sont refusées avant appel. 7 des 8 questions proches du projet sans réponse passent ces contrôles. |

Ces chiffres portent sur un petit corpus (13 documents) et des questions rédigées en le connaissant : ils sont probablement optimistes.

## Installation

Prérequis : Python 3.12 ou plus.

L'environnement s'appelle `venv`, sans point : sur certains Mac, les dossiers commençant par un point sont marqués cachés, et Python ignore alors les fichiers qui relient le paquet installé à `src/`.

```bash
python3.12 -m venv venv
source venv/bin/activate
pip install -e ".[dev]"
pytest
```

Le premier `indexer` télécharge le modèle `intfloat/multilingual-e5-small` (licence MIT), épinglé à une révision précise. Les lancements suivants l'utilisent depuis le cache local.

## Utilisation

![Une réponse qui cite sa source, puis un refus quand l'information manque, sur les données fictives](docs/demo.png)

```bash
assistant-memoire-rag indexer                       # découpe corpus/ et construit index/
assistant-memoire-rag chercher "Pourquoi la mise en production a-t-elle été repoussée ?" -k 3
```

Sortie réelle sur le corpus fictif :

```
1. [0.847] cr-reunion-2027-01-20.md#3 : Décisions
   - L'export CSV est ajouté au périmètre de la version 1. - La mise en production est repoussée du 15 mars au 29 mars 2027, pour absorber l'export CSV et l'import
2. [0.847] cr-reunion-2027-02-17.md#3 : Retours des utilisateurs
   - Inès Faure apprécie la vue calendrier, mais souhaite pouvoir la filtrer par type d'intervention. - Karim Haddad trouve le message d'erreur sur les dépendances
3. [0.840] cr-reunion-2027-02-17.md#4 : Décisions
   - Le filtre par type d'intervention est ajouté à la version 1, si le délai le permet. Responsable : Yanis Morel. - Une formation des responsables est organisée 
```

Si un document change sans que `indexer` soit relancé, `chercher` affiche un avertissement sur stderr et répond quand même avec l'ancien index.

### Réponse rédigée en local (gratuite)

```bash
assistant-memoire-rag repondre --local "Pourquoi la mise en production a-t-elle été repoussée ?"
```

La rédaction est faite par `Qwen/Qwen3-1.7B` (Apache 2.0) sur la machine, sans clé ni API. Le premier lancement télécharge environ 4,1 Go ; ensuite, rien n'est envoyé à l'extérieur pour rédiger. Le refus avant appel et le contrôle des citations sont les mêmes. Ses réponses contiennent des erreurs (voir la mesure ci-dessous) : sous chaque réponse sourcée, la commande rappelle de la vérifier dans les sources citées.

Sorties réelles sur le corpus fictif (barres de chargement retirées) :

```
$ assistant-memoire-rag repondre --local "Quelle base de données est utilisée ?"
La base de données utilisée est PostgreSQL 16 [1].

Sources :
[1] decisions-architecture.md#1 : ADR-001 : PostgreSQL comme base de données

À vérifier dans les sources citées.

$ assistant-memoire-rag repondre --local "Quelle est la marque du véhicule des techniciens ?"
Je ne trouve pas cette information dans le corpus.
```

### Réponse rédigée par l'API Claude (payante)

```bash
assistant-memoire-rag repondre "Pourquoi la mise en production a-t-elle été repoussée ?"
```

Cette commande envoie la question et les passages trouvés à l'API Claude (`claude-sonnet-5-6`). **Chaque appel est facturé** et nécessite la variable d'environnement `ANTHROPIC_API_KEY`. Ne committez jamais cette clé. `indexer` et `chercher` n'en ont pas besoin.

Le refus est rendu sans appel si le meilleur score est trop bas ou si la question ne partage aucun mot utile avec le meilleur passage. Ces deux contrôles ne détectent pas toutes les questions hors corpus. Après génération, une réponse sans citation, ou citant un numéro inexistant, n'est pas affichée. Le contrôle ne vérifie pas que le passage cité justifie la phrase.

### Vos propres documents

Les options `--corpus` et `--index` se placent avant la commande. Par défaut, `corpus/` et
`index/` sont pris dans le dossier courant.

```bash
assistant-memoire-rag --corpus mes-docs --index mon-index indexer
assistant-memoire-rag --corpus mes-docs --index mon-index chercher "Qui valide la recette ?"
```

Les fichiers `.md` des sous-dossiers sont lus, en UTF-8. Un titre `#` donne le nom du document,
les titres `##` et `###` découpent les passages. `chercher` et `repondre` acceptent `-k` pour le
nombre de passages (5 par défaut). Relancez `indexer` après chaque modification.

### Messages d'erreur

Les erreurs vont sur la sortie d'erreur, avec le code 1 (2 pour un argument invalide).

| Message | Que faire |
|---|---|
| `Aucun index dans « … »` | lancer `indexer` |
| `Index illisible dans « … »` | relancer `indexer` |
| `Aucun passage trouvé dans « … »` | vérifier `--corpus` : il faut des fichiers `.md` non vides |
| `« note.md » n'est pas encodé en UTF-8.` | réenregistrer le fichier en UTF-8 |
| `Attention : l'index ne correspond plus au corpus` | relancer `indexer` (la recherche continue) |
| `Clé absente : définissez la variable ANTHROPIC_API_KEY` | ajouter `--local`, ou définir la clé |
| `La réponse ne cite aucun passage.` | réponse écartée : reformuler, ou lire les passages avec `chercher` |

## Sécurité et confidentialité

| Commande | Ce qui sort de la machine |
|---|---|
| `indexer`, `chercher` | rien de vos documents (le modèle est téléchargé depuis Hugging Face) |
| `repondre --local` | rien de vos documents |
| `repondre` | la question et les passages retenus, envoyés à l'API Claude |

- **L'index contient le texte des documents** en clair (`index/index.npz`). Protégez-le comme le
  corpus. `index/` est ignoré par git, un autre dossier ne l'est pas forcément.
- **Injection de prompt** : un document peut contenir des instructions adressées au modèle. Le
  contrôle des citations ne les détecte pas. N'indexez que des documents dont vous connaissez
  l'origine. La réponse est seulement affichée : l'assistant n'exécute rien.
- **Liens symboliques** : un lien du corpus qui pointe hors du dossier est ignoré, sans message.
- **Clé d'API** : lue dans l'environnement, jamais écrite par le programme.
- **Dépendances** : les modèles sont épinglés à une révision précise, les paquets Python ne sont
  pas verrouillés (versions minimales seulement).
- **Claude Code** : le dossier `.claude/` contient des hooks qui exécutent des scripts Python.
  Relisez-les avant d'accepter de faire confiance au dépôt.
- Signaler une faille : voir [SECURITY.md](SECURITY.md).

## Limites connues

En plus de la qualité mesurée ci-dessous :

- Tout l'index est chargé en mémoire et comparé à chaque question. Testé sur 62 passages
  seulement, pas sur un grand corpus ([#11](https://github.com/doriandevtech/assistant-memoire-rag/issues/11)).
- Les refus avant appel sont réglés sur le corpus fictif : le seuil peut mal convenir à d'autres
  documents.
- Le refus par les mots et le découpage sont prévus pour le français.
- Un passage de plus de 512 tokens est tronqué à l'encodage. Le maximum mesuré sur le corpus est
  de 309.
- L'assistant ne sait pas quelle information est la plus récente
  ([#8](https://github.com/doriandevtech/assistant-memoire-rag/issues/8)).

## Évaluation

`evals/questions.json` contient 38 questions : 22 dont la réponse est dans le corpus, 8 sans réponse mais proches du projet, 8 sans rapport. Elles ont été rédigées en connaissant le corpus, ce qui favorise probablement la recherche. La mesure utilise le vrai modèle d'embeddings et n'appelle aucun modèle de génération :

```bash
python evals/evaluer.py
```

### Recherche (22 questions du corpus)

| Document attendu dans les… | Résultat |
|---|---|
| 1 premier résultat | 17/22 (77 %) |
| 3 premiers résultats | 20/22 (91 %) |
| 5 premiers résultats | 22/22 (100 %) |

### Refus avant appel (seuil 0,80)

| Questions | Meilleur score | Refus par le score | Refus par les mots | Envoyées au modèle |
|---|---|---|---|---|
| Réponse dans le corpus (22) | 0,816 à 0,905 | 0 | 0 | 22 |
| Sans réponse, proches du projet (8) | 0,815 à 0,858 | 0 | 1 | 7 |
| Sans rapport (8) | 0,758 à 0,816 | 5 | 3 | 0 |

Critères fixés avant la mesure : document attendu dans les 5 premiers pour au moins 80 % des questions, et aucune question du corpus refusée à tort. Les deux sont atteints.

**Ce que ces chiffres montrent.** Les contrôles avant appel écartent les questions sans rapport, mais presque aucune question proche du projet dont la réponse manque : les scores de ces dernières recouvrent ceux des questions du corpus. Pour elles, le refus repose entièrement sur le modèle.

Cette mesure ne génère aucune réponse ; celles du modèle local sont mesurées plus bas.

L'en-tête indexé (titre du document et section) était séparé par un tiret cadratin. Remplacé par un point médian, pour respecter la convention du projet : sur le premier jeu de 17 questions, le rang 3 est passé de 100 % à 94 %.

La question sur le budget est classée parmi les questions avec document attendu : la charte indique que le budget n'est pas détaillé dans le corpus, donc la bonne réponse est ce passage, et non un chiffre.

### Réponses rédigées par le modèle local

```bash
python evals/evaluer_reponses.py
```

Mesure sur un Mac M1 (16 Go), toutes les réponses de la dernière mesure sont dans `evals/reponses_locales.md`. Les faits attendus et les critères ont été fixés avant la première réponse.

| Mesure automatique | Objectif | Première consigne | Avec un exemple de citation |
|---|---|---|---|
| Questions du corpus avec les faits attendus | au moins 70 % | 8/22 (36 %) | 17/22 (77 %) |
| Questions du corpus rejetées faute de citation | sans objectif | 8 | 0 |
| Questions proches sans réponse atteignant le modèle : refusées | au moins 5/7 | 7/7 | 5/7 |

L'exemple de citation a été ajouté après la première mesure, puis évalué sur les mêmes questions : le second score est optimiste.

**La relecture est moins favorable** (seconde mesure) :

- Une réponse comptée juste dit le contraire du corpus (abandon du cache Redis). Il reste 16/22 réponses justes sur le fond.
- Parmi elles, 4 citent un passage qui ne les justifie pas, ou pas entièrement. **12/22 (55 %)** sont justes et correctement sourcées.
- Des erreurs sont affichées avec une citation : l'ancienne date de mise en production (15 mars), une durée de formation inventée (« 1 jour »), une version de Python (« 3 ») absente du passage, et le contresens sur Redis. La réponse sur l'export PDF renvoie à une route technique encore à implémenter.

Le contrôle des citations vérifie que le numéro existe, pas que le passage soutient la phrase. **Une réponse de ce modèle doit être vérifiée dans les sources.**

Ces chiffres ne disent rien de la qualité avec l'API Claude, jamais essayée.

## Corpus

`corpus/` contient 13 documents Markdown sur un projet fictif de planification d'interventions : spécifications, comptes rendus, registre des risques, plan de tests, charte, décisions d'architecture, rétrospective, guide utilisateur et glossaire.

Le corpus contient volontairement des cas difficiles, utiles à l'évaluation :
- une date de mise en production modifiée entre deux comptes rendus ;
- une décision abandonnée (ADR-002) ;
- une information absente du corpus (le budget, renvoyé à un document qui n'existe pas).

## Choix techniques

- Python 3.12.
- Embeddings locaux, avec un modèle multilingue.
- Index stocké sur disque, dans `index/` (ignoré par git).
- Formats : Markdown uniquement pour la v1. PDF et DOCX sont prévus dans les issues.
- Interface : ligne de commande. Serveur MCP prévu dans les issues.
- Génération : API Claude (`claude-sonnet-5-6`), appelée avec la bibliothèque standard, ou `Qwen/Qwen3-1.7B` en local.

## Suite possible

Les évolutions prévues sont dans les issues du dépôt : lecture des PDF (#1) et des DOCX (#2), serveur MCP (#3). L'avancement par étape est suivi dans `CLAUDE.md`.

## Développement

La CI lance ces trois vérifications et un audit des dépendances. Elle teste aussi les hooks avec Python 3.9, et relance `evals/evaluer.py` avec le vrai modèle d'embeddings.

```bash
pytest
ruff check .
ruff format --check .
```

Les sessions Claude Code sur ce dépôt passent par les hooks de `.claude/hooks/` : pas de commit ni de push direct sur `main`, skills obligatoires avant commit, PR et fusion, suppression de la branche à la fusion.

## Licence

MIT, voir [LICENSE](LICENSE).
