# API-Voyages

API REST développée avec **FastAPI** dans le cadre du projet Voyages.

Cette API permet de gérer les utilisateurs, les destinations, les thèmes, les ressources liées aux voyages ainsi que les simulations de voyage. Elle est destinée à être utilisée par un site web développé avec React, puis éventuellement par une application mobile utilisant Capacitor.

---

# 1. Choix technologique - FastAPI

## 1.1. Simplicité et rapidité de développement

FastAPI a été choisi pour sa simplicité et sa rapidité de développement. Grâce à la syntaxe claire de Python, il permet de créer des endpoints et de gérer les requêtes HTTP avec moins de code et une configuration moins complexe que Symfony.

Ce choix facilite également la maintenance du projet et permet d'ajouter de nouvelles fonctionnalités plus rapidement.

## 1.2. Documentation automatique de l'API

Un autre avantage important de FastAPI est la génération automatique de la documentation de l'API grâce à Swagger UI et ReDoc.

Cette fonctionnalité permet de consulter les différents endpoints, de visualiser les paramètres attendus et de tester directement les requêtes depuis une interface interactive.

Contrairement à Symfony, qui nécessite généralement l'ajout d'une extension comme NelmioApiDocBundle pour obtenir une documentation similaire, FastAPI intègre cette fonctionnalité nativement. Cela simplifie le développement et facilite les phases de test et de maintenance.

## 1.3. Validation automatique des données

FastAPI utilise Pydantic pour assurer la validation des données reçues par l'API.

Ce mécanisme permet de définir précisément les types et les formats des données attendues, de détecter automatiquement les erreurs et de retourner des réponses HTTP adaptées.

Ce choix permet de réduire la quantité de code nécessaire à la validation, de limiter les erreurs liées aux données incorrectes et de renforcer la fiabilité des échanges entre le client et le serveur.

## 1.4. Intégration avec l'écosystème Python

Le choix de FastAPI permet également de profiter de l'ensemble de l'écosystème Python et de ses nombreuses bibliothèques.

Cela offre davantage de possibilités pour faire évoluer le projet, notamment en intégrant des outils de traitement et d'analyse de données, des solutions d'automatisation ou encore des fonctionnalités d'intelligence artificielle.

Cette flexibilité représente un avantage pour les évolutions futures du projet, sans nécessiter de changement de langage ou de framework.

---

## 2. Organisation du projet

### 2.1. Organisation du travail

Le projet est réalisé individuellement, sans travail en binôme.

L'ensemble des étapes de développement est pris en charge par une seule personne :

- La conception de l'architecture de l'API.
- La création des modèles et de la structure de la base de données.
- Le développement des routes et des fonctionnalités.
- La gestion de l'authentification et des autorisations.
- La validation des données.
- La réalisation des tests.
- La rédaction de la documentation technique.

Cette organisation permet de conserver une vision globale du projet et d'assurer la cohérence entre ses différentes parties.

---

## 2.2. Organisation des fichiers

L'organisation principale du projet est la suivante :

```text
API-VOYAGES/
│
├── main.py              # Routes et logique principale de l'API
├── models.py            # Modèles des tables de la base de données
├── schemas.py           # Schémas Pydantic et validation des données
├── database.py          # Connexion et configuration de la base de données
├── security.py          # Authentification, JWT et gestion des mots de passe
│
├── requests.sh          # Script de tests des requêtes HTTP
├── requirements.txt     # Dépendances Python
│
├── .env                 # Variables d'environnement (non versionné)
├── .env.example         # Exemple de configuration
├── .gitignore           # Fichiers ignorés par Git
│
└── voyages.db           # Base SQLite utilisée en développement
```

Cette organisation sépare les responsabilités du projet :

- `main.py` contient les routes et le traitement des requêtes.
- `models.py` définit les tables et les relations entre les données.
- `schemas.py` définit les données acceptées et retournées par l'API.
- `database.py` gère la connexion à la base de données.
- `security.py` regroupe les fonctions liées à la sécurité.

---

# 3. Installation en environnement de développement

## 3.1. Prérequis

Avant d'installer le projet, il faut disposer des éléments suivants :

- Python 3.10 ou supérieur.
- pip, pour installer les dépendances Python.
- Git, pour récupérer le projet.
- Un terminal (PowerShell, CMD ou Git Bash).
- Un éditeur de code, par exemple Visual Studio Code.

## 3.2. Récupération du projet

Cloner le dépôt Git :

```bash
git clone URL_DU_DEPOT
```

Se placer ensuite dans le dossier du projet :

```bash
cd API-VOYAGES
```

Remplacer `URL_DU_DEPOT` par l'adresse réelle du dépôt Git.

## 3.3. Création de l'environnement virtuel

Créer un environnement virtuel Python :

```bash
python -m venv .venv
```

L'activer sous Windows avec PowerShell :

```powershell
.venv\Scripts\Activate.ps1
```

Ou avec Git Bash :

```bash
source .venv/Scripts/activate
```

L'environnement virtuel permet d'isoler les dépendances du projet de celles installées globalement sur l'ordinateur.

## 3.4. Installation des dépendances

Mettre pip à jour :

```bash
python -m pip install --upgrade pip
```

Installer les dépendances :

```bash
pip install -r requirements.txt
```

## 3.5. Configuration des variables d'environnement

À la racine du projet, copier le fichier `.env.example` et le renommer en `.env`.

Sous PowerShell :

```powershell
Copy-Item .env.example .env
```

Sous Git Bash :

```bash
cp .env.example .env
```

Le fichier `.env` contient les paramètres nécessaires au fonctionnement de l'application :

```env
DATABASE_URL=sqlite:///./voyages.db

JWT_SECRET=REMPLACER_PAR_UNE_CLE_SECRETE
IP_HASH_SECRET=REMPLACER_PAR_UNE_CLE_SECRETE_DE_32_CARACTERES_MINIMUM

MANAGER_LOGIN=admin_test
MANAGER_PASSWORD=ExempleAdmin123456
MANAGER_NAME=Administrateur
MANAGER_EMAIL=admin@example.com
```

**Important :**
- Les clés secrètes doivent être remplacées par de vraies valeurs aléatoires.
- Le mot de passe du compte gestionnaire doit respecter les règles de sécurité du projet.
- Le fichier `.env` ne doit jamais être envoyé sur Git.
- Le fichier `.env.example` sert uniquement de modèle de configuration.

En développement, SQLite est utilisé par défaut. La configuration MySQL prévue pour la production devra être adaptée à l'environnement du serveur.

## 3.6. Lancement de l'API

Une fois les dépendances installées et le fichier `.env` configuré, lancer le serveur avec :

```bash
uvicorn main:app --reload
```

L'option `--reload` permet de redémarrer automatiquement le serveur lorsqu'un fichier Python est modifié.

L'API est alors accessible à l'adresse :

```text
http://127.0.0.1:8000
```

La documentation interactive est disponible ici :

- Swagger UI : http://127.0.0.1:8000/docs
- ReDoc : http://127.0.0.1:8000/redoc
- OpenAPI JSON : http://127.0.0.1:8000/openapi.json

---

# 4. Comptes de test

Les comptes de test permettent de vérifier les différentes fonctionnalités de l'API avec plusieurs niveaux d'autorisation.

## 4.1. Compte membre

Un compte membre peut être créé directement depuis l'API avec la route :

```http
POST /users
```

Exemple de données :

```json
{
  "nom": "Testeur",
  "email": "testeur@example.com",
  "login": "testeur",
  "password": "Testeur123456"
}
```

Ce compte permet de tester :

- La connexion à l'API.
- La consultation et la modification du profil.
- La modification du mot de passe.
- La création de simulations détaillées.
- La consultation des simulations personnelles.
- L'envoi d'une simulation.

## 4.2. Compte gestionnaire

Le compte gestionnaire est créé automatiquement au démarrage de l'application à partir des variables définies dans le fichier `.env`.

Exemple de configuration :

```env
MANAGER_LOGIN=admin_test
MANAGER_PASSWORD=ExempleAdmin123456
MANAGER_NAME=Administrateur
MANAGER_EMAIL=admin@example.com
```

Ce compte permet de tester les fonctionnalités réservées à la gestion :

- L'ajout, la modification et la suppression des ressources.
- La consultation des simulations des membres.
- Le changement de statut des simulations.
- La consultation de l'historique des statuts.
- La consultation des visiteurs ayant accepté d'être recontactés.
- La modification des rôles des membres.

**Attention :** ces identifiants sont uniquement des exemples pour le développement local. Ils ne doivent pas être utilisés en production.

---

## 5. Lancement des tests

Les tests permettent de vérifier le bon fonctionnement des différentes routes et de détecter les erreurs lors des modifications du projet.

### 5.1. Tests manuels avec Swagger

La première possibilité consiste à utiliser Swagger UI :

`http://127.0.0.1:8000/docs`

Cette interface permet de sélectionner une route, de renseigner les paramètres nécessaires et d'envoyer une requête directement à l'API.

Pour tester les routes protégées :

1. Se connecter avec un compte membre ou gestionnaire via `POST /login`.
2. Récupérer le token JWT retourné.
3. Cliquer sur le bouton `Authorize` dans Swagger.
4. Renseigner le token.
5. Tester les routes nécessitant une authentification.

### 5.2. Tests avec le script requests.sh

Le projet contient un script `requests.sh` permettant d'automatiser plusieurs requêtes HTTP.

Ce script permet notamment de vérifier :

- La création et la connexion d'un utilisateur.
- L'accès aux routes protégées.
- La création d'une simulation rapide.
- La création et la consultation d'une simulation détaillée.
- L'envoi d'une simulation.
- Les fonctionnalités réservées au gestionnaire.
- La modification des statuts et la consultation de leur historique.

Pour l'exécuter, ouvrir Git Bash à la racine du projet et lancer :

```bash
bash requests.sh
```

Le script peut créer des données dans la base de développement. Il est donc préférable de l'exécuter sur une base de test.

### 5.3. Tests automatisés avec Pytest

Le projet possède un dossier `tests/` contenant les tests automatisés de l'API.

Les tests utilisent Pytest pour vérifier le comportement des différentes fonctionnalités et détecter les régressions après une modification du code.

Pour installer les dépendances nécessaires :

```bash
pip install pytest httpx
```

Pour lancer l'ensemble des tests depuis la racine du projet :

```bash
pytest
```

Pour afficher le détail de chaque test exécuté :

```bash
pytest -v
```

Pour obtenir un résumé plus détaillé des résultats :

```bash
pytest -v --tb=short
```

Les tests doivent être exécutés dans l'environnement virtuel du projet. Il est également recommandé de vérifier que leur configuration utilise une base de test et ne modifie pas les données de développement ou de production.

---

# 6. Sécurité et bonnes pratiques

Quelques règles doivent être respectées lors du développement :

- Ne jamais publier le fichier `.env`.
- Ne jamais enregistrer les mots de passe en clair dans la base de données.
- Utiliser les tokens JWT pour accéder aux routes protégées.
- Vérifier les rôles et les autorisations avant d'exécuter une action réservée.
- Valider les données reçues par l'API.
- Ne pas exposer les informations sensibles dans les réponses HTTP.
- Effectuer les tests sur une base de développement.
- Vérifier les modifications de la base de données avant de les déployer.

---

# 7. Évolutions prévues

Plusieurs améliorations peuvent être apportées au projet :

- Migration de SQLite vers MySQL pour l'environnement de production.
- Mise en place de migrations de base de données avec Alembic.
- Généralisation de la pagination sur les routes de consultation.
- Configuration des origines autorisées avec CORS pour le client React et l'application mobile.
- Mise en place d'une gestion du renouvellement des tokens si nécessaire.
- Développement et automatisation d'une suite de tests complète.
- Amélioration de la documentation avec des exemples précis de requêtes et de réponses.

---

# 8. Informations complémentaires

Pour toute modification de l'API, il est recommandé de consulter les fichiers concernés avant d'intervenir :

- `main.py` pour ajouter ou modifier une route.
- `schemas.py` pour modifier les données acceptées ou retournées.
- `models.py` pour modifier la structure des tables.
- `database.py` pour modifier la configuration de la base de données.
- `security.py` pour intervenir sur l'authentification et la sécurité.

Après chaque modification, il est important de relancer l'API et de vérifier le fonctionnement des routes concernées avec Swagger ou les scripts de test.