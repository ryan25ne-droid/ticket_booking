from datetime import date, timedelta

def event_body(**overrides):
    body = {"name": "Test Show", "event_date": str(date.today() + timedelta(days=30)),
            "rows": 2, "seats_per_row": 5, "price": 100}
    body.update(overrides)
    return body

def test_create_event_requires_login(client):
    assert client.post("/events", json=event_body()).status_code == 401

def test_normal_user_cannot_create_event(client, user_token):
    resp = client.post("/events", json=event_body(),
                       headers={"Authorization": f"Bearer {user_token}"})
    assert resp.status_code == 403

def test_admin_creates_event_with_seats(client, admin_token):
    resp = client.post("/events", json=event_body(),
                       headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code == 201
    event_id = resp.json()["event_id"]
    seats = client.get(f"/events/{event_id}/seats").json()
    assert len(seats) == 10          # 2 rows x 5 seats

def test_past_date_rejected(client, admin_token):
    past = str(date.today() - timedelta(days=1))
    resp = client.post("/events", json=event_body(event_date=past),
                       headers={"Authorization": f"Bearer {admin_token}"})
    assert resp.status_code == 400