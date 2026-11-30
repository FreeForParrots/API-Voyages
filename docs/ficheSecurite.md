# FICHE DE SÉCURITÉ — API VOYAGES

## 1. Authentification

**Exigence :** JWT signé, durée courte et clé de signature hors du dépôt.

**Garantie dans l'application :**

L'API utilise des jetons JWT signés pour authentifier les utilisateurs. Après une connexion réussie, un jeton est généré et doit être transmis dans l'en-tête `Authorization: Bearer`. La clé de signature est stockée dans une variable d'environnement (`JWT_SECRET`) et non directement dans le code source.

La durée de validité du jeton doit être limitée afin de réduire les risques en cas de vol.

**Tests de vérification :**
- Se connecter avec un identifiant et un mot de passe corrects : la connexion doit réussir et renvoyer un JWT.
- Se connecter avec un mauvais mot de passe : l'API doit renvoyer une erreur 401.
- Accéder à une route protégée sans jeton : l'API doit refuser l'accès.
- Utiliser un jeton expiré ou invalide : l'accès doit être refusé.
- Vérifier que `JWT_SECRET` n'est pas présent dans le dépôt Git.

**État :** JWT et variable d'environnement prévus dans le code. La durée courte et le refus des jetons expirés sont à vérifier.

## 2. Contrôle d'accès

**Exigence :** Contrôle effectué côté serveur à chaque requête, en fonction du rôle et de la propriété de la ressource.

**Garantie dans l'application :**

L'API vérifie les droits de l'utilisateur à l'aide de son jeton JWT. Les routes réservées à la gérante vérifient son rôle avant d'autoriser une opération.

Pour les simulations personnelles, l'API vérifie que la simulation appartient bien à l'utilisateur connecté. Un utilisateur ne peut donc pas consulter ou modifier la simulation d'un autre membre.

**Tests de vérification :**
- Un membre tente d'accéder à une route administrateur : l'API doit renvoyer une erreur 403.
- Un utilisateur tente de consulter la simulation d'un autre utilisateur : l'API doit renvoyer une erreur 404.
- Un utilisateur consulte sa propre simulation : l'accès doit être autorisé.
- Un utilisateur non authentifié tente de modifier une simulation : l'accès doit être refusé.

**État :** Contrôles de rôle et de propriété présents dans les routes décrites du projet.

## 3. Exposition des données

**Exigence :** Chaque ressource déclare explicitement les données acceptées et renvoyées. Aucun mot de passe, aucune empreinte de mot de passe et aucune coordonnée sans consentement.

**Garantie dans l'application :**

L'application utilise des schémas Pydantic pour définir les données acceptées et les réponses de l'API.

Le schéma `UserResponse` renvoie uniquement l'identifiant, le nom, l'adresse e-mail, le login et le rôle de l'utilisateur. Il ne renvoie pas le mot de passe ni son empreinte.

Pour les simulations rapides, les coordonnées de contact sont facultatives. Si un e-mail ou un numéro de téléphone est fourni, le consentement doit être donné.

**Tests de vérification :**
- Créer un utilisateur et consulter son profil : la réponse ne doit contenir ni `password` ni `password_hash`.
- Consulter les simulations : aucune empreinte de mot de passe ne doit être renvoyée.
- Envoyer une simulation rapide avec un e-mail sans consentement : l'API doit refuser la demande.
- Envoyer une simulation rapide sans coordonnées : la demande doit être acceptée si les autres champs sont valides.

**État :** Schémas de réponse et contrôle du consentement présents dans le projet. Il reste à vérifier toutes les réponses de toutes les routes.

## 4. Validation des entrées

**Exigence :** Toutes les entrées doivent être contrôlées : types, bornes, listes de valeurs et refus des champs inconnus.

**Garantie dans l'application :**

Les schémas Pydantic contrôlent les données reçues par l'API.

Par exemple :
- Le mot de passe doit comporter au moins 12 caractères, une majuscule, une minuscule et un chiffre.
- Le budget d'une simulation rapide doit être compris entre 100 et 20 000.
- Sa durée doit être comprise entre 1 et 30 jours.
- Les dates de départ et de retour sont vérifiées.
- Les identifiants doivent être positifs.
- Les doublons dans les destinations, thèmes et activités sont refusés.
- Les rôles et les statuts sont limités à des valeurs autorisées.

Certains schémas, comme `UserUpdate` et `LoginRequest`, refusent explicitement les champs supplémentaires. Cette règle doit être appliquée à tous les schémas concernés pour garantir l'exigence complète.

**Tests de vérification :**
- Envoyer un budget négatif : l'API doit renvoyer une erreur 422.
- Envoyer une durée supérieure à 30 jours : l'API doit renvoyer une erreur 422.
- Envoyer un mot de passe trop court : l'inscription doit être refusée.
- Envoyer un champ inconnu dans une requête : il doit être refusé.
- Envoyer une date de retour antérieure à la date de départ : la demande doit être refusée.
- Envoyer des destinations en double : la demande doit être refusée.

**État :** Plusieurs validations sont déjà présentes. Le refus des champs inconnus doit être généralisé à tous les schémas.

## 5. Protection contre les injections SQL

**Exigence :** Utilisation exclusive de requêtes paramétrées, avec un ORM ou des requêtes préparées.

**Garantie dans l'application :**

L'application utilise SQLAlchemy comme ORM pour communiquer avec la base de données SQLite.

Les opérations sur les utilisateurs, les destinations et les simulations passent par les objets et les méthodes de SQLAlchemy. Les valeurs sont ainsi transmises sous forme de paramètres plutôt que directement intégrées dans les requêtes SQL.

**Tests de vérification :**
- Envoyer un login contenant des caractères SQL, par exemple `' OR '1'='1`.
- Tenter de se connecter avec cette valeur : l'authentification ne doit pas être contournée.
- Effectuer une recherche avec des caractères SQL : les données doivent être traitées comme du texte.
- Vérifier le code source pour s'assurer qu'aucune requête SQL n'est construite par concaténation de chaînes contenant des entrées utilisateur.

**État :** SQLAlchemy est utilisé dans le projet. Il faut vérifier qu'aucune requête SQL brute non paramétrée n'est utilisée.

## 6. Limitation du débit

**Exigence :** Limitation du nombre de tentatives de connexion et du nombre de simulations anonymes.

**Garantie dans l'application :**

L'API limite les tentatives de connexion incorrectes. Après cinq échecs, le compte est temporairement bloqué pendant une minute.

Les simulations rapides anonymes sont également limitées à trois demandes par adresse IP et par heure. L'adresse IP est hachée avec une clé secrète (`IP_HASH_SECRET`) avant d'être enregistrée.

**Tests de vérification :**
- Effectuer cinq connexions incorrectes : les tentatives suivantes doivent être bloquées temporairement avec une erreur 429.
- Attendre la fin du blocage : une nouvelle tentative doit être possible.
- Envoyer trois simulations rapides depuis la même adresse IP : les demandes doivent être acceptées.
- Envoyer une quatrième simulation rapide dans la même heure : l'API doit renvoyer une erreur 429.
- Vérifier que l'adresse IP n'est pas enregistrée directement dans la base de données.

**État :** Les deux mécanismes de limitation sont présents dans le projet.

## 7. Configuration CORS

**Exigence :** Liste blanche des origines autorisées, sans utiliser `*`.

**Garantie dans l'application :**

CORS permet de contrôler les sites et applications autorisés à communiquer avec l'API depuis un navigateur.

La configuration doit contenir uniquement les origines de confiance, par exemple l'adresse du futur site web et, si nécessaire, les origines utilisées par les applications clientes.

L'utilisation de `*` est interdite afin de ne pas autoriser toutes les origines.

**Tests de vérification :**
- Envoyer une requête depuis une origine autorisée : l'origine doit être acceptée.
- Envoyer une requête depuis une origine inconnue : elle ne doit pas être autorisée par la politique CORS.
- Vérifier la configuration : aucune origine `*` ne doit être présente.

**État :** Configuration à vérifier dans le code FastAPI.

## 8. Protection des secrets

**Exigence :** Les secrets doivent être conservés hors du dépôt. Le dépôt ne contient qu'un fichier d'exemple avec des valeurs fictives.

**Garantie dans l'application :**

Les secrets sont stockés dans un fichier `.env`, qui contient notamment les clés JWT, les clés de hachage et les identifiants du compte gérante.

Le fichier `.env` doit être exclu de Git grâce au fichier `.gitignore`.

Un fichier `.env.example` peut être fourni dans le dépôt avec des valeurs fictives pour expliquer les variables nécessaires à la configuration.

**Tests de vérification :**
- Vérifier que `.env` est ignoré par Git.
- Exécuter `git status` : le fichier `.env` ne doit pas apparaître parmi les fichiers à ajouter.
- Vérifier que `.env.example` ne contient aucun vrai mot de passe ni aucune vraie clé.
- Vérifier que l'application ne démarre pas si les secrets obligatoires sont absents ou invalides.

**État :** Variables d'environnement utilisées dans le projet. L'exclusion du fichier `.env` du dépôt et la présence d'un fichier d'exemple sont à vérifier.

## 9. Sécurité en production

**Exigence :** Mode production, absence de pages d'erreur détaillées et utilisation obligatoire de HTTPS.

**Garantie dans l'application :**

En production, l'API doit être exécutée sans le mode de rechargement automatique `--reload` et sans mode de débogage.

Les erreurs internes ne doivent pas révéler les chemins de fichiers, les requêtes SQL ou les informations techniques sensibles.

Les communications avec l'API doivent être protégées par HTTPS afin de chiffrer les échanges entre le client et le serveur.

**Tests de vérification :**
- Vérifier la commande de démarrage : elle ne doit pas contenir `--reload`.
- Provoquer une erreur serveur : la réponse ne doit pas afficher de trace technique détaillée.
- Vérifier que l'API de production est accessible en HTTPS.
- Vérifier qu'une connexion HTTP est redirigée vers HTTPS ou refusée.

**État :** Configuration de production et HTTPS à mettre en place ou à vérifier. Le fonctionnement local de l'API ne suffit pas à garantir cette exigence.

## 10. Journalisation

**Exigence :** Journaliser les connexions réussies et échouées, les accès refusés et les changements de statut, sans enregistrer de mot de passe ni de jeton.

**Garantie dans l'application :**

L'application doit enregistrer les événements importants pour permettre de suivre les actions et de détecter les comportements suspects.

Les événements à journaliser sont :
- Les connexions réussies.
- Les connexions échouées.
- Les accès refusés.
- Les changements de statut des simulations.

Les journaux ne doivent jamais contenir de mot de passe, de jeton JWT ou de données d'authentification sensibles.

**Tests de vérification :**
- Effectuer une connexion réussie : un événement doit être enregistré.
- Effectuer une connexion échouée : un événement doit être enregistré.
- Tenter d'accéder à une route administrateur sans autorisation : l'événement doit être journalisé.
- Modifier le statut d'une simulation : le changement doit apparaître dans les journaux.
- Vérifier les journaux : aucun mot de passe ni jeton JWT ne doit apparaître.

**État :** L'historique des changements de statut est présent dans la base de données. La journalisation complète des autres événements est à vérifier.

---

## Conclusion

L'API VOYAGES possède déjà plusieurs mécanismes de sécurité : authentification JWT, contrôle des rôles et de la propriété des simulations, validation des données avec Pydantic, utilisation de SQLAlchemy, limitation des tentatives de connexion et protection des coordonnées par consentement.

D'autres éléments doivent encore être vérifiés ou finalisés avant une mise en production : la durée de validité des JWT, la configuration CORS, l'exclusion des secrets du dépôt, HTTPS, la gestion des erreurs et la journalisation complète.

Les tests décrits dans cette fiche permettent de vérifier chaque exigence du § 7 et de démontrer que les protections fonctionnent correctement.