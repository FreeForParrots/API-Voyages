def test_creation_utilisateur(client):
    response = client.post(
        "/users",
        json={
            "nom": "Marie Test",
            "email": "marie@test.fr",
            "login": "marie",
            "password": "MarieTest12345"
        }
    )

    assert response.status_code == 201
    assert response.json()["login"] == "marie"
    assert "password_hash" not in response.json()


def test_creation_utilisateur_mot_de_passe_invalide(client):
    response = client.post(
        "/users",
        json={
            "nom": "Paul",
            "email": "paul@test.fr",
            "login": "paul",
            "password": "test"
        }
    )

    assert response.status_code == 422


def test_creation_utilisateur_doublon(client):
    donnees = {
        "nom": "Marie Test",
        "email": "marie@test.fr",
        "login": "marie",
        "password": "MarieTest12345"
    }

    client.post("/users", json=donnees)
    response = client.post("/users", json=donnees)

    assert response.status_code == 400