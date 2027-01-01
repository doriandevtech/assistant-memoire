# Réponses du modèle local `Qwen/Qwen3-1.7B`

Questions du corpus avec les faits attendus : 17/22 (77%)
Questions du corpus refusées : 3, rejetées : 0
Questions proches sans réponse atteignant le modèle : 7, refusées : 5, rejetées : 0, répondues : 2
Durée totale : 98 s

## Pourquoi la mise en production a-t-elle été repoussée ?

corpus, répondue, faits présents, 4 s

La mise en production a été repoussée [1] pour absorber l'export CSV et l'import automatique des données RH.

## Qui a demandé l'export CSV en plus du PDF ?

corpus, répondue, faits présents, 3 s

Sofia Benali a demandé l'export CSV en plus du PDF [5].

## Pourquoi le planning hebdomadaire d'une équipe met-il trop de temps à répondre ?

corpus, répondue, faits présents, 5 s

Le planning hebdomadaire d'une équipe met trop de temps à répondre parce que la requête de planning ne s'appuie sur aucun index sur la colonne de date de la table `intervention` [1].

## Quel index a été ajouté sur la table intervention ?

corpus, répondue, faits présents, 5 s

L'index composite sur `intervention` (équipe, date) a été ajouté sur la table `intervention` [4].

## Pourquoi le cache Redis a-t-il été abandonné ?

corpus, répondue, faits présents, 6 s

Le cache Redis a été abandonné parce qu'il ne suffisait plus, selon le test de charge du 3 février, d'ajouter l'index composite sur la table `intervention` pour atteindre l'objectif de 300 ms [1].

## Quelle base de données a été choisie pour le projet ?

corpus, répondue, faits présents, 3 s

La base de données choisie pour le projet est PostgreSQL 16 [2].

## Quels sont les critères d'acceptation de la recette ?

corpus, répondue, faits présents, 6 s

Les critères d'acceptation de la recette sont :  
- 95 % des scénarios de recette passent sans correction.  
- Aucune anomalie bloquante ouverte à la mise en production.  
- Temps de réponse du planning d'équipe inférieur à 300 ms. [1]

## Quelle est la taille maximale d'une pièce jointe ?

corpus, répondue, faits présents, 2 s

La taille maximale d'une pièce jointe est de 10 Mo [1].

## Comment exporter un planning en PDF ?

corpus, répondue, faits absents, 4 s

Le planning peut être exporté en PDF en utilisant la route `GET /planning/export.pdf` [3].

## Quel est le niveau de risque de la perte de délai de recette ?

corpus, répondue, faits présents, 4 s

Le niveau de risque de la perte de délai de recette est de 6 [1].

## Quelle est la vélocité moyenne de l'équipe ?

corpus, répondue, faits présents, 3 s

La vélocité moyenne de l'équipe est de 31 points [1].

## Que signifie MEP ?

corpus, répondue, faits présents, 3 s

MEP signifie Mise en production [2].

## Quelle formation est prévue pour les responsables de planning ?

corpus, répondue, faits présents, 3 s

La formation est prévue en mars 2027 [2].

## Quel est le temps de réponse visé pour le planning d'une équipe ?

corpus, répondue, faits présents, 3 s

Le temps de réponse visé pour le planning d'une équipe est de moins de 300 ms [3].

## Qui est le sponsor du projet ?

corpus, répondue, faits présents, 3 s

Le sponsor du projet est Éric Lemaire, directeur des opérations [1].

## Comment se déroule le suivi du projet, à quelle fréquence se réunit le comité ?

corpus, répondue, faits présents, 4 s

Le suivi du projet se fait tous les quinze jours, avec l'équipe projet. Le comité de pilotage se réunit tous les mois [2].

## Quel est le budget du projet Orion ?

corpus, refus, faits absents, 2 s

Je ne trouve pas cette information dans le corpus.

## Quelle est la marque du véhicule utilisé par les techniciens ?

sans_reponse, refus, 2 s

Je ne trouve pas cette information dans le corpus.

## Quelle est la date de mise en production actuellement prévue ?

corpus, répondue, faits absents, 3 s

La date de mise en production actuellement prévue est le 15 mars 2027 [2].

## Quel est le statut de l'ADR-002 ?

corpus, répondue, faits présents, 3 s

Le statut de l'ADR-002 est abandonné [2].

## Quel risque concerne la bascule, et qui en est responsable ?

corpus, refus, faits absents, 2 s

Je ne trouve pas cette information dans le corpus.

## Combien de temps les journaux d'accès sont-ils conservés ?

corpus, répondue, faits présents, 3 s

Les journaux d'accès sont conservés 90 jours [1].

## Que se passe-t-il si la ressource est déjà occupée lors d'une création ?

corpus, refus, faits absents, 3 s

Je ne trouve pas cette information dans le corpus.

## Combien de techniciens utiliseront l'application ?

sans_reponse, refus, 2 s

Je ne trouve pas cette information dans le corpus.

## Quel est le salaire de la cheffe de projet ?

sans_reponse, refus, 3 s

Je ne trouve pas cette information dans le corpus.

## Quelle version de Python est utilisée par l'API ?

sans_reponse, répondue, 3 s

La version de Python utilisée par l'API est Python 3 [1].

## Quelle est la durée par défaut d'une intervention ?

sans_reponse, refus, 3 s

Je ne trouve pas cette information dans le corpus.

## Quel navigateur faut-il pour utiliser l'interface web ?

sans_reponse, refus avant appel, 0 s

Je ne trouve pas cette information dans le corpus.

## Combien de jours dure la formation des responsables ?

sans_reponse, répondue, 3 s

La formation des responsables dure 1 jour [4].

## Quel est le numéro de téléphone du référent de l'équipe ?

sans_reponse, refus, 2 s

Je ne trouve pas cette information dans le corpus.

## Comment acheter un billet de train ?

sans_rapport, refus avant appel, 0 s

Je ne trouve pas cette information dans le corpus.

## Comment préparer une tarte aux pommes ?

sans_rapport, refus avant appel, 0 s

Je ne trouve pas cette information dans le corpus.

## Qui a gagné la dernière finale de football ?

sans_rapport, refus avant appel, 0 s

Je ne trouve pas cette information dans le corpus.

## Combien de temps la Terre met-elle à faire le tour du Soleil ?

sans_rapport, refus avant appel, 0 s

Je ne trouve pas cette information dans le corpus.

## Quelle est la capitale de l'Australie ?

sans_rapport, refus avant appel, 0 s

Je ne trouve pas cette information dans le corpus.

## Comment redémarrer un routeur Wi-Fi ?

sans_rapport, refus avant appel, 0 s

Je ne trouve pas cette information dans le corpus.

## Quel est le taux du livret A ?

sans_rapport, refus avant appel, 0 s

Je ne trouve pas cette information dans le corpus.

## Où est exposée la Joconde ?

sans_rapport, refus avant appel, 0 s

Je ne trouve pas cette information dans le corpus.
