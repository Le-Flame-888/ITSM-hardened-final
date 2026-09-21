# ADR 001: Architecture Monolithe Modulaire

## Statut
Approuvé

## Contexte
L'application doit gérer de multiples domaines (authentification, sécurité, inventaire, licences, maintenance). La question de l'architecture se pose entre Microservices et Monolithe.

## Décision
Nous choisissons une architecture **Monolithe Modulaire** basée sur le Domain-Driven Design (DDD).

## Conséquences
- **Avantages** : Déploiement simplifié, pas de latence réseau entre les modules, transactions de base de données ACID garanties, refactoring simplifié.
- **Inconvénients** : Si l'application grossit énormément, la compilation/démarrage peut être plus lente, couplage potentiel si les frontières du domaine ne sont pas respectées.
- **Atténuation** : Application stricte des frontières de domaine, communication par interfaces ou événements internes (Django Signals).
