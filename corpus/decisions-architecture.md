# Décisions d'architecture : Projet Orion

## ADR-001 : PostgreSQL comme base de données

Statut : accepté le 15 décembre 2026.

Contexte : l'application a besoin de contraintes d'intégrité fortes, notamment pour les dépendances entre interventions.

Décision : utiliser PostgreSQL 16.

Conséquences : les contraintes sont portées par la base. Les équipes d'exploitation connaissent déjà cet outil.

## ADR-002 : cache Redis pour le planning

Statut : abandonné le 2 février 2027.

Contexte : pour atteindre l'objectif de 300 ms, l'équipe envisageait un cache Redis sur le planning des équipes.

Décision : abandonner le cache. L'index composite sur la table `intervention` suffit, selon le test de charge du 3 février, à condition qu'il soit en place.

Conséquences : une dépendance de moins à exploiter. Le cache pourra être réexaminé si les performances se dégradent après la mise en production.

## ADR-003 : interface web en React

Statut : accepté le 20 décembre 2026.

Décision : interface en React, servie derrière le proxy interne. Choix motivé par les compétences disponibles dans l'équipe.
