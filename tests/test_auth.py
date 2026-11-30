def test_login_reussi(client):
    client.post(
        "/users",
        json={
            "nom": "Jean Test",
            "email": "jean@test.fr",
            "login": "jean",
            "password": "JeanTest12345"
        }
    )

    response = client.post(
        "/login",
        json={
            "login": "jean",
            "password": "JeanTest12345"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_mauvais_mot_de_passe(client):
    response = client.post(
        "/login",
        json={
            "login": "inconnu",
            "password": "Mauvais123456"
        }
    )

    assert response.status_code == 401


def test_profile_sans_token(client):
    response = client.get("/profile")

    assert response.status_code == 401


def test_profile_avec_token(client, user_token):
    response = client.get(
        "/profile",
        headers={"Authorization": f"Bearer {user_token}"}
    )

    assert response.status_code == 200