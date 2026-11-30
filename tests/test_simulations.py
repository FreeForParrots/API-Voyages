from datetime import date, timedelta

from models import (
    Simulation,
    SimulationRapide,
    SimulationDestination,
    SimulationTheme,
    IncluType,
    IncluVoyageur,
)
from database import SessionLocal


def detailed_payload(ref):
    depart = date.today() + timedelta(days=30)

    return {
        "budget": 1200,
        "date_depart": depart.isoformat(),
        "date_retour": (depart + timedelta(days=7)).isoformat(),
        "flexibilite_dates": 3,
        "ville_depart": "Agen",
        "ville_retour": "Agen",
        "id_type_sejour": ref["type_sejour"],
        "id_logement": ref["logement"],
        "id_transport": ref["transport"],
        "destinations": [
            {
                "id_destination": ref["destination"],
                "priorite": 1
            }
        ],
        "themes": [ref["theme"]],
        "activites": [ref["activite"]],
        "participants": [
            {
                "id_voyageur": ref["voyageur"],
                "nombre": 2
            }
        ],
        "besoin_specifique": "Aucun",
        "attentes": "Visiter la ville",
        "animaux": False
    }


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_simulation_rapide(client, reference_data):
    response = client.post(
        "/simulations-rapides",
        json={
            "id_destination": reference_data["destination"],
            "budget": 1000,
            "duree_jours": 5
        }
    )

    assert response.status_code == 201
    assert response.json()["id"] > 0
    assert response.json()["code_reprise"]
    assert "message" in response.json()


def test_simulation_rapide_destination_inconnue(client):
    response = client.post(
        "/simulations-rapides",
        json={
            "id_destination": 99999,
            "budget": 1000,
            "duree_jours": 5
        }
    )

    assert response.status_code == 404


def test_simulation_rapide_budget_invalide(client, reference_data):
    response = client.post(
        "/simulations-rapides",
        json={
            "id_destination": reference_data["destination"],
            "budget": 50,
            "duree_jours": 5
        }
    )

    assert response.status_code == 422


def test_simulation_rapide_contact_sans_consentement(client, reference_data):
    response = client.post(
        "/simulations-rapides",
        json={
            "id_destination": reference_data["destination"],
            "budget": 1000,
            "duree_jours": 5,
            "email": "test@example.com",
            "consentement": False
        }
    )

    assert response.status_code == 422


def test_simulation_rapide_limite_trois_par_heure(client, reference_data):
    payload = {
        "id_destination": reference_data["destination"],
        "budget": 1000,
        "duree_jours": 5
    }

    for _ in range(3):
        response = client.post("/simulations-rapides", json=payload)
        assert response.status_code == 201

    response = client.post("/simulations-rapides", json=payload)

    assert response.status_code == 429


def test_simulation_rapide_code_non_stocke_en_clair(client, reference_data):
    response = client.post(
        "/simulations-rapides",
        json={
            "id_destination": reference_data["destination"],
            "budget": 1000,
            "duree_jours": 5
        }
    )

    code = response.json()["code_reprise"]

    with SessionLocal() as db:
        simulation = db.query(SimulationRapide).filter(
            SimulationRapide.id == response.json()["id"]
        ).first()

        assert simulation is not None
        assert simulation.code_reprise_hash != code
        assert len(simulation.code_reprise_hash) == 64


def test_creation_simulation_sans_authentification(client, reference_data):
    response = client.post(
        "/simulations",
        json=detailed_payload(reference_data)
    )

    assert response.status_code == 401


def test_creation_simulation_detaillee(client, user_token, reference_data):
    response = client.post(
        "/simulations",
        json=detailed_payload(reference_data),
        headers=auth(user_token)
    )

    assert response.status_code == 201
    assert response.json()["id"] > 0

    simulation_id = response.json()["id"]

    with SessionLocal() as db:
        simulation = db.query(Simulation).filter(
            Simulation.id == simulation_id
        ).first()

        assert simulation is not None
        assert simulation.statut == "Brouillon"

        assert db.query(SimulationDestination).filter_by(
            id_simulation=simulation_id
        ).count() == 1

        assert db.query(SimulationTheme).filter_by(
            id_simulation=simulation_id
        ).count() == 1

        assert db.query(IncluType).filter_by(
            id_simulation=simulation_id
        ).count() == 1

        assert db.query(IncluVoyageur).filter_by(
            id_simulation=simulation_id
        ).count() == 1


def test_creation_simulation_destination_inconnue(
    client, user_token, reference_data
):
    payload = detailed_payload(reference_data)
    payload["destinations"][0]["id_destination"] = 99999

    response = client.post(
        "/simulations",
        json=payload,
        headers=auth(user_token)
    )

    assert response.status_code == 422


def test_creation_simulation_date_invalide(
    client, user_token, reference_data
):
    payload = detailed_payload(reference_data)
    payload["date_retour"] = payload["date_depart"]

    response = client.post(
        "/simulations",
        json=payload,
        headers=auth(user_token)
    )

    assert response.status_code == 422


def test_liste_simulations_membre(client, user_token, reference_data):
    client.post(
        "/simulations",
        json=detailed_payload(reference_data),
        headers=auth(user_token)
    )

    response = client.get(
        "/simulations",
        headers=auth(user_token)
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert len(response.json()["simulations"]) == 1


def test_detail_simulation(client, user_token, reference_data):
    creation = client.post(
        "/simulations",
        json=detailed_payload(reference_data),
        headers=auth(user_token)
    )

    simulation_id = creation.json()["id"]

    response = client.get(
        f"/simulations/{simulation_id}",
        headers=auth(user_token)
    )

    assert response.status_code == 200
    assert response.json()["statut"] == "Brouillon"
    assert response.json()["destination"]["ville"] == "Paris"
    assert len(response.json()["participants"]) == 1


def test_simulation_inaccessible_a_un_autre_membre(
    client, user_token, reference_data
):
    creation = client.post(
        "/simulations",
        json=detailed_payload(reference_data),
        headers=auth(user_token)
    )

    simulation_id = creation.json()["id"]

    client.post(
        "/users",
        json={
            "nom": "Autre utilisateur",
            "email": "autre@test.fr",
            "login": "autre",
            "password": "AutreUser12345"
        }
    )

    login = client.post(
        "/login",
        json={
            "login": "autre",
            "password": "AutreUser12345"
        }
    )

    other_token = login.json()["access_token"]

    response = client.get(
        f"/simulations/{simulation_id}",
        headers=auth(other_token)
    )

    assert response.status_code == 404


def test_envoi_simulation(client, user_token, reference_data):
    creation = client.post(
        "/simulations",
        json=detailed_payload(reference_data),
        headers=auth(user_token)
    )

    simulation_id = creation.json()["id"]

    response = client.post(
        f"/simulations/{simulation_id}/envoyer",
        headers=auth(user_token)
    )

    assert response.status_code == 200
    assert response.json()["statut"] == "En attente"


def test_double_envoi_simulation(client, user_token, reference_data):
    creation = client.post(
        "/simulations",
        json=detailed_payload(reference_data),
        headers=auth(user_token)
    )

    simulation_id = creation.json()["id"]
    url = f"/simulations/{simulation_id}/envoyer"

    first = client.post(url, headers=auth(user_token))
    second = client.post(url, headers=auth(user_token))

    assert first.status_code == 200
    assert second.status_code == 409


def test_modification_simulation(client, user_token, reference_data):
    creation = client.post(
        "/simulations",
        json=detailed_payload(reference_data),
        headers=auth(user_token)
    )

    simulation_id = creation.json()["id"]
    payload = detailed_payload(reference_data)
    payload["budget"] = 2000

    response = client.put(
        f"/simulations/{simulation_id}",
        json=payload,
        headers=auth(user_token)
    )

    assert response.status_code == 200
    assert response.json()["id_simulation"] == simulation_id

    with SessionLocal() as db:
        simulation = db.query(Simulation).filter_by(
            id=simulation_id
        ).first()

        assert simulation.budget == 2000


def test_modification_simulation_envoyee_refusee(
    client, user_token, reference_data
):
    creation = client.post(
        "/simulations",
        json=detailed_payload(reference_data),
        headers=auth(user_token)
    )

    simulation_id = creation.json()["id"]

    client.post(
        f"/simulations/{simulation_id}/envoyer",
        headers=auth(user_token)
    )

    response = client.put(
        f"/simulations/{simulation_id}",
        json=detailed_payload(reference_data),
        headers=auth(user_token)
    )

    assert response.status_code == 409