# GUIDE DE DÉPLOIEMENT — API VOYAGES

## 1. Objectif du déploiement

L'objectif est d'installer l'API VOYAGES sur le serveur déjà utilisé par la cliente pour héberger son site Internet.

L'installation doit respecter les contraintes suivantes :

- Le site Internet existant doit rester accessible pendant et après l'installation.
- L'API doit être accessible depuis un sous-domaine (`api.domaine.fr`) ou depuis un chemin (`domaine.fr/api`).
- Toutes les communications doivent utiliser HTTPS.
- La base de données MySQL doit être accessible uniquement depuis le serveur.
- L'API doit fonctionner en permanence et redémarrer automatiquement en cas de problème.
- Les mots de passe et les clés secrètes ne doivent jamais être présents dans le dépôt Git.
- La procédure doit pouvoir être reproduite par une autre personne.

## 2. Informations à demander à la cliente

Avant toute installation, il faut obtenir les caractéristiques exactes du serveur.

Ces informations doivent être complétées et conservées dans le README du projet.

| Information | Réponse de la cliente |
|---|---|
| Système d'exploitation et version | À demander |
| Accès administrateur au serveur | À demander |
| Version de Python disponible | À vérifier |
| Version de PHP | À demander |
| Serveur web utilisé (Apache ou Nginx) | À demander |
| Possibilité d'installer Docker | À demander |
| Possibilité d'installer des paquets Python | À demander |
| Adresse du site Internet | À demander |
| Possibilité de créer un sous-domaine | À demander |
| Certificat HTTPS disponible | À vérifier |
| Type et version de MySQL | À demander |
| Accès à la base de données existante | À demander |
| Possibilité de créer un compte MySQL dédié | À demander |
| Espace disque disponible | À vérifier |
| Emplacement des sauvegardes | À demander |

**Important :** aucune installation ne doit commencer avant d'avoir confirmé que le serveur est compatible avec les besoins de l'API.

## 3. Architecture de déploiement

L'API sera exécutée séparément du site existant.

Le serveur web recevra les requêtes des utilisateurs et les transmettra à l'API grâce à un proxy inverse.

Architecture prévue :

```text
              UTILISATEUR
                   |
                   |
                HTTPS
                   |
                   v
          SERVEUR WEB EXISTANT
             Apache / Nginx
                   |
          +--------+--------+
          |                 |
          v                 v
     SITE INTERNET       API VOYAGES
                         api.domaine.fr
                              |
                         Proxy inverse
                              |
                              v
                      Uvicorn / Gunicorn
                              |
                         FastAPI
                              |
                              v
                       BASE MYSQL
                    Accès local uniquement
```

L'API et le site Internet fonctionnent indépendamment. L'installation de l'API ne doit pas remplacer les fichiers du site existant.

## 4. Préparation de l'environnement

Les commandes suivantes constituent un exemple pour un serveur Linux Debian ou Ubuntu. Elles devront être adaptées après confirmation du système d'exploitation de la cliente.

### 4.1. Installation de Python

Vérifier la version de Python :

```bash
python3 --version
```

Installer les outils nécessaires si besoin :

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip
```

### 4.2. Création du dossier de l'API

Créer un dossier indépendant du site Internet :

```bash
sudo mkdir -p /opt/api-voyages
sudo chown $USER:$USER /opt/api-voyages
```

Récupérer le projet depuis le dépôt Git :

```bash
cd /opt/api-voyages
git clone ADRESSE_DU_DEPOT_GIT .
```

Le dépôt ne doit contenir aucun fichier `.env` avec de vrais secrets ni aucune base de données de développement.

### 4.3. Création de l'environnement virtuel

Créer un environnement Python isolé :

```bash
python3 -m venv venv
```

L'activer :

```bash
source venv/bin/activate
```

Installer les dépendances figées du projet :

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Les versions des dépendances doivent être fixées dans `requirements.txt` afin de garantir une installation reproductible.

## 5. Configuration de la base de données MySQL

Le cahier des charges impose l'utilisation de MySQL.

La base doit être accessible uniquement depuis le serveur. Elle ne doit pas accepter de connexions directes depuis Internet.

### 5.1. Création du compte dédié

Un compte MySQL spécifique doit être créé pour l'API.

Exemple de commandes à adapter par l'administrateur :

```sql
CREATE USER 'api_voyages'@'localhost'
IDENTIFIED BY 'MOT_DE_PASSE_A_REMPLACER';

GRANT SELECT, INSERT, UPDATE, DELETE
ON api_voyages.*
TO 'api_voyages'@'localhost';

FLUSH PRIVILEGES;
```

Le compte ne doit pas utiliser celui de l'administrateur MySQL.

Les droits supplémentaires nécessaires aux migrations devront être prévus séparément.

### 5.2. Configuration de l'API

Le projet utilise SQLAlchemy. L'adresse de connexion doit être adaptée pour utiliser MySQL au lieu de SQLite.

Exemple de variable d'environnement :

```env
DATABASE_URL=mysql+pymysql://api_voyages:MOT_DE_PASSE@localhost:3306/api_voyages
```

Le pilote MySQL correspondant doit être installé dans l'environnement Python, par exemple :

```bash
pip install pymysql
```

La configuration actuelle du projet doit être adaptée pour prendre en charge MySQL avant le déploiement.

### 5.3. Vérification de l'accès

Vérifier que l'API peut se connecter à la base de données avec son compte dédié.

Vérifier également que le port MySQL n'est pas ouvert aux connexions externes.

## 6. Migrations et sauvegardes

Avant toute modification de la structure de la base de données, une sauvegarde doit être réalisée.

### 6.1. Sauvegarde

Exemple de sauvegarde MySQL :

```bash
mysqldump -u api_voyages -p api_voyages > sauvegarde_avant_migration.sql
```

La sauvegarde doit être stockée dans un emplacement protégé, en dehors du dossier accessible depuis le site Internet.

### 6.2. Application des migrations

Le projet devra utiliser un outil de migration comme Alembic pour gérer les évolutions de la structure de la base.

Après vérification de la sauvegarde :

```bash
alembic upgrade head
```

Cette commande applique les migrations jusqu'à la dernière version.

### 6.3. Retour arrière

Si une migration provoque un problème :

1. Arrêter temporairement le service API.
2. Identifier la migration responsable.
3. Appliquer la procédure de retour arrière prévue.
4. Si nécessaire, restaurer la sauvegarde réalisée avant la migration.
5. Redémarrer le service.
6. Vérifier le fonctionnement de l'API et du site Internet.

La procédure de retour arrière doit être écrite et testée avant la mise en production.

**Attention :** le projet utilise actuellement `Base.metadata.create_all()` pour créer les tables. Cette méthode ne remplace pas un système de migrations versionnées. Il faudra préparer cette évolution avant d'utiliser la procédure Alembic.

## 7. Configuration des secrets

Les secrets doivent être configurés directement sur le serveur.

Ils ne doivent jamais être ajoutés au dépôt Git ni placés dans un dossier accessible depuis Internet.

Exemple de fichier de configuration :

```env
DATABASE_URL=mysql+pymysql://api_voyages:MOT_DE_PASSE@localhost:3306/api_voyages

JWT_SECRET=UNE_NOUVELLE_CLE_SECRETE_LONGUE_ET_ALEATOIRE

IP_HASH_SECRET=UNE_AUTRE_CLE_SECRETE_LONGUE_ET_ALEATOIRE

MANAGER_LOGIN=identifiant_gerante
MANAGER_PASSWORD=mot_de_passe_solide
MANAGER_NAME=Nom Gerante
MANAGER_EMAIL=gerante@example.com
```

Le fichier peut être placé dans :

```text
/etc/api-voyages/.env
```

Restreindre son accès :

```bash
sudo chown root:root /etc/api-voyages/.env
sudo chmod 600 /etc/api-voyages/.env
```

Une nouvelle clé JWT doit être générée pour la production. Elle doit être différente de celle utilisée en développement.

## 8. Mise en place du service permanent

L'API doit fonctionner en continu, sans nécessiter de lancement manuel.

Sous Linux, `systemd` permet de créer un service qui démarre automatiquement avec le serveur et redémarre en cas de problème.

### 8.1. Création du service

Créer le fichier :

```bash
sudo nano /etc/systemd/system/api-voyages.service
```

Exemple de configuration :

```ini
[Unit]
Description=API Voyages FastAPI
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/opt/api-voyages

EnvironmentFile=/etc/api-voyages/.env

ExecStart=/opt/api-voyages/venv/bin/uvicorn main:app --host 127.0.0.1 --port 8000

Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Les droits sur le dossier de l'application doivent permettre à l'utilisateur du service de lire les fichiers nécessaires et d'écrire uniquement là où cela est indispensable.

### 8.2. Activation du service

Recharger la configuration :

```bash
sudo systemctl daemon-reload
```

Activer le démarrage automatique :

```bash
sudo systemctl enable api-voyages
```

Démarrer le service :

```bash
sudo systemctl start api-voyages
```

Vérifier son état :

```bash
sudo systemctl status api-voyages
```

En cas de modification du code :

```bash
sudo systemctl restart api-voyages
```

## 9. Configuration du serveur web

L'API doit être accessible à travers le serveur web existant, sans exposer directement le port 8000 à Internet.

Deux possibilités sont prévues :

- Utiliser un sous-domaine : `api.domaine.fr`.
- Utiliser un chemin : `domaine.fr/api`.

Le sous-domaine est privilégié pour séparer clairement le site et l'API.

### 9.1. Exemple avec Nginx

Créer une configuration indépendante pour l'API :

```nginx
server {
    listen 80;
    server_name api.domaine.fr;

    location / {
        proxy_pass http://127.0.0.1:8000;

        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Cette configuration est un exemple initial. Le HTTPS devra ensuite être configuré.

Activer la configuration et vérifier sa syntaxe :

```bash
sudo nginx -t
```

Puis recharger Nginx :

```bash
sudo systemctl reload nginx
```

La configuration du site existant doit être conservée.

Si le serveur utilise Apache, une configuration équivalente avec `mod_proxy` et `mod_proxy_http` devra être créée.

## 10. Activation du HTTPS

Le HTTPS est obligatoire.

Un certificat valide doit être installé pour le sous-domaine ou le chemin utilisé par l'API.

Avec Nginx et Let's Encrypt, un exemple de procédure est :

```bash
sudo apt install certbot python3-certbot-nginx
```

Puis :

```bash
sudo certbot --nginx -d api.domaine.fr
```

Vérifier ensuite que :

- Le certificat est valide.
- Les requêtes HTTPS fonctionnent.
- Les requêtes HTTP sont redirigées vers HTTPS ou refusées.
- Le renouvellement automatique du certificat fonctionne.

## 11. Configuration de production

L'API doit être exécutée en mode production.

Les éléments suivants doivent être vérifiés :

- Aucun mode débogage ne doit être activé.
- L'API ne doit pas être lancée avec `--reload`.
- Les erreurs ne doivent pas afficher de traces techniques détaillées aux utilisateurs.
- La documentation Swagger (`/docs`) et la documentation ReDoc (`/redoc`) ne doivent pas être exposées publiquement sans protection.
- Le port 8000 doit rester accessible uniquement localement.
- Le serveur doit accepter les connexions publiques uniquement sur les ports nécessaires, notamment HTTPS.

## 12. Gestion des journaux

Les journaux doivent être stockés en dehors du dossier public du site.

Ils doivent permettre de suivre :

- Les connexions réussies.
- Les connexions échouées.
- Les accès refusés.
- Les changements de statut des simulations.
- Les erreurs techniques nécessaires au diagnostic.

Aucun mot de passe, jeton JWT ou secret ne doit être enregistré.

Un emplacement possible est :

```text
/var/log/api-voyages/
```

Une rotation des journaux doit être configurée pour éviter de remplir le disque.

La consultation des journaux du service systemd peut se faire avec :

```bash
sudo journalctl -u api-voyages
```

## 13. Vérifications après installation

Après le déploiement, effectuer les tests suivants :

| Test | Résultat attendu |
|---|---|
| Accéder à l'adresse HTTPS de l'API | API accessible |
| Vérifier le certificat HTTPS | Certificat valide |
| Consulter une route publique | Réponse correcte |
| Se connecter avec un compte utilisateur | JWT reçu |
| Consulter le profil sans jeton | Accès refusé |
| Consulter une simulation personnelle | Réponse correcte |
| Tenter d'accéder à une simulation étrangère | Accès refusé |
| Accéder à une route administrateur en tant que membre | Accès refusé |
| Redémarrer le service API | API disponible après redémarrage |
| Redémarrer le serveur | Service API relancé automatiquement |
| Consulter le site existant | Site toujours accessible |
| Vérifier les journaux | Aucun secret ni jeton enregistré |

## 14. Procédure de mise à jour

Pour installer une nouvelle version de l'API :

1. Sauvegarder la base de données.
2. Récupérer la nouvelle version du projet.
3. Installer les éventuelles nouvelles dépendances.
4. Appliquer les migrations nécessaires.
5. Redémarrer le service API.
6. Vérifier les routes principales.
7. Vérifier que le site Internet existant fonctionne toujours.

Exemple :

```bash
cd /opt/api-voyages

sudo systemctl stop api-voyages

git pull

source venv/bin/activate
pip install -r requirements.txt

alembic upgrade head

sudo systemctl start api-voyages

sudo systemctl status api-voyages
```

La procédure doit être adaptée si les migrations nécessitent une interruption ou une opération particulière.

## 15. Procédure de retour à la version précédente

Si une mise à jour provoque un dysfonctionnement :

1. Arrêter le service API.
2. Restaurer la version précédente du code.
3. Appliquer le retour arrière des migrations si celui-ci est sûr et prévu.
4. Si nécessaire, restaurer la sauvegarde de la base.
5. Redémarrer le service.
6. Vérifier les fonctionnalités principales.

Le retour arrière doit être testé avant la mise en production.

## 16. Critères de validation du déploiement

Le déploiement est considéré comme terminé lorsque :

- [ ] Le site Internet existant est toujours accessible.
- [ ] L'API est accessible depuis son adresse dédiée.
- [ ] Le HTTPS est actif avec un certificat valide.
- [ ] La base MySQL est accessible uniquement depuis le serveur.
- [ ] L'API utilise un compte MySQL dédié.
- [ ] Les secrets sont stockés hors du dépôt et du dossier public.
- [ ] Les migrations et la sauvegarde sont opérationnelles.
- [ ] Le service démarre automatiquement.
- [ ] Le service redémarre en cas de panne.
- [ ] Les journaux sont stockés hors du dossier web et disposent d'une rotation.
- [ ] Les routes principales ont été testées.
- [ ] La procédure de retour arrière est documentée.

## Conclusion

L'API VOYAGES sera installée comme un service indépendant sur le serveur de la cliente. Elle communiquera avec le serveur web existant grâce à un proxy inverse et utilisera une base de données MySQL locale.

Cette architecture permet de conserver le site Internet existant tout en ajoutant une API indépendante, sécurisée et maintenable.

Les commandes et configurations présentées constituent une procédure de référence pour Debian ou Ubuntu. Elles devront être adaptées aux caractéristiques réelles du serveur après échange avec la cliente.


## Informations sur l'hébergement de la cliente

À ce stade du projet, les caractéristiques du serveur hébergeant le site Internet ne sont pas encore connues.

Avant le déploiement de l'API VOYAGES, un échange avec la cliente sera nécessaire afin de déterminer les possibilités techniques de son hébergement.

Les informations à obtenir sont notamment :
- Le type d'hébergement : mutualisé, VPS ou serveur dédié.
- Le système d'exploitation et sa version.
- La possibilité d'installer et d'exécuter des applications Python.
- La possibilité de créer un service permanent avec systemd.
- La présence d'Apache ou Nginx et la possibilité de configurer un proxy inverse.
- La possibilité d'utiliser un sous-domaine dédié à l'API.
- La version de MySQL et les droits disponibles sur la base de données.
- La possibilité d'installer Docker, si nécessaire.

**Décision de déploiement :**

L'architecture définitive et les commandes d'installation seront choisies après réception de ces informations.

La priorité sera de conserver le site Internet existant en fonctionnement et d'installer l'API de manière indépendante, sans modifier inutilement sa configuration.

En cas d'incompatibilité de l'hébergement actuel avec FastAPI, une solution alternative devra être étudiée avec la cliente.