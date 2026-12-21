def test_register_owner(flask_client):
    response = flask_client.post(
        "/owners",
        json={
            "name": "Aarav Sharma",
            "email": "aarav@example.com"
        }
    )

    assert response.status_code == 201
    data = response.get_json()

    assert data["name"] == "Aarav Sharma"
    assert data["email"] == "aarav@example.com"
    assert "id" in data


def test_register_home(flask_client):
    owner_response = flask_client.post(
        "/owners",
        json={
            "name": "Aarav Sharma",
            "email": "aarav@example.com"
        }
    )

    owner_id = owner_response.get_json()["id"]

    response = flask_client.post(
        f"/owners/{owner_id}/homes",
        json={
            "address": "12 Park Street",
            "city": "Chennai",
            "rebuild_value": 4500000
        }
    )

    assert response.status_code == 201
    data = response.get_json()

    assert data["owner_id"] == owner_id
    assert data["city"] == "Chennai"
    assert data["address"] == "12 Park Street"


def test_get_owner(flask_client):
    owner_response = flask_client.post(
        "/owners",
        json={
            "name": "Aarav Sharma",
            "email": "aarav@example.com"
        }
    )

    owner_id = owner_response.get_json()["id"]

    response = flask_client.get(f"/owners/{owner_id}")

    assert response.status_code == 200
    assert response.get_json()["id"] == owner_id


def test_get_homes(flask_client):
    owner_response = flask_client.post(
        "/owners",
        json={
            "name": "Aarav Sharma",
            "email": "aarav@example.com"
        }
    )

    owner_id = owner_response.get_json()["id"]

    flask_client.post(
        f"/owners/{owner_id}/homes",
        json={
            "address": "12 Park Street",
            "city": "Chennai",
            "rebuild_value": 4500000
        }
    )

    response = flask_client.get("/homes")

    assert response.status_code == 200
    assert len(response.get_json()) == 1


def test_duplicate_owner_email(flask_client):
    payload = {
        "name": "Aarav Sharma",
        "email": "aarav@example.com"
    }

    flask_client.post("/owners", json=payload)
    response = flask_client.post("/owners", json=payload)

    assert response.status_code == 409