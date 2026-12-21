
def test_complete_home_insurance_workflow(flask_client, fastapi_client):
    owner_response = flask_client.post(
        "/owners",
        json={
            "name": "Riya Sharma",
            "email": "riya@example.com"
        }
    )

    assert owner_response.status_code == 201
    owner_id = owner_response.json["id"]

    home_response = flask_client.post(
        f"/owners/{owner_id}/homes",
        json={
            "address": "22 MG Road",
            "city": "Bangalore",
            "rebuild_value": 6000000
        }
    )

    assert home_response.status_code == 201
    home_id = home_response.json["id"]

    policy_response = fastapi_client.post(
        f"/homes/{home_id}/policies",
        json={
            "policy_number": "WORKFLOW001",
            "sum_insured": 1000000,
            "start_date": "2026-01-01",
            "end_date": "2027-12-31"
        }
    )

    assert policy_response.status_code == 201
    policy_id = policy_response.json()["id"]

    get_response = fastapi_client.get(
        f"/policies/{policy_id}"
    )

    assert get_response.status_code == 200
    assert get_response.json()["status"] == "ACTIVE"

    cancel_response = fastapi_client.patch(
        f"/policies/{policy_id}/cancel"
    )

    assert cancel_response.status_code == 200

    final_response = fastapi_client.get(
        f"/policies/{policy_id}"
    )

    assert final_response.json()["status"] == "CANCELLED"
