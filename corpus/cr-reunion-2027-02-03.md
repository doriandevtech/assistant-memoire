# Compte rendu : point d'avancement du 3 février 2027

Participants : Camille Roux, Yanis Morel, Théo Garnier

## Points abordés

1. **Performance.** Le test de charge sur 2 000 interventions donne un temps de réponse de 740 ms pour le planning hebdomadaire d'une équipe. L'objectif est de 300 ms.
2. **Cause identifiée.** La requête de planning ne s'appuie sur aucun index sur la colonne de date de la table `intervention`.
3. **Dépendances.** La contrainte qui interdit une dépendance circulaire fonctionne, mais le message d'erreur est peu lisible pour les utilisateurs.

## Décisions

- Ajouter un index composite sur `intervention` (équipe, date). Responsable : Yanis Morel.
- Refaire le test de charge après correction, avant la fin du mois de février.
- Reformuler le message d'erreur des dépendances circulaires avant la recette.

## Actions

- Yanis Morel : ajout de l'index et nouveau test de charge.
- Théo Garnier : fournir les journaux du test de charge à l'équipe.
