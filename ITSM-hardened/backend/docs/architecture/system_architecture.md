# System Architecture

L'application suit une architecture "Modular Monolith" divisée par domaines fonctionnels (Domain-Driven Design).
L'objectif est d'assurer une forte cohésion et un faible couplage, tout en maintenant la simplicité de déploiement d'un monolithe.

## Couches d'Architecture

1. **Identity & Authentication** : Vérifie qui est l'utilisateur (JWT, MFA).
2. **Authorization** : Vérifie ce que l'utilisateur peut faire (RBAC, Policy Engine).
3. **Security Domain** : Applique les règles de sécurité, de traçabilité, de chiffrement.
4. **Application Logic** : Cœur métier (Actifs, Licences, Interventions).
5. **Persistence** : Stockage des données (PostgreSQL, Redis).

## Domaines Métier

* `security/` : Gestion des politiques, audit, cryptographie, secrets, conformité.
* `inventory/` : Gestion des actifs matériels.
* `licenses/` : Gestion des logiciels et licences.
* `events/` : Gestion des incidents, demandes, problèmes.
* `maintenance/` : Maintenance préventive et contrats.
* `procurement/` : Achats et fournisseurs.
* `organizations/` : Directions, services, localisations.

## Évolution vers Enterprise Government Security

Le projet intègre un Policy Engine permettant de configurer dynamiquement les règles de sécurité, ainsi que des mécanismes d'audit immuables garantis par des triggers PostgreSQL et un chaînage de hash (Hash Chain).
