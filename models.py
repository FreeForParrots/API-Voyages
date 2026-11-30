
from sqlalchemy import String, Integer, Float, Boolean, Date, DateTime, Text, ForeignKey, UniqueConstraint
from datetime import date, datetime
from sqlalchemy.orm import Mapped, mapped_column
from database import Base


# ==================================================
# UTILISATEUR
# ==================================================


class User(Base):
    __tablename__ = "utilisateur"

    id: Mapped[int] = mapped_column(
        "IdUser", primary_key=True, index=True
    )

    login: Mapped[str] = mapped_column(
        "Login", String, unique=True, nullable=False
    )
    password_hash: Mapped[str] = mapped_column(
        "Password_hash", String, nullable=False
    )

    email: Mapped[str] = mapped_column(
        "Contact", String, unique=True, nullable=False
    )
    nom: Mapped[str] = mapped_column(
        "Nom", String, nullable=False
    )

    role: Mapped[str] = mapped_column(
        "Role", String, nullable=False, default="membre"
    )

    date_inscription: Mapped[DateTime | None] = mapped_column(
        "Date_inscription", DateTime, nullable=True
    )

    telephone: Mapped[str | None] = mapped_column(
        "Telephone", String, nullable=True
    )

    # Sécurité de connexion
    failed_login_attempts: Mapped[int] = mapped_column(
        "Failed_login_attempts",
        Integer,
        nullable=False,
        default=0
    )

    locked_until: Mapped[datetime | None] = mapped_column(
        "Locked_until",
        DateTime,
        nullable=True
    )


# ==================================================
# DESTINATION
# ==================================================

class Destination(Base):
    __tablename__ = "destination"

    id: Mapped[int] = mapped_column("IdDestination", primary_key=True, index=True)

    ville: Mapped[str] = mapped_column("Ville", String, nullable=False)
    region: Mapped[str] = mapped_column("Region", String, nullable=False)


# ==================================================
# THEME
# ==================================================

class Theme(Base):
    __tablename__ = "theme"

    id: Mapped[int] = mapped_column("IdTheme", primary_key=True, index=True)

    theme: Mapped[str] = mapped_column("Theme", String, nullable=False)


# ==================================================
# LOGEMENT
# ==================================================

class Logement(Base):
    __tablename__ = "logement"

    id: Mapped[int] = mapped_column("IdLogement", primary_key=True, index=True)

    type_logement: Mapped[str] = mapped_column(
        "Type_Logement",
        String,
        nullable=False
    )


# ==================================================
# TRANSPORT
# ==================================================

class Transport(Base):
    __tablename__ = "transport"

    id: Mapped[int] = mapped_column("IdTransport", primary_key=True, index=True)

    type_transport: Mapped[str] = mapped_column(
        "Type_Transport",
        String,
        nullable=False
    )


# ==================================================
# TYPE DE SEJOUR
# ==================================================

class TypeSejour(Base):
    __tablename__ = "type_sejours"

    id: Mapped[int] = mapped_column("IdTypeSejours", primary_key=True, index=True)

    type_sejour: Mapped[str] = mapped_column(
        "Type_Sejours",
        String,
        nullable=False
    )


# ==================================================
# TYPE D'ACTIVITE
# ==================================================

class TypeActivite(Base):
    __tablename__ = "type_activite"

    id: Mapped[int] = mapped_column("IdType", primary_key=True, index=True)

    type: Mapped[str] = mapped_column("Type", String, nullable=False)


# ==================================================
# VOYAGEUR
# ==================================================

class Voyageur(Base):
    __tablename__ = "voyageur"

    id: Mapped[int] = mapped_column("IdVoyageur", primary_key=True, index=True)

    type_voyageur: Mapped[str] = mapped_column(
        "Type_Voyageur",
        String,
        nullable=False
    )


# ==================================================
# SIMULATION
# ==================================================

class Simulation(Base):
    __tablename__ = "simulation"

    id: Mapped[int] = mapped_column("IdSimulation", primary_key=True, index=True)

    date_soumission: Mapped[DateTime] = mapped_column(
        "Date_soumission",
        DateTime,
        nullable=False
    )

    budget: Mapped[float] = mapped_column("Budget", Float, nullable=False)

    date_depart: Mapped[Date] = mapped_column("Date_Depart", Date, nullable=False)
    date_retour: Mapped[Date] = mapped_column("Date_Retour", Date, nullable=False)
    flexibilite_dates: Mapped[int] = mapped_column("Flexibilite_Dates", Integer, nullable=False, default=0)

    ville_depart: Mapped[str] = mapped_column("Ville_Depart", String, nullable=False)
    ville_retour: Mapped[str] = mapped_column("Ville_Retour", String, nullable=False)

    id_user: Mapped[int] = mapped_column(
        "IdUser",
        ForeignKey("utilisateur.IdUser"),
        nullable=False
    )

    id_destination: Mapped[int] = mapped_column(
        "IdDestination",
        ForeignKey("destination.IdDestination"),
        nullable=False
    )

    id_theme: Mapped[int] = mapped_column(
        "IdTheme",
        ForeignKey("theme.IdTheme"),
        nullable=False
    )

    id_logement: Mapped[int] = mapped_column(
        "IdLogement",
        ForeignKey("logement.IdLogement"),
        nullable=False
    )

    id_transport: Mapped[int] = mapped_column(
        "IdTransport",
        ForeignKey("transport.IdTransport"),
        nullable=False
    )

    id_type_sejour: Mapped[int] = mapped_column(
        "IdTypeSejours",
        ForeignKey("type_sejours.IdTypeSejours"),
        nullable=False
    )

    besoin_specifique: Mapped[str | None] = mapped_column(
        "Besoin_Specifique",
        Text,
        nullable=True
    )

    attentes: Mapped[str | None] = mapped_column(
        "Attentes",
        Text,
        nullable=True
    )

    animaux: Mapped[bool] = mapped_column(
        "Animaux",
        Boolean,
        nullable=False,
        default=False
    )

    statut: Mapped[str] = mapped_column(
        "Statut",
        String,
        nullable=False,
        default="Brouillon"
    )

    date_envoi: Mapped[DateTime | None] = mapped_column(
        "Date_Envoie",
        DateTime,
        nullable=True
    )


# ==================================================
# ASSOCIATION SIMULATION / TYPE D'ACTIVITE
# ==================================================

class IncluType(Base):
    __tablename__ = "inclu_type"

    id_simulation: Mapped[int] = mapped_column(
        "IdSimulation",
        ForeignKey("simulation.IdSimulation"),
        primary_key=True
    )

    id_type: Mapped[int] = mapped_column(
        "IdType",
        ForeignKey("type_activite.IdType"),
        primary_key=True
    )


# ==================================================
# ASSOCIATION SIMULATION / VOYAGEUR
# ==================================================

class IncluVoyageur(Base):
    __tablename__ = "inclu_voyageur"

    id_simulation: Mapped[int] = mapped_column(
        "IdSimulation",
        ForeignKey("simulation.IdSimulation"),
        primary_key=True
    )

    id_voyageur: Mapped[int] = mapped_column(
        "IdVoyageur",
        ForeignKey("voyageur.IdVoyageur"),
        primary_key=True
    )

    nbre_voyageur: Mapped[int] = mapped_column(
        "nbre_voyageur",
        Integer,
        nullable=False,
        default=1
    )



# ==================================================
# SIMULATION RAPIDE ANONYME
# ==================================================

class SimulationRapide(Base):
    __tablename__ = "simulation_rapide"

    id: Mapped[int] = mapped_column(
        "IdSimulationRapide",
        primary_key=True,
        index=True
    )

    id_destination: Mapped[int] = mapped_column(
        "IdDestination",
        ForeignKey("destination.IdDestination"),
        nullable=False
    )

    budget: Mapped[float] = mapped_column(
        "Budget",
        Float,
        nullable=False
    )

    duree_jours: Mapped[int] = mapped_column(
        "Duree_Jours",
        Integer,
        nullable=False
    )

    email: Mapped[str | None] = mapped_column(
        "Email",
        String,
        nullable=True
    )

    telephone: Mapped[str | None] = mapped_column(
        "Telephone",
        String,
        nullable=True
    )

    consentement: Mapped[bool] = mapped_column(
        "Consentement",
        Boolean,
        nullable=False,
        default=False
    )

    code_reprise_hash: Mapped[str] = mapped_column(
        "Code_Reprise_Hash",
        String,
        nullable=False
    )

    ip_hash: Mapped[str] = mapped_column(
        "IP_Hash",
        String,
        nullable=False,
        index=True
    )

    date_creation: Mapped[datetime] = mapped_column(
        "Date_Creation",
        DateTime,
        nullable=False,
        default=datetime.utcnow
    )


# ==================================================
# ASSOCIATION SIMULATION / DESTINATION
# ==================================================

class SimulationDestination(Base):
    __tablename__ = "simulation_destination"

    __table_args__ = (
        UniqueConstraint(
            "IdSimulation",
            "Priorite",
            name="uq_simulation_destination_priorite"
        ),
    )

    id_simulation: Mapped[int] = mapped_column(
        "IdSimulation",
        ForeignKey("simulation.IdSimulation"),
        primary_key=True
    )

    id_destination: Mapped[int] = mapped_column(
        "IdDestination",
        ForeignKey("destination.IdDestination"),
        primary_key=True
    )

    priorite: Mapped[int] = mapped_column(
        "Priorite",
        Integer,
        nullable=False
    )


# ==================================================
# ASSOCIATION SIMULATION / THEME
# ==================================================

class SimulationTheme(Base):
    __tablename__ = "simulation_theme"

    id_simulation: Mapped[int] = mapped_column(
        "IdSimulation",
        ForeignKey("simulation.IdSimulation"),
        primary_key=True
    )

    id_theme: Mapped[int] = mapped_column(
        "IdTheme",
        ForeignKey("theme.IdTheme"),
        primary_key=True
    )



# ==================================================
# HISTORIQUE DES CHANGEMENTS DE STATUT
# ==================================================

class HistoriqueStatut(Base):
    __tablename__ = "historique_statut"

    id: Mapped[int] = mapped_column(
        "IdHistorique",
        primary_key=True,
        index=True
    )

    id_simulation: Mapped[int] = mapped_column(
        "IdSimulation",
        ForeignKey("simulation.IdSimulation"),
        nullable=False,
        index=True
    )

    id_gerante: Mapped[int] = mapped_column(
        "IdGerante",
        ForeignKey("utilisateur.IdUser"),
        nullable=False
    )

    ancien_statut: Mapped[str] = mapped_column(
        "Ancien_Statut",
        String,
        nullable=False
    )

    nouveau_statut: Mapped[str] = mapped_column(
        "Nouveau_Statut",
        String,
        nullable=False
    )

    date_modification: Mapped[datetime] = mapped_column(
        "Date_Modification",
        DateTime,
        nullable=False
    )
