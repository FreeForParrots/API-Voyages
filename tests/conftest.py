import os
from pathlib import Path

# Configuration isolée pour les tests
os.environ["DATABASE_URL"] = "sqlite:///./tests/test_voyages.db"
os.environ["JWT_SECRET"] = "secret_test_jwt_12345678901234567890"
os.environ["IP_HASH_SECRET"] = "secret_test_ip_123456789012345678901234"
os.environ["MANAGER_LOGIN"] = "admin_test"
os.environ["MANAGER_PASSWORD"] = "AdminTest123456"
os.environ["MANAGER_NAME"] = "Administrateur Test"
os.environ["MANAGER_EMAIL"] = "admin@test.fr"

from fastapi.testclient import TestClient
import pytest

import main
from database import Base, engine, SessionLocal


@pytest.fixture(scope="session", autouse=True)
def prepare_database():
    Path("tests").mkdir(exist_ok=True)

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    main.create_manager_account()

    yield

    Base.metadata.drop_all(bind=engine)


@pytest.fixture(autouse=True)
def reset_database():
    # Nettoyage des données entre les tests
    with SessionLocal() as db:
        for table in reversed(Base.metadata.sorted_tables):
            db.execute(table.delete())
        db.commit()

    main.create_manager_account()


@pytest.fixture
def client():
    with TestClient(main.app) as test_client:
        yield test_client


@pytest.fixture
def manager_token(client):
    response = client.post(
        "/login",
        json={
            "login": "admin_test",
            "password": "AdminTest123456"
        }
    )

    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture
def user_token(client):
    client.post(
        "/users",
        json={
            "nom": "Utilisateur Test",
            "email": "utilisateur@test.fr",
            "login": "utilisateur_test",
            "password": "Utilisateur123"
        }
    )

    response = client.post(
        "/login",
        json={
            "login": "utilisateur_test",
            "password": "Utilisateur123"
        }
    )

    assert response.status_code == 200
    return response.json()["access_token"]


from models import (
    Destination,
    Theme,
    Logement,
    Transport,
    TypeSejour,
    TypeActivite,
    Voyageur,
)


@pytest.fixture
def reference_data():
    with SessionLocal() as db:
        destination = Destination(ville="Paris", region="Île-de-France")
        theme = Theme(theme="Culture")
        logement = Logement(type_logement="Hôtel")
        transport = Transport(type_transport="Train")
        type_sejour = TypeSejour(type_sejour="Week-end")
        activite = TypeActivite(type="Musée")
        voyageur = Voyageur(type_voyageur="Adulte")

        db.add_all([
            destination,
            theme,
            logement,
            transport,
            type_sejour,
            activite,
            voyageur,
        ])
        db.commit()

        return {
            "destination": destination.id,
            "theme": theme.id,
            "logement": logement.id,
            "transport": transport.id,
            "type_sejour": type_sejour.id,
            "activite": activite.id,
            "voyageur": voyageur.id,
        }