# ADR 002: Choix de PostgreSQL

## Statut
Approuvé

## Contexte
Pour une application gouvernementale, le stockage des données et des logs d'audit exige une robustesse, une fiabilité et une conformité maximales.

## Décision
Nous utiliserons **PostgreSQL** comme base de données principale, en tirant parti de ses fonctionnalités natives (Triggers, RLS - Row Level Security, JSONB).

## Conséquences
- **Avantages** : 
  - Possibilité de créer des triggers pour empêcher la modification des logs d'audit (Immutable Audit Logs).
  - Open Source, mature, éprouvée dans les milieux critiques.
  - Pas de dépendances tierces complexes (comme Kafka ou Elasticsearch) pour la V1.
- **Inconvénients** : Complexité des migrations spécifiques à la base de données (Triggers SQL bruts dans Django).
- **Atténuation** : Encapsulation des requêtes brutes dans des migrations Django avec des méthodes `RunSQL`.
