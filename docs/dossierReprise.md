# DOSSIER DE REPRISE
## API VOYAGES SUR MESURE
**Projet BTS SIO SLAM — API FastAPI**

---

# 1. Présentation du projet

## 1.1. Objectif de l'API

L'API VOYAGES permet de gérer les demandes de voyages sur mesure pour les utilisateurs et la gérante de l'entreprise.

Elle constitue une interface entre le site Internet, la future application mobile et la base de données.

Elle permet notamment de :

- Créer et gérer des comptes utilisateurs.
- Authentifier les membres.
- Consulter les destinations et les ressources disponibles.
- Créer des simulations de voyages rapides ou détaillées.
- Consulter et modifier ses propres simulations.
- Suivre l'évolution des demandes.
- Permettre à la gérante de traiter les demandes.
- Consulter l'historique des changements de statut.
- Gérer les ressources utilisées dans les simulations.

## 1.2. Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python | Langage de programmation |
| FastAPI | Framework de développement de l'API |
| SQLAlchemy | Communication avec la base de données |
| SQLite | Base utilisée dans la configuration de développement actuelle |
| MySQL | Base prévue pour le déploiement selon le cahier des charges |
| Pydantic | Validation des données |
| JWT | Authentification |
| PyJWT | Création et vérification des jetons |
| pwdlib / Argon2 | Hachage des mots de passe |
| Uvicorn | Serveur d'exécution de l'API |
| Docker | Conteneurisation possible du projet |

---

# 2. Démarrer le projet

## 2.1. Prérequis

Pour lancer le projet en développement, il faut disposer de :

- Python 3.
- pip.
- Git.
- Un terminal.
- Un éditeur de code, par exemple Visual Studio Code.

Pour la configuration actuelle, SQLite permet de lancer le projet sans installer de serveur MySQL.

## 2.2. Récupération du projet

Cloner le dépôt Git :

```bash
git clone ADRESSE_DU_DEPOT_GIT
```

Accéder au dossier :

```bash
cd API-VOYAGES
```

## 2.3. Création de l'environnement virtuel

Sous Windows :

```bash
python -m venv .venv
```

Activer l'environnement :

```bash
.venv\Scripts\activate
```

Sous Linux :

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 2.4. Installation des dépendances

Installer les bibliothèques nécessaires :

```bash
pip install -r requirements.txt
```

Les versions des dépendances doivent être fixées dans `requirements.txt` pour garantir une installation reproductible.

## 2.5. Configuration du fichier .env

Créer un fichier `.env` à la racine du projet.

Exemple de configuration de développement :

```env
DATABASE_URL=sqlite:///./voyages.db

JWT_SECRET=UNE_CLE_SECRETE_DE_DEVELOPPEMENT

IP_HASH_SECRET=UNE_AUTRE_CLE_SECRETE_DE_DEVELOPPEMENT

MANAGER_LOGIN=admin_test
MANAGER_PASSWORD=AdminTest123456
MANAGER_NAME=Administrateur Test
MANAGER_EMAIL=admin@test.fr
```

Les valeurs ci-dessus sont des exemples. Il faut utiliser de vraies clés secrètes, même en développement.

Le fichier `.env` ne doit jamais être envoyé sur GitHub.

Le fichier `.env.example` contient uniquement des valeurs fictives et sert de modèle de configuration.

## 2.6. Lancement de l'API

Lancer le serveur :

```bash
uvicorn main:app --reload
```

L'API est alors accessible à l'adresse :

```text
http://127.0.0.1:8000
```

Documentation interactive :

```text
http://127.0.0.1:8000/docs
```

Documentation alternative :

```text
http://127.0.0.1:8000/redoc
```

Fichier OpenAPI :

```text
http://127.0.0.1:8000/openapi.json
```

## 2.7. Création des données de test

Au démarrage, le projet crée les tables nécessaires avec SQLAlchemy et appelle la fonction de création du compte gérante.

Le compte gérante est configuré avec les variables `MANAGER_LOGIN`, `MANAGER_PASSWORD`, `MANAGER_NAME` et `MANAGER_EMAIL`.

Pour effectuer les tests fonctionnels, utiliser le script :

```text
requests.sh
```

Ce script permet notamment de :

- Créer le compte `testeur`.
- Se connecter en tant que membre.
- Se connecter en tant que gérante.
- Créer des ressources.
- Créer une simulation rapide.
- Créer une simulation détaillée.
- Modifier et envoyer une simulation.
- Modifier son statut en tant que gérante.
- Consulter son historique.

**Attention :** le script crée de nouvelles données à chaque exécution. Il ne faut pas l'exécuter sur une base de production.

---

# 3. Utiliser l'API

## 3.1. Authentification

L'API utilise des jetons JWT pour identifier les utilisateurs.

### Création d'un compte

Route :

```http
POST /users
```

Exemple de requête :

```json
{
  "nom": "Jean Dupont",
  "email": "jean@example.com",
  "login": "jeandupont",
  "password": "MotDePasse123"
}
```

Exemple de réponse indicative :

```json
{
  "id": 1,
  "nom": "Jean Dupont",
  "email": "jean@example.com",
  "login": "jeandupont",
  "role": "membre"
}
```

### Connexion

Route :

```http
POST /login
```

Exemple de requête :

```json
{
  "login": "jeandupont",
  "password": "MotDePasse123"
}
```

Exemple de réponse :

```json
{
  "access_token": "JETON_JWT",
  "token_type": "bearer"
}
```

### Utilisation du jeton

Pour accéder à une route protégée, ajouter le jeton dans l'en-tête HTTP :

```http
Authorization: Bearer JETON_JWT
```

Exemple avec curl :

```bash
curl -X GET http://127.0.0.1:8000/profile \
-H "Authorization: Bearer JETON_JWT"
```

Le jeton doit être conservé par le client et transmis à chaque requête nécessitant une authentification.

Un jeton invalide, expiré ou absent entraîne un refus d'accès.

---

# 4. Catalogue des routes

Les exemples de réponses ci-dessous sont illustratifs. Les champs exacts doivent être confirmés dans les schémas de réponse et dans `/openapi.json`.

## 4.1. Routes générales

| Méthode | Route | Authentification | Description |
|---|---|---|---|
| GET | `/` | Non | Message d'accueil de l'API |

Exemple :

```http
GET /
```

## 4.2. Gestion des utilisateurs

| Méthode | Route | Authentification | Description |
|---|---|---|---|
| POST | `/users` | Non | Créer un compte |
| POST | `/login` | Non | Se connecter |
| GET | `/profile` | Oui | Consulter son profil |
| PUT | `/profile` | Oui | Modifier son profil |
| PUT | `/profile/password` | Oui | Modifier son mot de passe |

Exemple de modification du profil :

```http
PUT /profile
Authorization: Bearer JETON_JWT
Content-Type: application/json
```

```json
{
  "nom": "Jean Dupont",
  "email": "jean.nouveau@example.com"
}
```

Exemple de modification du mot de passe :

```http
PUT /profile/password
Authorization: Bearer JETON_JWT
Content-Type: application/json
```

```json
{
  "old_password": "AncienMotDePasse123",
  "new_password": "NouveauMotDePasse123"
}
```

## 4.3. Gestion des ressources

Les ressources sont accessibles publiquement en lecture. Leur création, modification et suppression sont réservées à la gérante.

| Méthode | Route | Authentification | Description |
|---|---|---|---|
| GET | `/destinations` | Non | Lister les destinations |
| POST | `/destinations` | Gérante | Créer une destination |
| PUT | `/destinations/{id}` | Gérante | Modifier une destination |
| DELETE | `/destinations/{id}` | Gérante | Supprimer une destination |
| GET | `/themes` | Non | Lister les thèmes |
| POST | `/themes` | Gérante | Créer un thème |
| PUT | `/themes/{id}` | Gérante | Modifier un thème |
| DELETE | `/themes/{id}` | Gérante | Supprimer un thème |
| GET | `/activities` | Non | Lister les activités |
| POST | `/activities` | Gérante | Créer une activité |
| PUT | `/activities/{id}` | Gérante | Modifier une activité |
| DELETE | `/activities/{id}` | Gérante | Supprimer une activité |
| GET | `/logements` | Non | Lister les logements |
| POST | `/logements` | Gérante | Créer un logement |
| PUT | `/logements/{id}` | Gérante | Modifier un logement |
| DELETE | `/logements/{id}` | Gérante | Supprimer un logement |
| GET | `/transports` | Non | Lister les transports |
| POST | `/transports` | Gérante | Créer un transport |
| PUT | `/transports/{id}` | Gérante | Modifier un transport |
| DELETE | `/transports/{id}` | Gérante | Supprimer un transport |
| GET | `/types-sejour` | Non | Lister les types de séjour |
| POST | `/types-sejour` | Gérante | Créer un type de séjour |
| PUT | `/types-sejour/{id}` | Gérante | Modifier un type de séjour |
| DELETE | `/types-sejour/{id}` | Gérante | Supprimer un type de séjour |
| GET | `/voyageurs` | Non | Lister les types de voyageurs |
| POST | `/voyageurs` | Gérante | Créer un type de voyageur |
| PUT | `/voyageurs/{id}` | Gérante | Modifier un type de voyageur |
| DELETE | `/voyageurs/{id}` | Gérante | Supprimer un type de voyageur |

### Exemple : création d'une destination

```http
POST /destinations
Authorization: Bearer JETON_GERANTE
Content-Type: application/json
```

```json
{
  "ville": "Rome",
  "region": "Latium"
}
```

Exemple de réponse indicative :

```json
{
  "id": 2,
  "ville": "Rome",
  "region": "Latium"
}
```

## 4.4. Gestion des simulations

| Méthode | Route | Authentification | Description |
|---|---|---|---|
| POST | `/simulations-rapides` | Non | Créer une simulation rapide |
| POST | `/simulations` | Oui | Créer une simulation détaillée |
| GET | `/simulations` | Oui | Lister ses simulations |
| GET | `/simulations/{id}` | Oui | Consulter une simulation |
| PUT | `/simulations/{id}` | Oui | Modifier une simulation |
| POST | `/simulations/{id}/envoyer` | Oui | Envoyer une simulation |

### Simulation rapide

Exemple :

```http
POST /simulations-rapides
Content-Type: application/json
```

```json
{
  "id_destination": 1,
  "budget": 800,
  "duree_jours": 4,
  "consentement": false
}
```

La simulation rapide peut être créée sans compte utilisateur.

Si l'utilisateur fournit un e-mail ou un numéro de téléphone, il doit également donner son consentement.

La réponse contient un identifiant et un code de reprise communiqué une seule fois à l'utilisateur. Seule son empreinte est conservée en base.

### Simulation détaillée

Exemple de requête :

```http
POST /simulations
Authorization: Bearer JETON_JWT
Content-Type: application/json
```

```json
{
  "budget": 1200,
  "date_depart": "2027-01-15",
  "date_retour": "2027-01-22",
  "flexibilite_dates": 3,
  "ville_depart": "Agen",
  "ville_retour": "Agen",
  "id_destination": 1,
  "id_theme": 1,
  "id_logement": 1,
  "id_transport": 1,
  "id_type_sejour": 1,
  "besoin_specifique": "Aucun",
  "attentes": "Découverte et visites",
  "animaux": false,
  "destinations": [
    {
      "id_destination": 1,
      "priorite": 1
    }
  ],
  "themes": [1],
  "activities": [1],
  "participants": [
    {
      "id_voyageur": 1,
      "nbre_voyageur": 2
    }
  ]
}
```

La simulation est créée avec le statut `Brouillon`.

### Envoi d'une simulation

```http
POST /simulations/1/envoyer
Authorization: Bearer JETON_JWT
```

Cette opération fait passer la simulation du statut `Brouillon` au statut `En attente`.

### Consultation d'une simulation

```http
GET /simulations/1
Authorization: Bearer JETON_JWT
```

Un utilisateur ne peut consulter que ses propres simulations.

## 4.5. Routes administrateur

Ces routes sont réservées à la gérante.

| Méthode | Route | Description |
|---|---|---|
| GET | `/admin/simulations` | Lister les simulations |
| PUT | `/admin/simulations/{id}/statut` | Modifier le statut |
| GET | `/admin/simulations/{id}/historique` | Consulter l'historique |
| GET | `/admin/visiteurs-a-rappeler` | Consulter les visiteurs ayant donné leur consentement |
| PATCH | `/admin/membres/{id}/role` | Modifier le rôle d'un membre |

### Modification d'un statut

```http
PUT /admin/simulations/1/statut
Authorization: Bearer JETON_GERANTE
Content-Type: application/json
```

```json
{
  "statut": "En discussion"
}
```

Les transitions autorisées sont :

```text
Brouillon
    |
    v
En attente
    |
    v
En discussion
    |
    v
Devis envoyé
    |
    v
Clôturée
```

Les changements de statut sont enregistrés dans la table `historique_statut`.

### Modification d'un rôle

```http
PATCH /admin/membres/1/role
Authorization: Bearer JETON_GERANTE
Content-Type: application/json
```

```json
{
  "role": "membre"
}
```

Les rôles disponibles sont :

- `membre`
- `gerante`
- `desactive`

---

# 5. Format des erreurs

L'API utilise les codes HTTP standards pour signaler le résultat des opérations.

| Code HTTP | Signification | Exemple |
|---|---|---|
| 200 | Succès | Consultation réussie |
| 201 | Création réussie | Utilisateur créé |
| 400 | Requête incorrecte | Identifiants en double |
| 401 | Non authentifié | Jeton absent ou invalide |
| 403 | Accès interdit | Membre sur une route gérante |
| 404 | Ressource introuvable | Simulation inexistante ou étrangère |
| 409 | Conflit | Simulation déjà envoyée |
| 422 | Données invalides | Budget incorrect |
| 429 | Trop de requêtes | Limitation de débit |
| 500 | Erreur interne | Erreur serveur |

Exemple de réponse de validation :

```json
{
  "detail": [
    {
      "type": "greater_than",
      "loc": ["body", "budget"],
      "msg": "Input should be greater than 0",
      "input": -100
    }
  ]
}
```

Le format exact dépend de l'erreur rencontrée.

Le client mobile doit gérer les erreurs HTTP et ne pas supposer que toutes les réponses sont des réponses positives.

---

# 6. Pagination

La pagination permet de récupérer progressivement les données au lieu de télécharger toute la base.

Elle est particulièrement importante pour une application mobile, afin de limiter la consommation de données et d'améliorer les temps de chargement.

Les routes de consultation des simulations personnelles et des simulations administrateur disposent d'une pagination.

Exemple :

```http
GET /simulations?skip=0&limit=10
Authorization: Bearer JETON_JWT
```

Paramètres :

| Paramètre | Description |
|---|---|
| `skip` | Nombre d'éléments à ignorer |
| `limit` | Nombre maximum d'éléments à récupérer |

Exemple de page suivante :

```http
GET /simulations?skip=10&limit=10
Authorization: Bearer JETON_JWT
```

**Point à compléter :** la pagination doit être généralisée à toutes les routes de liste, notamment les destinations, thèmes, activités, logements, transports et types de voyageurs, avant de considérer cette exigence comme terminée.

---

# 7. Organisation du code

L'organisation actuelle du projet repose principalement sur les fichiers suivants.

| Fichier | Responsabilité |
|---|---|
| `main.py` | Point d'entrée, création de l'application et routes HTTP |
| `models.py` | Définition des tables et relations SQLAlchemy |
| `schemas.py` | Validation des données et schémas de réponse |
| `database.py` | Connexion à la base de données et sessions SQLAlchemy |
| `security.py` | Hachage des mots de passe, JWT et vérification des jetons |
| `.env` | Configuration et secrets locaux |
| `.env.example` | Exemple de configuration sans secrets réels |
| `requirements.txt` | Dépendances Python |
| `Dockerfile` | Construction de l'image Docker, si utilisé |
| `compose.yaml` | Configuration des services Docker, si utilisée |
| `requests.sh` | Tests manuels des routes |

## 7.1. Ajouter une nouvelle route

Pour ajouter une route :

1. Définir les données attendues dans `schemas.py`.
2. Définir ou réutiliser le modèle dans `models.py`.
3. Ajouter la route dans `main.py`.
4. Ajouter les contrôles d'authentification et d'autorisation nécessaires.
5. Ajouter les tests correspondants.
6. Vérifier la documentation générée dans `/docs`.

Exemple de principe :

```python
@app.get("/exemple")
def exemple():
    return {"message": "Route exemple"}
```

Une route réelle doit également définir les contrôles d'accès, la validation des données et la gestion des erreurs adaptés à son utilisation.

---

# 8. Règles de sécurité

Les règles de sécurité sont principalement réparties entre `security.py`, `schemas.py` et `main.py`.

| Fichier | Règles principales |
|---|---|
| `security.py` | Hachage des mots de passe, création et vérification des JWT |
| `schemas.py` | Validation des entrées, types, bornes et valeurs autorisées |
| `main.py` | Contrôle des rôles, propriété des ressources et limitation de débit |
| `.env` | Stockage des clés secrètes et identifiants de configuration |
| `database.py` | Connexion à la base de données |

### Pourquoi ces règles existent-elles ?

- Le JWT permet de vérifier l'identité de l'utilisateur.
- Le contrôle des rôles empêche un membre d'effectuer des opérations réservées à la gérante.
- Le contrôle de propriété empêche un utilisateur de consulter les simulations d'un autre.
- Pydantic empêche l'envoi de données incorrectes.
- SQLAlchemy permet d'utiliser des requêtes paramétrées.
- Le hachage protège les mots de passe en base.
- La limitation de débit réduit les tentatives abusives.
- Le consentement protège les coordonnées fournies dans les simulations rapides.

---

# 9. Base de données

## 9.1. Tables utilisées

La base de données contient les principales tables suivantes :

| Table | Rôle |
|---|---|
| `utilisateur` | Comptes des membres et de la gérante |
| `destination` | Destinations disponibles |
| `theme` | Thèmes de voyage |
| `logement` | Types de logement |
| `transport` | Types de transport |
| `type_sejours` | Types de séjour |
| `type_activite` | Types d'activité |
| `voyageur` | Types de voyageurs |
| `simulation` | Demandes de voyages détaillées |
| `inclu_type` | Associations entre simulations et activités |
| `inclu_voyageur` | Participants des simulations |
| `simulation_rapide` | Demandes anonymes rapides |
| `simulation_destination` | Destinations associées aux simulations |
| `simulation_theme` | Thèmes associés aux simulations |
| `historique_statut` | Historique des changements de statut |

## 9.2. Éléments ajoutés et leur utilité

### Gestion des utilisateurs

La table `utilisateur` contient les informations nécessaires à l'authentification et à la gestion des rôles.

Des champs supplémentaires permettent notamment de suivre les tentatives de connexion et les éventuels blocages temporaires.

### Gestion des simulations rapides

La table `simulation_rapide` permet d'enregistrer une demande sans création de compte.

Elle contient notamment un code de reprise haché et une empreinte de l'adresse IP.

### Gestion des destinations et des thèmes

Les tables d'association permettent de rattacher plusieurs destinations et plusieurs thèmes à une simulation.

Elles permettent de conserver les priorités des destinations choisies.

### Historique des statuts

La table `historique_statut` conserve les changements de statut effectués par la gérante.

Elle permet de suivre le traitement d'une demande.

## 9.3. Effet sur le site Internet existant

L'API constitue une nouvelle couche applicative indépendante.

En principe, son installation ne doit pas modifier le fonctionnement du site existant.

Cependant, si le site et l'API utilisent une même base MySQL, il faut vérifier les noms de tables, les relations, les contraintes et les éventuelles migrations avant toute installation.

Aucune modification de la base existante ne doit être appliquée sans sauvegarde préalable.

---

# 10. Limites et points à revoir

Les éléments suivants doivent être connus de l'équipe qui reprend le projet.

| Élément | Situation |
|---|---|
| Base SQLite | Utilisée dans la configuration actuelle de développement |
| Base MySQL | À intégrer avant le déploiement prévu |
| Migrations Alembic | À mettre en place |
| Pagination des ressources | À généraliser à toutes les listes |
| CORS configurable | À vérifier et compléter pour le site et le mobile |
| Renouvellement des JWT | Pas encore prévu dans les routes connues |
| Documentation des routes | Générée automatiquement par FastAPI, à compléter avec les exemples et les règles métier |
| Tests automatisés | À maintenir et compléter |
| Déploiement serveur | Dépend des caractéristiques de l'hébergement de la cliente |
| Logs de sécurité | À compléter et vérifier |

### 10.1. Modification d'une simulation

La route `PUT /simulations/{id}` permet actuellement de modifier les champs principaux d'une simulation.

Elle ne met pas à jour les associations avec les destinations, thèmes, activités et participants. Elle ne modifie pas non plus `flexibilite_dates`.

Ce comportement devra être pris en compte lors de la reprise du projet.

### 10.2. Renouvellement des jetons

L'API utilise actuellement des jetons JWT d'accès.

Un mécanisme de renouvellement avec un jeton de rafraîchissement devra être étudié pour les futures applications mobiles.

### 10.3. Déploiement

Les caractéristiques du serveur de la cliente ne sont pas encore connues.

L'équipe devra confirmer la possibilité d'exécuter Python et FastAPI, d'installer un service permanent et de configurer un proxy inverse.

---

# 11. Préparation de l'application mobile

L'application mobile est prévue en plusieurs étapes :

1. Développement d'une PWA avec React.
2. Transformation en application Android et iOS avec Capacitor.

L'API doit servir de point d'accès commun à ces applications.

## 11.1. Configuration CORS

CORS doit permettre uniquement aux origines autorisées de communiquer avec l'API.

Lors du développement de la PWA, l'origine de développement React devra être ajoutée à la liste blanche.

En production, l'origine réelle de l'application web devra être ajoutée.

Exemple de principe :

```python
origins = [
    "https://www.domaine.fr",
    "https://app.domaine.fr"
]
```

Les origines réelles devront être confirmées avec l'équipe mobile.

Il ne faut pas utiliser `*` comme origine autorisée.

Pour Capacitor, les origines utilisées par les applications natives devront être vérifiées selon leur mode de communication avec l'API.

## 11.2. Durée de vie des jetons

Le jeton JWT d'accès doit avoir une durée de vie courte.

L'équipe mobile devra prévoir :

- Le stockage sécurisé du jeton.
- La gestion de son expiration.
- La déconnexion lorsque le jeton n'est plus valide.
- Le renouvellement des jetons, lorsque ce mécanisme sera ajouté à l'API.

Le stockage d'un jeton dans un emplacement non sécurisé doit être évité.

## 11.3. Routes utiles par écran

### Écran de connexion

Routes utilisées :

```text
POST /login
POST /users
```

Fonctionnalités :
- Connexion.
- Création d'un compte.
- Récupération du jeton JWT.

### Écran d'accueil du membre

Routes utilisées :

```text
GET /profile
GET /simulations
```

Fonctionnalités :
- Affichage des informations du membre.
- Affichage de ses simulations.
- Consultation de ses demandes en cours.

### Écran de création d'un voyage

Routes utilisées :

```text
GET /destinations
GET /themes
GET /activities
GET /logements
GET /transports
GET /types-sejour
GET /voyageurs
POST /simulations
POST /simulations-rapides
```

Fonctionnalités :
- Affichage des destinations.
- Sélection des thèmes et activités.
- Choix du transport et du logement.
- Définition du budget et des dates.
- Création d'une simulation.

### Écran de suivi d'une demande

Routes utilisées :

```text
GET /simulations
GET /simulations/{id}
```

Fonctionnalités :
- Affichage de la liste des demandes.
- Consultation du détail d'une demande.
- Suivi de son statut.

### Écran du profil

Routes utilisées :

```text
GET /profile
PUT /profile
PUT /profile/password
```

Fonctionnalités :
- Consultation des informations personnelles.
- Modification du profil.
- Modification du mot de passe.

### Espace de gestion de la gérante

Routes utilisées :

```text
GET /admin/simulations
PUT /admin/simulations/{id}/statut
GET /admin/simulations/{id}/historique
GET /admin/visiteurs-a-rappeler
PATCH /admin/membres/{id}/role
```

Fonctionnalités :
- Consultation des demandes.
- Traitement des simulations.
- Modification des statuts.
- Consultation de l'historique.
- Gestion des rôles des membres.
- Consultation des visiteurs ayant donné leur consentement.

---

# 12. Bonnes pratiques pour l'équipe de reprise

L'équipe chargée de la reprise doit respecter les règles suivantes :

1. Ne jamais modifier directement la base de production sans sauvegarde.
2. Ne jamais envoyer de secrets dans le dépôt Git.
3. Ne pas supprimer les contrôles d'accès lors de l'ajout de nouvelles routes.
4. Conserver les règles de validation des schémas Pydantic.
5. Ajouter des tests pour chaque nouvelle fonctionnalité.
6. Mettre à jour la documentation OpenAPI après toute modification des routes.
7. Vérifier la compatibilité avec la PWA et les applications mobiles.
8. Conserver la séparation entre les droits des membres et ceux de la gérante.
9. Prévoir des migrations pour toute évolution de la base de données.
10. Tester les modifications dans un environnement de développement avant la production.

---

# 13. Checklist de reprise

## Installation

- [ ] Récupérer le dépôt Git.
- [ ] Installer Python.
- [ ] Créer l'environnement virtuel.
- [ ] Installer les dépendances.
- [ ] Créer le fichier `.env`.
- [ ] Lancer l'API.
- [ ] Vérifier `/docs`.
- [ ] Créer les données de test.
- [ ] Exécuter `requests.sh`.

## Utilisation

- [ ] Comprendre l'authentification JWT.
- [ ] Savoir transmettre le jeton.
- [ ] Comprendre les erreurs HTTP.
- [ ] Connaître les routes utilisateurs.
- [ ] Connaître les routes des ressources.
- [ ] Connaître les routes des simulations.
- [ ] Connaître les routes administrateur.
- [ ] Comprendre la pagination.

## Compréhension technique

- [ ] Identifier le rôle de chaque fichier.
- [ ] Comprendre les modèles SQLAlchemy.
- [ ] Comprendre les schémas Pydantic.
- [ ] Comprendre les règles de sécurité.
- [ ] Comprendre les relations entre les tables.
- [ ] Connaître les limites actuelles.

## Préparation mobile

- [ ] Configurer les origines CORS.
- [ ] Vérifier la durée de vie des JWT.
- [ ] Prévoir le stockage sécurisé des jetons.
- [ ] Étudier le renouvellement des jetons.
- [ ] Associer les routes aux écrans.
- [ ] Vérifier la pagination des listes.
- [ ] Tester les échanges avec React.
- [ ] Tester l'intégration avec Capacitor.

---

# Conclusion

L'API VOYAGES constitue la base technique de la future application mobile et permet de centraliser les fonctionnalités liées à la gestion des voyages sur mesure.

Ce dossier fournit à l'équipe chargée de la reprise les informations nécessaires pour installer, comprendre, tester et faire évoluer le projet.

Les points restant à finaliser, notamment la migration vers MySQL, la pagination complète, CORS et le renouvellement des jetons, devront être traités avant ou pendant le développement mobile.

La documentation OpenAPI et ce dossier devront être maintenus à jour afin de garantir une bonne communication entre l'équipe qui développe l'API et celle qui développe les applications clientes.