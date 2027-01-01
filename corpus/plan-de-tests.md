# Plan de tests : Projet Orion

Rédigé par Yanis Morel, version 1.0.

## 1. Niveaux de test

- **Tests unitaires** : règles de gestion (chevauchement, dépendances, calcul de durée). Couverture visée : toutes les règles de gestion.
- **Tests d'intégration** : API et base de données, avec une base de test dédiée.
- **Tests de charge** : planning hebdomadaire d'une équipe, 2 000 interventions en base.
- **Recette utilisateur** : scénarios rédigés avec Sofia Benali, joués par deux responsables.

## 2. Critères d'acceptation

- 95 % des scénarios de recette passent sans correction.
- Aucune anomalie bloquante ouverte à la mise en production.
- Temps de réponse du planning d'équipe inférieur à 300 ms.

## 3. Environnements

- Environnement de développement sur le poste de chaque développeur.
- Environnement de test partagé, rafraîchi chaque semaine à partir de données fictives.
- Environnement de recette, identique à la production.

## 4. Données de test

Les données de test sont générées. Aucune donnée réelle de production n'est copiée dans les environnements de test.

## 5. Suivi

Les anomalies sont classées en bloquante, majeure et mineure. Les anomalies bloquantes arrêtent la recette jusqu'à correction.
