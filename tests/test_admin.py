from datetime import date, timedelta

from models import Simulation, HistoriqueStatut
from database import SessionLocal


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def create_simulation(client, user_token, ref):
    depart = date.today() + timedelta(days=30)

    payload = {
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
        "activites": [],
        "participants": [
            {
                "id_voyageur": ref["voyageur"],
                "nombre": 2
            }
        ],
        "animaux": False
    }

    response = client.post(
        "/simulations",
        json=payload,
        headers=auth(user_token)
    )

    assert response.status_code == 201
    return response.json()["id"]


def test_admin_interdit_aux_membres(client, user_token):
    response = client.get(
        "/admin/simulations",
        headers=auth(user_token)
    )

    assert response.status_code == 403


def test_liste_simulations_admin(
    client, manager_token, user_token, reference_data
):
    create_simulation(client, user_token, reference_data)

    response = client.get(
        "/admin/simulations",
        headers=auth(manager_token)
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_filtre_statut_invalide(client, manager_token):
    response = client.get(
        "/admin/simulations?statut=Inconnu",
        headers=auth(manager_token)
    )

    assert response.status_code == 422


def test_filtre_dates_invalides(client, manager_token):
    response = client.get(
        "/admin/simulations?date_debut=2027-12-20&date_fin=2027-12-01",
        headers=auth(manager_token)
    )

    assert response.status_code == 422


def test_transition_statut_complete(
    client, manager_token, user_token, reference_data
):
    simulation_id = create_simulation(
        client, user_token, reference_data
    )

    # Une simulation doit d'abord être envoyée par le membre.
    response = client.post(
        f"/simulations/{simulation_id}/envoyer",
        headers=auth(user_token)
    )
    assert response.status_code == 200

    transitions = [
        "En discussion",
        "Devis envoyé",
        "Clôturée"
    ]

    for statut in transitions:
        response = client.put(
            f"/admin/simulations/{simulation_id}/statut",
            json={"statut": statut},
            headers=auth(manager_token)
        )

        assert response.status_code == 200
        assert response.json()["nouveau_statut"] == statut


def test_transition_statut_interdite(
    client, manager_token, user_token, reference_data
):
    simulation_id = create_simulation(
        client, user_token, reference_data
    )

    response = client.put(
        f"/admin/simulations/{simulation_id}/statut",
        json={"statut": "Clôturée"},
        headers=auth(manager_token)
    )

    assert response.status_code == 400


def test_historique_statuts(
    client, manager_token, user_token, reference_data
):
    simulation_id = create_simulation(
        client, user_token, reference_data
    )

    client.post(
        f"/simulations/{simulation_id}/envoyer",
        headers=auth(user_token)
    )

    client.put(
        f"/admin/simulations/{simulation_id}/statut",
        json={"statut": "En discussion"},
        headers=auth(manager_token)
    )

    response = client.get(
        f"/admin/simulations/{simulation_id}/historique",
        headers=auth(manager_token)
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["ancien_statut"] == "En attente"
    assert response.json()[0]["nouveau_statut"] == "En discussion"


def test_historique_simulation_inexistante(client, manager_token):
    response = client.get(
        "/admin/simulations/99999/historique",
        headers=auth(manager_token)
    )

    assert response.status_code == 404


def test_visiteurs_a_rappeler(
    client, manager_token, reference_data
):
    client.post(
        "/simulations-rapides",
        json={
            "id_destination": reference_data["destination"],
            "budget": 1000,
            "duree_jours": 5,
            "email": "visiteur@test.fr",
            "consentement": True
        }
    )

    response = client.get(
        "/admin/visiteurs-a-rappeler",
        headers=auth(manager_token)
    )

    assert response.status_code == 200
    assert any(
        visiteur["email"] == "visiteur@test.fr"
        for visiteur in response.json()
    )


def test_desactivation_propre_compte_interdite(
    client, manager_token
):
    response = client.patch(
        "/admin/membres/1/role",
        json={"role": "desactive"},
        headers=auth(manager_token)
    )

    # Ce test suppose que le compte gérante créé par les fixtures
    # possède l'identifiant 1.
    assert response.status_code == 400