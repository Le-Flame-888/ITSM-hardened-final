# ADR 003: Security by Design & Policy Engine

## Statut
Approuvé

## Contexte
Les règles de sécurité (mots de passe, MFA, durée de session) changent souvent en fonction des audits et des réglementations. Les coder en dur dans l'application rend leur maintenance coûteuse et risquée.

## Décision
Mise en place d'un domaine `security/` centralisé et d'un **Policy Engine** pour la configuration des règles.

## Conséquences
- **Avantages** : 
  - La sécurité est configurable sans redéploiement (base de données).
  - Centralisation des contrôles (un seul point d'entrée).
  - Abstraction de la gestion des secrets via `SecretProvider`.
- **Inconvénients** : Légère surcouche de complexité pour évaluer chaque politique lors des actions critiques.
- **Atténuation** : Utilisation de cache (Redis) pour évaluer les politiques sans ralentir l'application.
