import os
import re
import jwt
import secrets
import hashlib
import hmac

from fastapi import FastAPI, HTTPException, Depends, Response, Request, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import datetime, timedelta,date

from database import Base, engine, SessionLocal
import models

from models import (
    User,
    Destination,
    Theme,
    TypeActivite,
    Logement,
    Transport,
    TypeSejour,
    Voyageur,
    Logement,
    Transport,
    TypeSejour,
    Voyageur,
    IncluType,
    IncluVoyageur,
    SimulationDestination,
    SimulationTheme,
    SimulationRapide,
    Simulation,
    HistoriqueStatut
)

from schemas import (
    UserCreate,
    UserResponse,
    UserUpdate,
    LoginRequest,
    PasswordChange,
    DestinationCreate,
    DestinationResponse,
    ThemeCreate,
    ThemeResponse,
    TypeActiviteCreate,
    TypeActiviteResponse,
    LogementCreate,
    LogementResponse,
    TransportCreate,
    TransportResponse,
    TypeSejourCreate,
    TypeSejourResponse,
    VoyageurCreate,
    VoyageurResponse,
    SimulationRapideCreate,
    SimulationRapideResponse,
    SimulationDetailleeCreate,
    SimulationDetailleeResponse,
    SimulationStatutUpdate,
    UserRoleUpdate
)

from security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_and_validate_token
)


# ==================================================
# CONFIGURATION
# ==================================================

app = FastAPI(title="API Voyage")

security = HTTPBearer(auto_error=False)
# Hash utilisé pour éviter qu'un login inexistant
# soit identifiable uniquement grâce au temps de réponse.
DUMMY_PASSWORD_HASH = hash_password("MotDePasseFictif123")


IP_HASH_SECRET = os.getenv("IP_HASH_SECRET")

if not IP_HASH_SECRET or len(IP_HASH_SECRET) < 32:
    raise RuntimeError(
        "IP_HASH_SECRET doit être défini dans le fichier .env "
        "et contenir au moins 32 caractères."
    )

# Création des tables
Base.metadata.create_all(bind=engine)


# ==================================================
# CONNEXION A LA BASE DE DONNEES
# ==================================================

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# ==================================================
# CREATION DU COMPTE GERANTE PAR DEFAUT
# ==================================================

def create_manager_account():

    manager_login = os.getenv("MANAGER_LOGIN")
    manager_password = os.getenv("MANAGER_PASSWORD")
    manager_name = os.getenv("MANAGER_NAME")
    manager_email = os.getenv("MANAGER_EMAIL")

    if not all([
        manager_login,
        manager_password,
        manager_name,
        manager_email
    ]):
        raise RuntimeError(
            "Les variables MANAGER_LOGIN, MANAGER_PASSWORD, "
            "MANAGER_NAME et MANAGER_EMAIL doivent être définies."
        )

    if len(manager_password) < 12:
        raise RuntimeError(
            "Le mot de passe de la gérante doit contenir au moins 12 caractères."
        )

    if not re.search(r"[A-Z]", manager_password):
        raise RuntimeError("Le mot de passe doit contenir une majuscule.")

    if not re.search(r"[a-z]", manager_password):
        raise RuntimeError("Le mot de passe doit contenir une minuscule.")

    if not re.search(r"[0-9]", manager_password):
        raise RuntimeError("Le mot de passe doit contenir un chiffre.")

    db = SessionLocal()

    try:
        manager = db.query(User).filter(
            User.login == manager_login
        ).first()

        if manager is None:

            existing_email = db.query(User).filter(
                User.email == manager_email
            ).first()

            if existing_email:
                raise RuntimeError(
                    "L'adresse email de la gérante est déjà utilisée."
                )

            manager = User(
                nom=manager_name,
                email=manager_email,
                login=manager_login,
                password_hash=hash_password(manager_password),
                role="gerante"
            )

            db.add(manager)
            db.commit()

            print("Compte gérante créé.")

        else:
            # Garantir que ce compte possède le rôle gérante.
            manager.role = "gerante"
            db.commit()

    finally:
        db.close()


create_manager_account()


# ==================================================
# AUTHENTIFICATION
# ==================================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Token manquant"
        )

    try:
        payload = decode_and_validate_token(
            credentials.credentials
        )

        user_id = int(payload["sub"])

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Token invalide ou expiré"
        )

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Utilisateur non trouvé"
        )

    if user.role == "desactive":
        raise HTTPException(
            status_code=403,
            detail="Ce compte a été désactivé"
        )

    return user


# Vérification du rôle gérante
def get_manager(
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "gerante":
        raise HTTPException(
            status_code=403,
            detail="Accès réservé à la gérante"
        )

    return current_user


# ==================================================
# ACCUEIL
# ==================================================

@app.get("/")
def accueil():
    return {
        "message": "Bienvenue sur l'API de simulation de voyages"
    }


# ==================================================
# INSCRIPTION
# ==================================================

@app.post(
    "/users",
    response_model=UserResponse,
    status_code=201
)
def add_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):

    existing_login = db.query(User).filter(
        User.login == user.login
    ).first()

    if existing_login:
        raise HTTPException(
            status_code=400,
            detail="Ce login existe déjà"
        )

    existing_email = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_email:
        raise HTTPException(
            status_code=400,
            detail="Cet email existe déjà"
        )

    new_user = User(
        nom=user.nom,
        email=user.email,
        login=user.login,
        password_hash=hash_password(user.password),
        role="membre"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# ==================================================
# CONNEXION
# ==================================================


# ==================================================
# CONNEXION AVEC PROTECTION CONTRE LES TENTATIVES
# ==================================================

@app.post("/login")
def login(
    credentials: LoginRequest,
    db: Session = Depends(get_db)
):
    # Recherche de l'utilisateur
    user = db.query(User).filter(
        User.login == credentials.login
    ).first()

    # Login inexistant : effectuer quand même une vérification
    if user is None:
        verify_password(
            credentials.password,
            DUMMY_PASSWORD_HASH
        )

        raise HTTPException(
            status_code=401,
            detail="Identifiants invalides"
        )

    maintenant = datetime.utcnow()

    # Vérifier si le compte est bloqué
    if user.locked_until is not None:

        if user.locked_until > maintenant:
            raise HTTPException(
                status_code=429,
                detail="Compte temporairement bloqué. Réessayez plus tard."
            )

        # Le blocage est terminé : réinitialisation
        user.failed_login_attempts = 0
        user.locked_until = None
        db.commit()

    # Vérification du mot de passe
    if not verify_password(
        credentials.password,
        user.password_hash
    ):
        user.failed_login_attempts += 1

        # Après 5 erreurs, bloquer pendant 1 minute
        if user.failed_login_attempts >= 5:
            user.locked_until = (
                maintenant + timedelta(minutes=1)
            )

        db.commit()

        raise HTTPException(
            status_code=401,
            detail="Identifiants invalides"
        )

    # Vérification si le compte est désactivé
    if user.role == "desactive":
        raise HTTPException(
            status_code=403,
            detail="Ce compte a été désactivé"
        )

    # Connexion réussie : réinitialiser les tentatives
    user.failed_login_attempts = 0
    user.locked_until = None

    db.commit()

    # Création du JWT
    token = create_access_token(user.id)

    return {
        "access_token": token,
        "token_type": "bearer",
        "message": "Connexion réussie"
    }


# ==================================================
# PROFIL UTILISATEUR
# ==================================================

@app.get(
    "/profile",
    response_model=UserResponse
)
def profile(
    current_user: User = Depends(get_current_user)
):

    return current_user


# ==================================================
# MODIFICATION DU PROFIL
# ==================================================

@app.put(
    "/profile",
    response_model=UserResponse
)
def update_profile(
    updated_user: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    changes = updated_user.model_dump(exclude_unset=True)

    if not changes:
        raise HTTPException(
            status_code=400,
            detail="Aucune modification demandée"
        )

    if any(value is None for value in changes.values()):
        raise HTTPException(
            status_code=400,
            detail="Les champs ne peuvent pas être nuls"
        )

    if "login" in changes:
        existing_login = db.query(User).filter(
            User.login == changes["login"],
            User.id != current_user.id
        ).first()

        if existing_login:
            raise HTTPException(
                status_code=400,
                detail="Ce login existe déjà"
            )

    if "email" in changes:
        existing_email = db.query(User).filter(
            User.email == changes["email"],
            User.id != current_user.id
        ).first()

        if existing_email:
            raise HTTPException(
                status_code=400,
                detail="Cet email existe déjà"
            )

    for field, value in changes.items():
        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)

    return current_user


# ==================================================
# CHANGEMENT DU MOT DE PASSE
# ==================================================

@app.put("/profile/password")
def change_password(
    passwords: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if not verify_password(
        passwords.old_password,
        current_user.password_hash
    ):
        raise HTTPException(
            status_code=400,
            detail="Ancien mot de passe incorrect"
        )

    if passwords.old_password == passwords.new_password:
        raise HTTPException(
            status_code=400,
            detail="Le nouveau mot de passe doit être différent"
        )

    current_user.password_hash = hash_password(
        passwords.new_password
    )

    db.commit()

    return {
        "message": "Mot de passe modifié avec succès"
    }


# ==================================================
# DESTINATIONS
# ==================================================

# Consultation publique
@app.get(
    "/destinations",
    response_model=list[DestinationResponse]
)
def get_destinations(
    db: Session = Depends(get_db)
):

    return db.query(Destination).order_by(
        Destination.ville
    ).all()


# Ajout réservé à la gérante
@app.post(
    "/destinations",
    response_model=DestinationResponse,
    status_code=201
)
def add_destination(
    destination: DestinationCreate,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):

    new_destination = Destination(
        ville=destination.ville,
        region=destination.region
    )

    db.add(new_destination)
    db.commit()
    db.refresh(new_destination)

    return new_destination


# Modification réservée à la gérante
@app.put(
    "/destinations/{id}",
    response_model=DestinationResponse
)
def update_destination(
    id: int,
    destination: DestinationCreate,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):

    existing = db.query(Destination).filter(
        Destination.id == id
    ).first()

    if existing is None:
        raise HTTPException(
            status_code=404,
            detail="Destination non trouvée"
        )

    existing.ville = destination.ville
    existing.region = destination.region

    db.commit()
    db.refresh(existing)

    return existing


# Suppression réservée à la gérante
@app.delete(
    "/destinations/{id}",
    status_code=204
)
def delete_destination(
    id: int,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):

    destination = db.query(Destination).filter(
        Destination.id == id
    ).first()

    if destination is None:
        raise HTTPException(
            status_code=404,
            detail="Destination non trouvée"
        )

    db.delete(destination)
    db.commit()

    return Response(status_code=204)


# ==================================================
# THEMES
# ==================================================

# Consultation publique
@app.get(
    "/themes",
    response_model=list[ThemeResponse]
)
def get_themes(
    db: Session = Depends(get_db)
):

    return db.query(Theme).order_by(
        Theme.theme
    ).all()


# Ajout réservé à la gérante
@app.post(
    "/themes",
    response_model=ThemeResponse,
    status_code=201
)
def add_theme(
    theme: ThemeCreate,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):

    new_theme = Theme(theme=theme.theme)

    db.add(new_theme)
    db.commit()
    db.refresh(new_theme)

    return new_theme


# Modification réservée à la gérante
@app.put(
    "/themes/{id}",
    response_model=ThemeResponse
)
def update_theme(
    id: int,
    theme: ThemeCreate,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):

    existing = db.query(Theme).filter(
        Theme.id == id
    ).first()

    if existing is None:
        raise HTTPException(
            status_code=404,
            detail="Thème non trouvé"
        )

    existing.theme = theme.theme

    db.commit()
    db.refresh(existing)

    return existing


# Suppression réservée à la gérante
@app.delete(
    "/themes/{id}",
    status_code=204
)
def delete_theme(
    id: int,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):

    theme = db.query(Theme).filter(
        Theme.id == id
    ).first()

    if theme is None:
        raise HTTPException(
            status_code=404,
            detail="Thème non trouvé"
        )

    db.delete(theme)
    db.commit()

    return Response(status_code=204)


# ==================================================
# TYPES D'ACTIVITE
# ==================================================

# Consultation publique
@app.get(
    "/activities",
    response_model=list[TypeActiviteResponse]
)
def get_activities(
    db: Session = Depends(get_db)
):

    return db.query(TypeActivite).order_by(
        TypeActivite.type
    ).all()


# Ajout réservé à la gérante
@app.post(
    "/activities",
    response_model=TypeActiviteResponse,
    status_code=201
)
def add_activity(
    activity: TypeActiviteCreate,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):

    new_activity = TypeActivite(type=activity.type)

    db.add(new_activity)
    db.commit()
    db.refresh(new_activity)

    return new_activity


# Modification réservée à la gérante
@app.put(
    "/activities/{id}",
    response_model=TypeActiviteResponse
)
def update_activity(
    id: int,
    activity: TypeActiviteCreate,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):

    existing = db.query(TypeActivite).filter(
        TypeActivite.id == id
    ).first()

    if existing is None:
        raise HTTPException(
            status_code=404,
            detail="Type d'activité non trouvé"
        )

    existing.type = activity.type

    db.commit()
    db.refresh(existing)

    return existing


# Suppression réservée à la gérante
@app.delete(
    "/activities/{id}",
    status_code=204
)
def delete_activity(
    id: int,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):

    activity = db.query(TypeActivite).filter(
        TypeActivite.id == id
    ).first()

    if activity is None:
        raise HTTPException(
            status_code=404,
            detail="Type d'activité non trouvé"
        )

    db.delete(activity)
    db.commit()

    return Response(status_code=204)



# ==================================================
# LOGEMENTS
# ==================================================

@app.get("/logements", response_model=list[LogementResponse])
def get_logements(db: Session = Depends(get_db)):
    return db.query(Logement).order_by(Logement.type_logement).all()


@app.post("/logements", response_model=LogementResponse, status_code=201)
def add_logement(
    logement: LogementCreate,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):
    nouveau = Logement(type_logement=logement.type_logement)
    db.add(nouveau)
    db.commit()
    db.refresh(nouveau)
    return nouveau


@app.put("/logements/{id}", response_model=LogementResponse)
def update_logement(
    id: int,
    logement: LogementCreate,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):
    existant = db.query(Logement).filter(Logement.id == id).first()

    if existant is None:
        raise HTTPException(404, "Logement non trouvé")

    existant.type_logement = logement.type_logement
    db.commit()
    db.refresh(existant)
    return existant


@app.delete("/logements/{id}", status_code=204)
def delete_logement(
    id: int,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):
    logement = db.query(Logement).filter(Logement.id == id).first()

    if logement is None:
        raise HTTPException(404, "Logement non trouvé")

    db.delete(logement)
    db.commit()
    return Response(status_code=204)


# ==================================================
# TRANSPORTS
# ==================================================

@app.get("/transports", response_model=list[TransportResponse])
def get_transports(db: Session = Depends(get_db)):
    return db.query(Transport).order_by(Transport.type_transport).all()


@app.post("/transports", response_model=TransportResponse, status_code=201)
def add_transport(
    transport: TransportCreate,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):
    nouveau = Transport(type_transport=transport.type_transport)
    db.add(nouveau)
    db.commit()
    db.refresh(nouveau)
    return nouveau


@app.put("/transports/{id}", response_model=TransportResponse)
def update_transport(
    id: int,
    transport: TransportCreate,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):
    existant = db.query(Transport).filter(Transport.id == id).first()

    if existant is None:
        raise HTTPException(404, "Transport non trouvé")

    existant.type_transport = transport.type_transport
    db.commit()
    db.refresh(existant)
    return existant


@app.delete("/transports/{id}", status_code=204)
def delete_transport(
    id: int,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):
    transport = db.query(Transport).filter(Transport.id == id).first()

    if transport is None:
        raise HTTPException(404, "Transport non trouvé")

    db.delete(transport)
    db.commit()
    return Response(status_code=204)


# ==================================================
# TYPES DE SEJOUR
# ==================================================

@app.get("/types-sejour", response_model=list[TypeSejourResponse])
def get_types_sejour(db: Session = Depends(get_db)):
    return db.query(TypeSejour).order_by(TypeSejour.type_sejour).all()


@app.post("/types-sejour", response_model=TypeSejourResponse, status_code=201)
def add_type_sejour(
    type_sejour: TypeSejourCreate,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):
    nouveau = TypeSejour(type_sejour=type_sejour.type_sejour)
    db.add(nouveau)
    db.commit()
    db.refresh(nouveau)
    return nouveau


@app.put("/types-sejour/{id}", response_model=TypeSejourResponse)
def update_type_sejour(
    id: int,
    type_sejour: TypeSejourCreate,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):
    existant = db.query(TypeSejour).filter(TypeSejour.id == id).first()

    if existant is None:
        raise HTTPException(404, "Type de séjour non trouvé")

    existant.type_sejour = type_sejour.type_sejour
    db.commit()
    db.refresh(existant)
    return existant


@app.delete("/types-sejour/{id}", status_code=204)
def delete_type_sejour(
    id: int,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):
    type_sejour = db.query(TypeSejour).filter(TypeSejour.id == id).first()

    if type_sejour is None:
        raise HTTPException(404, "Type de séjour non trouvé")

    db.delete(type_sejour)
    db.commit()
    return Response(status_code=204)


# ==================================================
# TYPES DE VOYAGEUR
# ==================================================

@app.get("/voyageurs", response_model=list[VoyageurResponse])
def get_voyageurs(db: Session = Depends(get_db)):
    return db.query(Voyageur).order_by(Voyageur.type_voyageur).all()


@app.post("/voyageurs", response_model=VoyageurResponse, status_code=201)
def add_voyageur(
    voyageur: VoyageurCreate,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):
    nouveau = Voyageur(type_voyageur=voyageur.type_voyageur)
    db.add(nouveau)
    db.commit()
    db.refresh(nouveau)
    return nouveau


@app.put("/voyageurs/{id}", response_model=VoyageurResponse)
def update_voyageur(
    id: int,
    voyageur: VoyageurCreate,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):
    existant = db.query(Voyageur).filter(Voyageur.id == id).first()

    if existant is None:
        raise HTTPException(404, "Type de voyageur non trouvé")

    existant.type_voyageur = voyageur.type_voyageur
    db.commit()
    db.refresh(existant)
    return existant


@app.delete("/voyageurs/{id}", status_code=204)
def delete_voyageur(
    id: int,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):
    voyageur = db.query(Voyageur).filter(Voyageur.id == id).first()

    if voyageur is None:
        raise HTTPException(404, "Type de voyageur non trouvé")

    db.delete(voyageur)
    db.commit()
    return Response(status_code=204)



# ==================================================
# SIMULATION RAPIDE ANONYME
# ==================================================

@app.post(
    "/simulations-rapides",
    response_model=SimulationRapideResponse,
    status_code=201
)
def create_simulation_rapide(
    simulation: SimulationRapideCreate,
    request: Request,
    db: Session = Depends(get_db)
):

    # 1. Vérifier que la destination existe
    destination = db.query(Destination).filter(
        Destination.id == simulation.id_destination
    ).first()

    if destination is None:
        raise HTTPException(
            status_code=404,
            detail="Destination non trouvée"
        )

    # 2. Récupérer l'adresse IP du visiteur
    if request.client is None:
        raise HTTPException(
            status_code=400,
            detail="Impossible de déterminer l'adresse IP"
        )

    adresse_ip = request.client.host

    # 3. Hacher l'adresse IP pour ne pas la stocker en clair
    ip_hash = hmac.new(
        IP_HASH_SECRET.encode(),
        adresse_ip.encode(),
        hashlib.sha256
    ).hexdigest()

    # 4. Vérifier le nombre d'envois durant la dernière heure
    maintenant = datetime.utcnow()
    une_heure_avant = maintenant - timedelta(hours=1)

    nombre_envois = db.query(SimulationRapide).filter(
        SimulationRapide.ip_hash == ip_hash,
        SimulationRapide.date_creation >= une_heure_avant
    ).count()

    if nombre_envois >= 3:
        raise HTTPException(
            status_code=429,
            detail="Limite atteinte : maximum 3 simulations par heure."
        )

    # 5. Générer un code de reprise secret
    code_reprise = secrets.token_urlsafe(32)

    # Seule l'empreinte du code sera enregistrée
    code_reprise_hash = hashlib.sha256(
        code_reprise.encode()
    ).hexdigest()

    # 6. Créer la simulation
    nouvelle_simulation = SimulationRapide(
        id_destination=simulation.id_destination,
        budget=simulation.budget,
        duree_jours=simulation.duree_jours,
        email=str(simulation.email) if simulation.email else None,
        telephone=simulation.telephone,
        consentement=simulation.consentement,
        code_reprise_hash=code_reprise_hash,
        ip_hash=ip_hash,
        date_creation=maintenant
    )

    db.add(nouvelle_simulation)
    db.commit()
    db.refresh(nouvelle_simulation)

    # 7. Renvoyer le code une seule fois
    return {
        "id": nouvelle_simulation.id,
        "code_reprise": code_reprise,
        "message": "Simulation rapide enregistrée avec succès."
    }


# ==================================================
# CREATION D'UNE SIMULATION DETAILLEE
# ==================================================

@app.post(
    "/simulations",
    response_model=SimulationDetailleeResponse,
    status_code=201
)
def create_simulation_detaillee(
    simulation: SimulationDetailleeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    try:
        # ------------------------------------------
        # 1. VERIFICATION DES DESTINATIONS
        # ------------------------------------------

        ids_destinations = [
            destination.id_destination
            for destination in simulation.destinations
        ]

        destinations_existantes = db.query(Destination.id).filter(
            Destination.id.in_(ids_destinations)
        ).all()

        ids_valides = {destination[0] for destination in destinations_existantes}

        if ids_valides != set(ids_destinations):
            raise HTTPException(
                status_code=422,
                detail="Une ou plusieurs destinations sont inconnues."
            )

        # ------------------------------------------
        # 2. VERIFICATION DES THEMES
        # ------------------------------------------

        themes_existants = db.query(Theme.id).filter(
            Theme.id.in_(simulation.themes)
        ).all()

        ids_themes_valides = {theme[0] for theme in themes_existants}

        if ids_themes_valides != set(simulation.themes):
            raise HTTPException(
                status_code=422,
                detail="Un ou plusieurs thèmes sont inconnus."
            )

        # ------------------------------------------
        # 3. VERIFICATION DES ACTIVITES
        # ------------------------------------------

        if simulation.activites:
            activites_existantes = db.query(TypeActivite.id).filter(
                TypeActivite.id.in_(simulation.activites)
            ).all()

            ids_activites_valides = {
                activite[0] for activite in activites_existantes
            }

            if ids_activites_valides != set(simulation.activites):
                raise HTTPException(
                    status_code=422,
                    detail="Une ou plusieurs activités sont inconnues."
                )

        # ------------------------------------------
        # 4. VERIFICATION DES PARTICIPANTS
        # ------------------------------------------

        ids_participants = [
            participant.id_voyageur
            for participant in simulation.participants
        ]

        participants_existants = db.query(Voyageur.id).filter(
            Voyageur.id.in_(ids_participants)
        ).all()

        ids_participants_valides = {
            participant[0] for participant in participants_existants
        }

        if ids_participants_valides != set(ids_participants):
            raise HTTPException(
                status_code=422,
                detail="Un ou plusieurs types de participants sont inconnus."
            )

        # ------------------------------------------
        # 5. VERIFICATION DU TYPE DE SEJOUR
        # ------------------------------------------

        type_sejour = db.query(TypeSejour).filter(
            TypeSejour.id == simulation.id_type_sejour
        ).first()

        if type_sejour is None:
            raise HTTPException(
                status_code=422,
                detail="Le style de voyage est inconnu."
            )

        # ------------------------------------------
        # 6. VERIFICATION DU LOGEMENT
        # ------------------------------------------

        logement = db.query(Logement).filter(
            Logement.id == simulation.id_logement
        ).first()

        if logement is None:
            raise HTTPException(
                status_code=422,
                detail="Le type de logement est inconnu."
            )

        # ------------------------------------------
        # 7. VERIFICATION DU TRANSPORT
        # ------------------------------------------

        transport = db.query(Transport).filter(
            Transport.id == simulation.id_transport
        ).first()

        if transport is None:
            raise HTTPException(
                status_code=422,
                detail="Le type de transport est inconnu."
            )

        # ------------------------------------------
        # 8. CREATION DE LA SIMULATION
        # ------------------------------------------

        destination_principale = next(
            d for d in simulation.destinations if d.priorite == 1
        )

        nouvelle_simulation = Simulation(
            date_soumission=datetime.utcnow(),
            budget=simulation.budget,
            date_depart=simulation.date_depart,
            date_retour=simulation.date_retour,
            flexibilite_dates=simulation.flexibilite_dates,
            ville_depart=simulation.ville_depart,
            ville_retour=simulation.ville_retour,

            # L'auteur vient du token, jamais du JSON.
            id_user=current_user.id,

            # Compatibilité avec les colonnes existantes.
            id_destination=destination_principale.id_destination,
            id_theme=simulation.themes[0],

            id_logement=simulation.id_logement,
            id_transport=simulation.id_transport,
            id_type_sejour=simulation.id_type_sejour,

            besoin_specifique=simulation.besoin_specifique,
            attentes=simulation.attentes,
            animaux=simulation.animaux,
            statut="Brouillon"
        )

        db.add(nouvelle_simulation)
        db.flush()

        # ------------------------------------------
        # 9. ENREGISTREMENT DES DESTINATIONS
        # ------------------------------------------

        for destination in simulation.destinations:
            db.add(
                SimulationDestination(
                    id_simulation=nouvelle_simulation.id,
                    id_destination=destination.id_destination,
                    priorite=destination.priorite
                )
            )

        # ------------------------------------------
        # 10. ENREGISTREMENT DES THEMES
        # ------------------------------------------

        for id_theme in simulation.themes:
            db.add(
                SimulationTheme(
                    id_simulation=nouvelle_simulation.id,
                    id_theme=id_theme
                )
            )

        # ------------------------------------------
        # 11. ENREGISTREMENT DES ACTIVITES
        # ------------------------------------------

        for id_activite in simulation.activites:
            db.add(
                IncluType(
                    id_simulation=nouvelle_simulation.id,
                    id_type=id_activite
                )
            )

        # ------------------------------------------
        # 12. ENREGISTREMENT DES PARTICIPANTS
        # ------------------------------------------

        for participant in simulation.participants:
            db.add(
                IncluVoyageur(
                    id_simulation=nouvelle_simulation.id,
                    id_voyageur=participant.id_voyageur,
                    nbre_voyageur=participant.nombre
                )
            )

        db.commit()

        return {
            "id": nouvelle_simulation.id,
            "message": "Simulation créée avec succès."
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise


@app.put("/simulations/{id}")
def modifier_simulation(
    id: int,
    data: SimulationDetailleeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    simulation = db.query(Simulation).filter(
        Simulation.id == id,
        Simulation.id_user == current_user.id
    ).first()

    # Simulation inexistante ou appartenant à quelqu'un d'autre
    if simulation is None:
        raise HTTPException(
            status_code=404,
            detail="Simulation non trouvée"
        )

    # Une simulation envoyée ne peut plus être modifiée
    if simulation.statut != "Brouillon":
        raise HTTPException(
            status_code=409,
            detail="Cette simulation a déjà été envoyée et ne peut plus être modifiée"
        )

    # Les vérifications des références doivent être faites ici :
    # destinations, thèmes, activités, participants,
    # logement, transport et type de séjour.

    # Mise à jour des champs simples
    simulation.budget = data.budget
    simulation.date_depart = data.date_depart
    simulation.date_retour = data.date_retour
    simulation.ville_depart = data.ville_depart
    simulation.ville_retour = data.ville_retour
    simulation.id_type_sejour = data.id_type_sejour
    simulation.id_logement = data.id_logement
    simulation.id_transport = data.id_transport
    simulation.besoin_specifique = data.besoin_specifique
    simulation.attentes = data.attentes
    simulation.animaux = data.animaux

    try:
        db.commit()
        db.refresh(simulation)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erreur lors de la modification"
        )

    return {
        "message": "Simulation modifiée avec succès",
        "id_simulation": simulation.id
    }


@app.post("/simulations/{id}/envoyer")
def envoyer_simulation(
    id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    simulation = db.query(Simulation).filter(
        Simulation.id == id,
        Simulation.id_user == current_user.id
    ).first()

    if simulation is None:
        raise HTTPException(
            status_code=404,
            detail="Simulation non trouvée"
        )

    if simulation.statut != "Brouillon":
        raise HTTPException(
            status_code=409,
            detail="Cette simulation a déjà été envoyée"
        )

    simulation.statut = "En attente"

    try:
        db.commit()
        db.refresh(simulation)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erreur lors de l'envoi de la simulation"
        )

    return {
        "message": "Simulation envoyée avec succès",
        "id_simulation": simulation.id,
        "statut": simulation.statut
    }


# ==================================================
# SIMULATIONS DU MEMBRE
# ==================================================

@app.get("/simulations")
def get_my_simulations(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # On ne récupère que les simulations du membre connecté.
    query = db.query(Simulation).filter(
        Simulation.id_user == current_user.id
    )

    total = query.count()

    simulations = (
        query
        .order_by(Simulation.date_soumission.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    items = []

    for simulation in simulations:
        items.append({
            "id": simulation.id,
            "date_soumission": simulation.date_soumission,
            "date_depart": simulation.date_depart,
            "date_retour": simulation.date_retour,
            "ville_depart": simulation.ville_depart,
            "ville_retour": simulation.ville_retour,
            "budget": simulation.budget,
            "statut": simulation.statut
        })

    return {
        "page": page,
        "limit": limit,
        "total": total,
        "pages": (total + limit - 1) // limit,
        "simulations": items
    }


# ==================================================
# DETAIL D'UNE SIMULATION DU MEMBRE
# ==================================================

@app.get("/simulations/{id}")
def get_my_simulation(
    id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Le filtre sur id_user garantit la propriété de la simulation.
    simulation = db.query(Simulation).filter(
        Simulation.id == id,
        Simulation.id_user == current_user.id
    ).first()

    # Une simulation inexistante OU appartenant à quelqu'un d'autre
    # renvoie exactement la même réponse.
    if simulation is None:
        raise HTTPException(
            status_code=404,
            detail="Simulation non trouvée"
        )

    # Récupération des informations associées.
    destination = db.query(Destination).filter(
        Destination.id == simulation.id_destination
    ).first()

    theme = db.query(Theme).filter(
        Theme.id == simulation.id_theme
    ).first()

    logement = db.query(Logement).filter(
        Logement.id == simulation.id_logement
    ).first()

    transport = db.query(Transport).filter(
        Transport.id == simulation.id_transport
    ).first()

    type_sejour = db.query(TypeSejour).filter(
        TypeSejour.id == simulation.id_type_sejour
    ).first()

    # Activités associées.
    activites = (
        db.query(TypeActivite)
        .join(
            IncluType,
            TypeActivite.id == IncluType.id_type
        )
        .filter(
            IncluType.id_simulation == simulation.id
        )
        .all()
    )

    # Participants associés.
    participants = (
        db.query(IncluVoyageur, Voyageur)
        .join(
            Voyageur,
            Voyageur.id == IncluVoyageur.id_voyageur
        )
        .filter(
            IncluVoyageur.id_simulation == simulation.id
        )
        .all()
    )

    return {
        "id": simulation.id,
        "date_soumission": simulation.date_soumission,
        "statut": simulation.statut,

        "voyage": {
            "budget": simulation.budget,
            "date_depart": simulation.date_depart,
            "date_retour": simulation.date_retour,
            "ville_depart": simulation.ville_depart,
            "ville_retour": simulation.ville_retour
        },

        "destination": {
            "id": destination.id,
            "ville": destination.ville,
            "region": destination.region
        } if destination else None,

        "theme": {
            "id": theme.id,
            "nom": theme.theme
        } if theme else None,

        "logement": {
            "id": logement.id,
            "type": logement.type_logement
        } if logement else None,

        "transport": {
            "id": transport.id,
            "type": transport.type_transport
        } if transport else None,

        "type_sejour": {
            "id": type_sejour.id,
            "type": type_sejour.type_sejour
        } if type_sejour else None,

        "activites": [
            {
                "id": activite.id,
                "nom": activite.type
            }
            for activite in activites
        ],

        "participants": [
            {
                "id": voyageur.id,
                "type": voyageur.type_voyageur,
                "nombre": association.nbre_voyageur
            }
            for association, voyageur in participants
        ],

        "besoin_specifique": simulation.besoin_specifique,
        "attentes": simulation.attentes,
        "animaux": simulation.animaux,
        "date_envoi": simulation.date_envoi
    }



# ==================================================
# MODIFICATION DU STATUT D'UNE SIMULATION
# ==================================================

@app.put("/admin/simulations/{id}/statut")
def update_simulation_statut(
    id: int,
    data: SimulationStatutUpdate,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):
    # Recherche de la simulation.
    simulation = db.query(Simulation).filter(
        Simulation.id == id
    ).first()

    if simulation is None:
        raise HTTPException(
            status_code=404,
            detail="Simulation non trouvée"
        )

    ancien_statut = simulation.statut
    nouveau_statut = data.statut

    # Transitions autorisées.
    transitions = {
        "En attente": ["En discussion"],
        "En discussion": ["Devis envoyé"],
        "Devis envoyé": ["Clôturée"],
        "Clôturée": []
    }

    statuts_autorises = transitions.get(ancien_statut, [])

    # Vérification de la transition.
    if nouveau_statut not in statuts_autorises:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Transition interdite : "
                f"{ancien_statut} vers {nouveau_statut}"
            )
        )

    # Modification du statut.
    simulation.statut = nouveau_statut

    # Création de l'entrée dans l'historique.
    historique = HistoriqueStatut(
        id_simulation=simulation.id,
        id_gerante=manager.id,
        ancien_statut=ancien_statut,
        nouveau_statut=nouveau_statut,
        date_modification=datetime.now()
    )

    db.add(historique)

    try:
        # Les deux opérations sont enregistrées ensemble.
        db.commit()
        db.refresh(simulation)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erreur lors de la modification du statut"
        )

    return {
        "message": "Statut modifié avec succès",
        "id_simulation": simulation.id,
        "ancien_statut": ancien_statut,
        "nouveau_statut": nouveau_statut,
        "date_modification": historique.date_modification
    }



# ==================================================
# CONSULTATION DE L'HISTORIQUE DES STATUTS
# ==================================================

@app.get("/admin/simulations/{id}/historique")
def get_simulation_historique(
    id: int,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):
    simulation = db.query(Simulation).filter(
        Simulation.id == id
    ).first()

    if simulation is None:
        raise HTTPException(
            status_code=404,
            detail="Simulation non trouvée"
        )

    historique = db.query(HistoriqueStatut).filter(
        HistoriqueStatut.id_simulation == id
    ).order_by(
        HistoriqueStatut.date_modification.asc()
    ).all()

    return [
        {
            "ancien_statut": ligne.ancien_statut,
            "nouveau_statut": ligne.nouveau_statut,
            "id_gerante": ligne.id_gerante,
            "date_modification": ligne.date_modification
        }
        for ligne in historique
    ]


# ==================================================
# CONSULTATION DES SIMULATIONS
# ==================================================
@app.get("/admin/simulations")
def get_all_simulations(
    statut: str | None = None,
    date_debut: date | None = None,
    date_fin: date | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):
    # Statuts autorisés
    statuts_autorises = [
        "Brouillon",
        "En attente",
        "En discussion",
        "Devis envoyé",
        "Clôturée"
    ]

    # Vérification du statut
    if statut is not None and statut not in statuts_autorises:
        raise HTTPException(
            status_code=422,
            detail="Statut invalide"
        )

    # Vérification des dates
    if date_debut and date_fin and date_debut > date_fin:
        raise HTTPException(
            status_code=422,
            detail="La date de début doit précéder la date de fin"
        )

    # Requête de base : toutes les simulations
    query = db.query(Simulation)

    # Filtre par statut
    if statut:
        query = query.filter(Simulation.statut == statut)

    # Filtre par date de début
    if date_debut:
        query = query.filter(
            Simulation.date_soumission >= date_debut
        )

    # Filtre par date de fin (incluse)
    if date_fin:
        query = query.filter(
            Simulation.date_soumission < date_fin + timedelta(days=1)
        )

    # Nombre total de résultats après filtrage
    total = query.count()

    # Pagination et tri
    simulations = (
        query
        .order_by(Simulation.date_soumission.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    # Préparation des résultats
    resultats = []

    for simulation in simulations:
        resultats.append({
            "id": simulation.id,
            "id_user": simulation.id_user,
            "date_soumission": simulation.date_soumission,
            "ville_depart": simulation.ville_depart,
            "ville_retour": simulation.ville_retour,
            "budget": simulation.budget,
            "statut": simulation.statut
        })

    return {
        "page": page,
        "limit": limit,
        "total": total,
        "pages": (total + limit - 1) // limit,
        "simulations": resultats
    }


@app.get("/admin/visiteurs-a-rappeler")
def get_visiteurs_a_rappeler(
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):
    visiteurs = db.query(SimulationRapide).filter(
        SimulationRapide.consentement.is_(True)
    ).all()

    return [
        {
            "id": visiteur.id,
            "email": visiteur.email,
            "telephone": visiteur.telephone
        }
        for visiteur in visiteurs
    ]


# ==================================================
# MODIFICATION DES COMPTE MEMBRES
# ==================================================


@app.patch("/admin/membres/{id}/role")
def modifier_role_membre(
    id: int,
    data: UserRoleUpdate,
    manager: User = Depends(get_manager),
    db: Session = Depends(get_db)
):
    utilisateur = db.query(User).filter(
        User.id == id
    ).first()

    if utilisateur is None:
        raise HTTPException(
            status_code=404,
            detail="Utilisateur non trouvé"
        )

    if utilisateur.id == manager.id and data.role == "desactive":
        raise HTTPException(
            status_code=400,
            detail="Vous ne pouvez pas désactiver votre propre compte"
        )

    utilisateur.role = data.role

    try:
        db.commit()
        db.refresh(utilisateur)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erreur lors de la modification du rôle"
        )

    return {
        "message": "Rôle de l'utilisateur modifié",
        "id": utilisateur.id,
        "nom": utilisateur.nom,
        "role": utilisateur.role
    }