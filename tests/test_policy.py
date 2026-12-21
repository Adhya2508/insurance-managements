
def create_home(client):
    owner_response = client.post(
        "/owners",
        json={
            "name": "Aarav Sharma",
            "email": "aarav@example.com"
        }
    )

    owner_id = owner_response.json["id"]

    home_response = client.post(
        f"/owners/{owner_id}/homes",
        json={
            "address": "12 Park Street",
            "city": "Chennai",
            "rebuild_value": 4500000
        }
    )

    return home_response.json["id"]


def test_create_policy(fastapi_client, flask_client):
    home_id = create_home(flask_client)

    response = fastapi_client.post(
        f"/homes/{home_id}/policies",
        json={
            "policy_number": "POL001",
            "sum_insured": 500000,
            "start_date": "2026-01-01",
            "end_date": "2027-12-31"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["home_id"] == home_id
    assert data["policy_number"] == "POL001"
    assert data["status"] == "ACTIVE"
    assert float(data["annual_premium"]) == 1500.00
