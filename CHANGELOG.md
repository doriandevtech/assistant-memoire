# Changelog

Toutes les modifications notables de ce projet sont listées ici.
Le format suit [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/).

## [0.1.4] - 2027-01-02

### Corrigé

- Un index abîmé demande de relancer `indexer`. Le message d'avant pouvait conseiller
  `allow_pickle`, dangereux sur un fichier piégé, ou afficher une trace Python.
- Un fichier du corpus mal encodé est nommé dans l'erreur.

### Changé

- Un lien symbolique qui sort du dossier du corpus est ignoré.
- CI : actions épinglées par SHA.

### Ajouté

- README : usage sur vos documents, messages d'erreur, sécurité et limites. `SECURITY.md`.

## [0.1.3] - 2027-01-01

Le projet, le paquet et la commande s'appellent `assistant-memoire-rag`.

## [0.1.2] - 2027-01-01

Numéro de version du paquet aligné sur la release.

## [0.1.1] - 2027-01-01

Récapitulatif des étapes.

## [0.1.0] - 2027-01-01

Première version : découpage, recherche, réponses citées et refus hors corpus, évaluations.
