from pydantic import BaseModel, Field, field_validator, model_validator, ConfigDict, EmailStr
from datetime import date
from typing import Literal
import re


# ==================================================
# CONFIGURATION COMMUNE
# ==================================================

class ORMResponse(BaseModel):
    model_config = {"from_attributes": True}


# ==================================================
# UTILISATEUR
# ==================================================


class UserCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nom: str = Field(min_length=1)
    email: str = Field(min_length=1)
    login: str = Field(min_length=1)
    password: str

    @field_validator("nom", "email", "login")
    @classmethod
    def validate_text(cls, value: str):
        value = value.strip()

        if not value:
            raise ValueError("Ce champ ne peut pas être vide")

        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, password: str):
        if len(password) < 12:
            raise ValueError("12 caractères minimum")
        if not re.search(r"[A-Z]", password):
            raise ValueError("Une majuscule est obligatoire")
        if not re.search(r"[a-z]", password):
            raise ValueError("Une minuscule est obligatoire")
        if not re.search(r"[0-9]", password):
            raise ValueError("Un chiffre est obligatoire")

        return password


class UserUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nom: str | None = Field(default=None, min_length=1)
    email: str | None = Field(default=None, min_length=1)
    login: str | None = Field(default=None, min_length=1)

    @field_validator("nom", "email", "login")
    @classmethod
    def validate_text(cls, value: str | None):
        if value is not None:
            value = value.strip()

            if not value:
                raise ValueError("Ce champ ne peut pas être vide")

        return value


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    login: str = Field(min_length=1)
    password: str = Field(min_length=1)



class PasswordChange(BaseModel):
    old_password: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, password: str):
        if len(password) < 12:
            raise ValueError("12 caractères minimum")
        if not re.search(r"[A-Z]", password):
            raise ValueError("Une majuscule est obligatoire")
        if not re.search(r"[a-z]", password):
            raise ValueError("Une minuscule est obligatoire")
        if not re.search(r"[0-9]", password):
            raise ValueError("Un chiffre est obligatoire")
        return password


class UserResponse(ORMResponse):
    id: int
    nom: str
    email: str
    login: str
    role: str


class UserRoleUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["membre", "gerante", "desactive"]


# ==================================================
# DESTINATION
# ==================================================

class DestinationCreate(BaseModel):
    ville: str = Field(min_length=1)
    region: str = Field(min_length=1)


class DestinationResponse(ORMResponse):
    id: int
    ville: str
    region: str


# ==================================================
# THEME
# ==================================================

class ThemeCreate(BaseModel):
    theme: str = Field(min_length=1)


class ThemeResponse(ORMResponse):
    id: int
    theme: str


# ==================================================
# LOGEMENT
# ==================================================

class LogementCreate(BaseModel):
    type_logement: str = Field(min_length=1)


class LogementResponse(ORMResponse):
    id: int
    type_logement: str


# ==================================================
# TRANSPORT
# ==================================================

class TransportCreate(BaseModel):
    type_transport: str = Field(min_length=1)


class TransportResponse(ORMResponse):
    id: int
    type_transport: str


# ==================================================
# TYPE DE SEJOUR
# ==================================================

class TypeSejourCreate(BaseModel):
    type_sejour: str = Field(min_length=1)


class TypeSejourResponse(ORMResponse):
    id: int
    type_sejour: str


# ==================================================
# TYPE D'ACTIVITE
# ==================================================

class TypeActiviteCreate(BaseModel):
    type: str = Field(min_length=1)


class TypeActiviteResponse(ORMResponse):
    id: int
    type: str


# ==================================================
# VOYAGEUR
# ==================================================

class VoyageurCreate(BaseModel):
    type_voyageur: str = Field(min_length=1)


class VoyageurResponse(ORMResponse):
    id: int
    type_voyageur: str



# ==================================================
# SIMULATION RAPIDE
# ==================================================

class SimulationRapideCreate(BaseModel):
    id_destination: int = Field(gt=0)

    budget: float = Field(ge=100, le=20000)

    duree_jours: int = Field(ge=1, le=30)

    email: EmailStr | None = None

    telephone: str | None = Field(default=None, max_length=30)

    consentement: bool = False

    @model_validator(mode="after")
    def verifier_consentement(self):
        contact_fourni = (
            self.email is not None
            or (
                self.telephone is not None
                and self.telephone.strip() != ""
            )
        )

        if contact_fourni and not self.consentement:
            raise ValueError(
                "Le consentement est obligatoire si vous fournissez "
                "une adresse email ou un numéro de téléphone."
            )

        if self.telephone is not None:
            self.telephone = self.telephone.strip() or None

        return self


class SimulationRapideResponse(BaseModel):
    id: int
    code_reprise: str
    message: str


# ==================================================
# ELEMENTS D'UNE SIMULATION DETAILLEE
# ==================================================

class DestinationPriorite(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id_destination: int = Field(gt=0)
    priorite: int = Field(ge=1)


class ParticipantSimulation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id_voyageur: int = Field(gt=0)
    nombre: int = Field(ge=1, le=50)


# ==================================================
# CREATION D'UNE SIMULATION DETAILLEE
# ==================================================

class SimulationDetailleeCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    budget: float = Field(gt=0)

    date_depart: date
    date_retour: date
    flexibilite_dates: int = Field(ge=0, le=30)

    ville_depart: str = Field(min_length=1, max_length=100)
    ville_retour: str = Field(min_length=1, max_length=100)

    id_type_sejour: int = Field(gt=0)
    id_logement: int = Field(gt=0)
    id_transport: int = Field(gt=0)

    destinations: list[DestinationPriorite] = Field(min_length=1)
    themes: list[int] = Field(min_length=1)
    activites: list[int] = Field(default_factory=list)
    participants: list[ParticipantSimulation] = Field(min_length=1)

    besoin_specifique: str | None = None
    attentes: str | None = None
    animaux: bool = False

    @model_validator(mode="after")
    def verifier_simulation(self):
        if self.date_depart < date.today():
            raise ValueError("La date de départ ne peut pas être dans le passé.")

        if self.date_retour <= self.date_depart:
            raise ValueError("La date de retour doit être après le départ.")

        ids_destinations = [
            destination.id_destination
            for destination in self.destinations
        ]

        if len(ids_destinations) != len(set(ids_destinations)):
            raise ValueError("Une destination ne peut être sélectionnée deux fois.")

        priorites = [
            destination.priorite
            for destination in self.destinations
        ]

        if len(priorites) != len(set(priorites)):
            raise ValueError("Chaque destination doit avoir une priorité différente.")

        if sorted(priorites) != list(range(1, len(priorites) + 1)):
            raise ValueError("Les priorités doivent commencer à 1 et se suivre.")

        if len(self.themes) != len(set(self.themes)):
            raise ValueError("Un thème ne peut être sélectionné deux fois.")

        if len(self.activites) != len(set(self.activites)):
            raise ValueError("Une activité ne peut être sélectionnée deux fois.")

        ids_participants = [
            participant.id_voyageur
            for participant in self.participants
        ]

        if len(ids_participants) != len(set(ids_participants)):
            raise ValueError("Un type de participant ne peut être sélectionné deux fois.")

        return self


class SimulationDetailleeResponse(BaseModel):
    id: int
    message: str



# ==================================================
# STATUT D'UNE SIMULATION
# ==================================================


class SimulationStatutUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    statut: Literal[
        "En discussion",
        "Devis envoyé",
        "Clôturée"
    ]
