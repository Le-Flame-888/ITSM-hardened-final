# ADR 004: Audit Immuable avec Hash Chain

## Statut
Approuvé

## Contexte
Un administrateur de base de données ne doit pas pouvoir altérer les journaux d'audit pour effacer ses traces, ce qui est crucial pour un ministère.

## Décision
Implémentation de journaux d'audit de "Niveau 3" (Hash Chain) avec restrictions PostgreSQL (Niveau 1 et 2).
Chaque événement contient le hash de l'événement précédent et est signé cryptographiquement.

## Conséquences
- **Avantages** : 
  - Haute intégrité et non-répudiation.
  - Détection immédiate si un enregistrement est modifié (la chaîne est brisée).
- **Inconvénients** : 
  - Impossibilité de supprimer facilement les anciennes données.
  - Les insertions peuvent être très légèrement ralenties par le calcul du hash séquentiel.
- **Atténuation** : Indexation sur les dates, et exports/archivages prévus pour alléger la table active sans compromettre l'historique légal.
