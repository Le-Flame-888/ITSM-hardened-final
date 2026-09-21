Bien sûr. Voici une version **entièrement réécrite**, plus professionnelle et cohérente avec l’état réel du projet. J’ai volontairement retiré le mot de passe par défaut, évité les affirmations trop fortes sur la sécurité, ajouté Redis et documenté les limites restantes.

````markdown
# SIGAI — Système Intégré de Gestion des Actifs Informatiques

SIGAI (Système Intégré de Gestion des Actifs Informatiques) est une plateforme web de gestion des actifs informatiques destinée à centraliser le suivi du parc informatique, des utilisateurs, des attributions, des licences et des activités d'audit.

L'application repose sur une architecture moderne composée d'une **SPA React/TypeScript**, d'une **API REST Django**, de **PostgreSQL** pour la base de données et de **Redis** pour les mécanismes de cache, de limitation de requêtes et de verrouillage des comptes.

Le projet est conçu pour répondre aux besoins d'une équipe DSI dans un environnement organisationnel et préparer une future mise en production sur une infrastructure sécurisée.

---

## 📌 Sommaire

- [Fonctionnalités](#-fonctionnalités)
- [Architecture](#-architecture)
- [Technologies](#-technologies)
- [Sécurité](#-sécurité)
- [Structure du projet](#-structure-du-projet)
- [Prérequis](#-prérequis)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Développement](#-développement)
- [Tests](#-tests)
- [Docker](#-docker)
- [Déploiement](#-déploiement)
- [Sécurité en production](#-sécurité-en-production)
- [Limites et risques résiduels](#-limites-et-risques-résiduels)
- [Licence](#-licence)
- [Équipe](#-équipe)
- [Support](#-support)

---

# 🚀 Fonctionnalités

## Gestion des actifs

SIGAI permet de centraliser les informations relatives au parc informatique :

- Création et gestion des actifs informatiques
- Suivi des ordinateurs et postes de travail
- Gestion des serveurs
- Gestion des imprimantes et scanners
- Gestion des équipements réseau
- Suivi du statut des actifs
- Gestion du cycle de vie des équipements
- Suivi des dates d'achat
- Suivi des garanties
- Localisation des équipements
- Attribution des équipements aux utilisateurs

### États des actifs

Les actifs peuvent notamment être suivis selon différents états :

- En stock
- Affecté
- En réparation
- Retiré

---

## 👥 Gestion des utilisateurs

Le système fournit une gestion des utilisateurs basée sur les rôles et l'organisation interne.

### Rôles

Les rôles actuellement pris en charge comprennent notamment :

- **Admin DSI**
- **Chef de Service**
- **Agent**
- **Auditeur**

Les permissions sont contrôlées côté serveur afin de ne pas dépendre uniquement des restrictions présentes dans l'interface React.

### Organisation

Les utilisateurs peuvent être associés à leur structure organisationnelle afin de permettre une gestion et une visibilité adaptées aux différentes directions/services.

---

## 💻 Gestion des attributions

SIGAI permet de suivre les relations entre les actifs et leurs utilisateurs :

- Attribution d'un actif à un utilisateur
- Consultation des actifs attribués
- Suivi de la direction/service concerné
- Gestion du cycle de vie des attributions
- Contrôle des accès selon le périmètre organisationnel

---

## 🔑 Gestion des licences

Le système permet également de gérer les licences logicielles :

- Enregistrement des licences
- Suivi des dates d'expiration
- Association des licences aux actifs
- Gestion des informations sensibles liées aux licences
- Chiffrement des données sensibles à l'aide de Fernet

---

## 📊 Tableau de bord

Le tableau de bord fournit une vue synthétique de l'état du parc informatique.

Il permet notamment de consulter :

- Nombre total d'actifs
- Répartition par type
- Répartition par statut
- Vue des attributions
- Informations liées aux garanties
- Activité récente du système
- Statistiques utiles à la gestion du parc

---

## 📝 Audit et traçabilité

SIGAI intègre un système d'audit permettant de conserver des informations sur les opérations importantes effectuées dans l'application.

Les événements peuvent notamment concerner :

- Authentification
- Modifications de données
- Actions administratives
- Événements de sécurité
- Opérations sensibles

Cette fonctionnalité facilite la traçabilité et l'analyse des activités du système.

---

# 🏗️ Architecture

L'application utilise une architecture séparant clairement le frontend, l'API et les services de données.

```text
                    ┌──────────────────────┐
                    │      Utilisateur     │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │   React / TypeScript │
                    │        SPA           │
                    └──────────┬───────────┘
                               │ HTTPS
                               ▼
                    ┌──────────────────────┐
                    │   Reverse Proxy /    │
                    │        Nginx         │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │     Django REST      │
                    │         API          │
                    └──────┬─────────┬─────┘
                           │         │
                 ┌─────────┘         └──────────┐
                 ▼                              ▼
        ┌──────────────────┐           ┌──────────────────┐
        │   PostgreSQL     │           │      Redis       │
        │     Database     │           │ Cache / Rate     │
        │                  │           │ Limit / Lockout  │
        └──────────────────┘           └──────────────────┘
````

En production, PostgreSQL et Redis ne sont pas destinés à être exposés directement sur Internet.

---

# 🛠️ Technologies

## Frontend

* **React 18**
* **TypeScript**
* **Vite**
* **Tailwind CSS**
* **Zustand**
* **React Router v6**
* **React Hook Form**
* **Zod**
* **Lucide React**
* **Axios**

## Backend

* **Python 3.11+**
* **Django 5**
* **Django REST Framework**
* **SimpleJWT**
* **django-filter**
* **django-cors-headers**
* **cryptography / Fernet**
* **Gunicorn**
* **WhiteNoise**

## Infrastructure

* **PostgreSQL**
* **Redis**
* **Docker**
* **Docker Compose**
* **Nginx**

## Sécurité et qualité

Le projet intègre également différents outils de vérification :

* Django security checks
* Tests de sécurité
* `pip-audit`
* `npm audit`
* Bandit
* Gitleaks
* Trivy
* Semgrep
* Tests de régression
* Validation de configuration Docker

---

# 🔐 Sécurité

La sécurité constitue une partie importante de l'architecture de SIGAI.

Le projet a fait l'objet d'une phase de hardening complémentaire couvrant notamment l'authentification, l'autorisation, les fichiers, les conteneurs, les dépendances et les mécanismes de limitation d'accès.

## Authentification

* Authentification JWT
* Rotation des refresh tokens
* Blacklisting des refresh tokens
* Expiration des tokens
* Politique de mots de passe renforcée
* Verrouillage automatique des comptes après plusieurs échecs
* Limitation des tentatives d'authentification
* Stockage partagé des mécanismes de verrouillage via Redis

Le verrouillage du compte est basé sur l'identifiant du compte et ne dépend pas uniquement de l'adresse IP.

---

## Autorisation

L'application utilise un contrôle d'accès basé sur les rôles (**RBAC**).

Les permissions sont appliquées côté backend afin que la sécurité ne repose pas uniquement sur l'interface utilisateur.

Les accès aux ressources sensibles sont également soumis au périmètre organisationnel approprié.

---

## Protection des fichiers

Les fichiers joints ne sont pas exposés directement comme des ressources publiques.

Les téléchargements passent par une route authentifiée et contrôlée par les permissions applicatives.

Les contrôles incluent notamment :

* Authentification
* Autorisation
* Vérification du périmètre organisationnel
* Validation des fichiers
* Contrôle du type de contenu
* Contrôles de structure/magic bytes lorsque nécessaire
* Nettoyage des noms de fichiers

---

## Protection contre les attaques courantes

Le projet applique plusieurs mécanismes de protection, notamment :

* Validation côté serveur
* Django ORM et requêtes paramétrées
* Protection CSRF
* Content Security Policy (CSP)
* Protection contre le clickjacking
* `X-Content-Type-Options`
* Politique de référent
* Configuration CORS contrôlée
* Rate limiting
* Account lockout
* Journalisation des événements de sécurité

---

## Gestion des secrets

Les secrets de production ne doivent pas être stockés dans le dépôt Git.

La configuration utilise des variables d'environnement pour les valeurs sensibles telles que :

* `SECRET_KEY`
* Clé de signature JWT
* Clé Fernet
* Identifiants PostgreSQL
* Configuration Redis
* Paramètres liés à l'environnement

Le fichier `.env.example` sert uniquement de modèle de configuration.

Les valeurs réelles doivent être définies séparément dans l'environnement de déploiement.

---

## Chiffrement des données sensibles

Certaines données sensibles sont protégées à l'aide de chiffrement Fernet.

Les secrets MFA nouvellement enregistrés utilisent le mécanisme de champ chiffré prévu par l'application.

> Les données MFA historiques éventuellement enregistrées avant l'introduction du mécanisme de chiffrement doivent faire l'objet d'une procédure de migration/ré-enregistrement avant de considérer leur protection au repos comme entièrement finalisée.

---

# 📁 Structure du projet

```text
ITSM-hardened-final/
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── stores/
│   │   ├── hooks/
│   │   ├── lib/
│   │   └── types/
│   ├── public/
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
│
├── sigai/
│   ├── authentication/
│   ├── assets/
│   ├── organizations/
│   ├── audit/
│   ├── dashboard/
│   ├── config/
│   │   ├── settings/
│   │   ├── middleware.py
│   │   └── urls.py
│   ├── manage.py
│   └── requirements.txt
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── Dockerfile
├── docker-compose.yml
├── docker-compose.dev.yml
├── .env.example
├── SECURITY.md
├── SECURITY_CHECKLIST.md
├── SECURITY_CHANGES.md
├── THREAT_MODEL.md
└── README.md
```

---

# 📋 Prérequis

## Développement local

* Git
* Python 3.11+
* Node.js 18+
* npm
* PostgreSQL ou SQLite pour le développement local

## Environnement Docker

Pour exécuter la stack complète :

* Docker Engine
* Docker Compose

Pour une installation de production, un reverse proxy avec TLS/HTTPS est également nécessaire.

---

# ⚙️ Installation

## 1. Cloner le dépôt

```bash
git clone https://github.com/Oth1234/ITSM-hardened-final.git
cd ITSM-hardened-final
```

---

# 🐍 Configuration du backend

Entrer dans le dossier backend :

```bash
cd sigai
```

Créer un environnement virtuel :

```bash
python -m venv venv
```

### Linux / macOS

```bash
source venv/bin/activate
```

### Windows

```powershell
venv\Scripts\activate
```

Installer les dépendances :

```bash
pip install -r requirements.txt
```

Créer le fichier d'environnement :

```bash
cp .env.example .env
```

Sous Windows, copier manuellement `.env.example` vers `.env` si nécessaire.

Configurer ensuite les variables d'environnement adaptées à l'environnement utilisé.

---

## 2. Appliquer les migrations

```bash
python manage.py migrate
```

Créer un compte administrateur :

```bash
python manage.py createsuperuser
```

---

## 3. Données de démonstration

Une commande de seed peut être utilisée pour les environnements de développement ou de test :

```bash
python manage.py seed_data
```

Cette commande ne doit pas être utilisée aveuglément sur une base de production.

Les identifiants de développement ne doivent jamais être réutilisés en production.

---

# ⚛️ Configuration du frontend

Depuis la racine du projet :

```bash
cd frontend
```

Installer les dépendances :

```bash
npm install
```

Créer la configuration locale :

```bash
cp .env.example .env
```

Puis démarrer le serveur de développement :

```bash
npm run dev
```

Le frontend est alors généralement accessible sur :

```text
http://localhost:5173
```

L'API Django est généralement accessible sur :

```text
http://localhost:8000/api/v1/
```

---

# 🧪 Tests

## Tests backend

Depuis le dossier `sigai` :

```bash
python manage.py test
```

Vérifier également la configuration Django :

```bash
python manage.py check
```

Pour les vérifications de déploiement :

```bash
python manage.py check --deploy
```

---

## Tests frontend

Depuis le dossier `frontend` :

```bash
npm test
```

Build de production :

```bash
npm run build
```

---

# 🐳 Docker

Le projet fournit une configuration Docker destinée à séparer les environnements de développement et de production.

## Production

La configuration de production utilise notamment :

* Images multi-stage
* Utilisateurs non privilégiés
* Gunicorn pour Django
* Nginx pour le frontend
* Volumes nommés
* Réseaux Docker dédiés
* PostgreSQL non exposé directement
* Redis non exposé directement
* Capacités Linux réduites
* `no-new-privileges`
* Absence de bind mounts du code source en production

Démarrage :

```bash
docker compose up -d --build
```

Vérifier les conteneurs :

```bash
docker compose ps
```

Consulter les logs :

```bash
docker compose logs -f
```

---

## Développement avec Docker

Une configuration Compose dédiée au développement est également fournie :

```bash
docker compose -f docker-compose.dev.yml up --build
```

---

# 🚀 Déploiement

SIGAI est conçu pour pouvoir être déployé sur une infrastructure interne ou serveur d'entreprise.

Une architecture de production typique comprend :

```text
Internet / Réseau interne
          │
          ▼
     Firewall
          │
          ▼
   Reverse Proxy
    HTTPS / TLS
          │
          ▼
   SIGAI Frontend
          │
          ▼
     SIGAI API
       │    │
       │    ├── Redis
       │    │
       └────┴── PostgreSQL
```

Avant la mise en production, les éléments suivants doivent être configurés :

1. Secrets de production
2. PostgreSQL
3. Redis
4. Reverse proxy
5. TLS/HTTPS
6. Pare-feu
7. Sauvegardes
8. Monitoring
9. Centralisation des logs
10. Politique de restauration
11. Configuration correcte des proxies de confiance
12. Domaine ou adresse interne appropriée

---

# 🛡️ Sécurité en production

La configuration de développement ne doit pas être réutilisée telle quelle en production.

Avant le déploiement :

### Secrets

* Générer de nouveaux secrets
* Ne jamais utiliser les valeurs présentes dans `.env.example`
* Ne jamais committer `.env`
* Utiliser une solution de gestion des secrets lorsque cela est possible

### Base de données

* Utiliser PostgreSQL
* Ne pas exposer PostgreSQL publiquement
* Utiliser un compte applicatif avec des permissions limitées
* Mettre en place des sauvegardes régulières

### Redis

* Ne pas exposer Redis publiquement
* Utiliser une configuration adaptée à l'environnement
* Vérifier les règles réseau

### HTTPS

L'application doit être placée derrière un reverse proxy correctement configuré avec TLS.

### Proxy

La valeur de `TRUSTED_PROXY_COUNT` doit correspondre exactement à l'architecture réseau réelle.

Une mauvaise configuration pourrait affecter la détermination de l'adresse IP cliente et certains mécanismes de sécurité associés.

### Fichiers

Le répertoire `/media/` ne doit pas être exposé directement de manière à contourner les contrôles d'autorisation de Django.

### Sauvegardes

Prévoir au minimum :

* Sauvegarde PostgreSQL
* Sauvegarde des fichiers uploadés
* Test périodique de restauration

---

# 🔎 Vérifications de sécurité

Le projet comprend une pipeline CI destinée à automatiser plusieurs contrôles.

Les vérifications comprennent notamment :

```text
Backend tests
     │
     ├── Django checks
     ├── Security regression tests
     ├── pip-audit
     └── Bandit
     
Frontend
     │
     ├── npm audit
     ├── Build production
     └── Linting

Repository
     │
     └── Gitleaks

Container
     │
     ├── Docker build
     ├── Trivy
     └── Semgrep
```

La CI utilise des permissions GitHub limitées et les workflows sont conçus pour éviter d'exposer les secrets aux Pull Requests provenant de forks.

---

# 📈 État de la sécurité

Une phase supplémentaire de hardening a permis d'identifier et de corriger :

* **2 problèmes critiques**
* **4 problèmes élevés**
* **6 problèmes moyens**
* **0 problème faible**

Soit **12 findings supplémentaires corrigés** lors de cette phase.

Les principaux sujets traités comprennent :

* Autorisation des téléchargements de pièces jointes
* Serveurs de développement utilisés dans les Dockerfiles
* Gestion sécurisée des adresses IP derrière proxy
* Rate limiting partagé
* Account lockout
* Stockage sécurisé des secrets MFA
* Configuration CORS
* Clé de signature JWT indépendante
* Configuration de production Django
* Protection du seed de données
* Dépendances frontend inutilisées/vulnérables

Les détails des changements sont disponibles dans :

* `SECURITY.md`
* `SECURITY_CHANGES.md`
* `SECURITY_CHECKLIST.md`
* `THREAT_MODEL.md`

---

# ⚠️ Limites et risques résiduels

Le hardening réalisé améliore significativement la posture de sécurité du projet, mais ne constitue pas une garantie de sécurité absolue.

Les points suivants restent à traiter ou à vérifier avant une mise en production complète.

## Validation Docker

Les images et la stack Docker doivent être construites et exécutées dans un environnement disposant d'un véritable Docker daemon.

La configuration a été vérifiée statiquement, mais le runtime doit être validé sur l'infrastructure cible ou un environnement de préproduction.

---

## Trivy et Semgrep

Ces outils sont intégrés à la CI, mais leur exécution complète doit être confirmée lors d'un véritable run CI disposant des ressources nécessaires.

---

## Secrets MFA historiques

Les comptes ayant possiblement enregistré un secret MFA avant l'introduction du champ chiffré nécessitent une procédure de migration/ré-enregistrement appropriée.

Cette opération doit être effectuée avec précaution afin d'éviter toute perte d'accès.

---

## Analyse antivirus des fichiers

La validation des fichiers permet de réduire certains risques liés aux fichiers malformés ou déguisés.

Cependant, aucune analyse antivirus/malware dédiée n'est actuellement intégrée au pipeline d'upload.

Une solution telle que ClamAV ou un service d'analyse spécialisé peut être envisagée selon les exigences de l'infrastructure.

---

## Test d'intrusion

Aucun pentest indépendant n'a été réalisé dans le cadre de ce projet.

Avant une mise en production exposée à des utilisateurs ou réseaux non maîtrisés, un test d'intrusion indépendant est recommandé.

---

# 📚 Documentation de sécurité

Pour plus d'informations :

* `SECURITY.md` — Vue générale de la sécurité
* `SECURITY_CHANGES.md` — Historique des changements de sécurité
* `SECURITY_CHECKLIST.md` — Checklist de vérification
* `THREAT_MODEL.md` — Modèle de menace

Le projet s'appuie notamment sur les bonnes pratiques et recommandations de l'OWASP.

---

# 🔌 API

L'API REST est organisée sous le préfixe :

```text
/api/v1/
```

## Authentification

```text
POST /api/v1/auth/login/
POST /api/v1/auth/token/refresh/
POST /api/v1/auth/logout/
POST /api/v1/auth/password-reset/
GET  /api/v1/auth/me/
```

## Actifs

```text
GET    /api/v1/actifs/
POST   /api/v1/actifs/
GET    /api/v1/actifs/{id}/
PUT    /api/v1/actifs/{id}/
DELETE /api/v1/actifs/{id}/
```

Les permissions applicables dépendent du rôle de l'utilisateur et de son périmètre organisationnel.

---

# 👨‍💻 Développement

## Style de code

### Backend

Le code Python suit autant que possible les conventions :

* PEP 8
* Django best practices
* Django REST Framework conventions

### Frontend

Le frontend utilise :

* TypeScript
* ESLint
* React conventions
* Components réutilisables
* Validation côté client complétée par une validation côté serveur

---

# 🔄 CI/CD

Le dépôt contient une pipeline GitHub Actions permettant d'effectuer automatiquement plusieurs vérifications lors des changements du projet.

La pipeline couvre notamment :

* Tests backend
* Tests de sécurité
* Vérification Django
* Audit des dépendances Python
* Analyse Bandit
* Build frontend
* Audit npm
* Détection de secrets
* Build des images Docker
* Analyse des images avec Trivy
* Analyse avec Semgrep

La CI ne remplace pas une validation de sécurité indépendante.

---

# 📄 Licence

Ce projet est un logiciel propriétaire destiné à un usage institutionnel.

La reproduction, redistribution ou utilisation du projet doit être soumise aux autorisations applicables de l'organisation propriétaire.

---

# 🏢 Organisation

**Ministère du Tourisme, de l'Artisanat et de l'Économie Sociale et Solidaire**

**Direction des Systèmes d'Information (DSI)**

---

# 📞 Support

Pour toute question relative au projet ou à son déploiement, contacter l'équipe DSI selon les procédures internes de l'organisation.

---

# 📌 Version

**Version :** 1.0.0
**Statut :** Préparation au déploiement / Production Readiness
**Dernière mise à jour :** 2026

---

> **Note importante**
>
> La présence de contrôles de sécurité dans ce projet ne signifie pas que l'application est exempte de vulnérabilités. La sécurité dépend également de la configuration de l'infrastructure, du réseau, des secrets, des sauvegardes, du monitoring, du processus de déploiement et des contrôles opérationnels.
>
> Une validation de sécurité indépendante doit être réalisée avant une mise en production critique.

```

### Deux petites remarques avant de remplacer ton README

1. **Je n'ai pas remis `admin@ministere.ma / Admin@1234`**. Même si c'est un compte de seed, ça ne doit pas rester dans un README GitHub.

2. J'ai utilisé **"préparation au déploiement / Production Readiness"** plutôt que "Production Ready". C'est plus cohérent avec les éléments que Claude a lui-même identifiés : Docker runtime à tester, CI à exécuter réellement, migration MFA éventuelle, AV et pentest.

Tu peux donc remplacer directement ton ancien `README.md` par celui-ci.
```
