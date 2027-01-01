# Spécification technique : Projet Orion

Version 0.9, rédigée par Yanis Morel.

## 1. Architecture

L'application comporte trois parties :
- une API REST en Python (FastAPI) ;
- une base de données PostgreSQL 16 ;
- une interface web en React, servie derrière un proxy interne.

Le tout est hébergé sur l'infrastructure interne, sans service cloud externe.

## 2. Modèle de données

Les tables principales sont `intervention`, `ressource`, `equipe` et `dependance`.

La table `dependance` relie deux interventions par leurs identifiants. Une contrainte empêche qu'une intervention dépende d'elle-même.

## 3. API

- `POST /interventions` : création d'une intervention. Retourne 422 si la ressource est déjà occupée sur le créneau.
- `GET /equipes/{id}/planning?date=AAAA-MM-JJ` : planning d'une équipe pour un jour donné.
- `GET /planning/export.pdf` : export PDF, à implémenter pour la version 1.

## 4. Performance

Objectif : une réponse de moins de 300 ms pour le planning d'une équipe sur une semaine, avec 2 000 interventions en base.

## 5. Sécurité

L'authentification passe par l'annuaire interne. Les rôles sont responsable, technicien et lecteur. Les journaux d'accès sont conservés 90 jours.

## 6. Points ouverts

- Le choix de la bibliothèque de génération PDF n'est pas encore tranché.
- La stratégie de sauvegarde de la base reste à valider avec l'équipe d'exploitation.
