# Spécification fonctionnelle : Projet Orion

Version 1.2, rédigée par Camille Roux, validée le 13 janvier 2027.

## 1. Contexte

Le projet Orion remplace l'outil interne de planification des interventions techniques, utilisé par quatre équipes. L'outil actuel ne gère pas les dépendances entre interventions et produit des plannings à la main.

## 2. Objectifs

- Permettre à un responsable de planifier une intervention en moins de cinq minutes.
- Afficher les dépendances entre interventions et signaler les conflits de ressources.
- Réduire de moitié le temps de saisie des comptes rendus d'intervention.

## 3. Périmètre

Inclus dans la version 1 :
- création, modification et annulation d'une intervention ;
- gestion des ressources (techniciens et véhicules) ;
- vue calendrier par équipe ;
- export des plannings au format PDF.

Exclu de la version 1 :
- application mobile ;
- facturation des interventions ;
- interface avec le logiciel de paie.

## 4. Exigences principales

| Identifiant | Exigence | Priorité |
|---|---|---|
| EF-01 | Un utilisateur peut créer une intervention avec un titre, une date, une durée et une ressource. | Haute |
| EF-02 | Le système refuse une intervention qui chevauche une autre pour la même ressource. | Haute |
| EF-03 | Une intervention peut dépendre d'une ou plusieurs autres interventions. | Haute |
| EF-04 | Le système exporte un planning d'équipe en PDF. | Moyenne |
| EF-05 | Les comptes rendus sont saisis sous forme de texte libre, avec une liste de pièces jointes. | Moyenne |

## 5. Calendrier cible

Mise en production prévue le 15 mars 2027, après une phase de recette de deux semaines.

## 6. Hypothèses

- Les équipes disposent d'un accès au réseau interne.
- Les ressources sont référencées dans un fichier de données fourni par le service RH.
