# used to test endpoints

from fastapi.testclient import TestClient
from api import app

client = TestClient(app)        #instance of TestClient

def test_list_events():
    response = client.get("/events")
    assert response.status_code == 200

def test_double_booking_returns_409():
    body = {"user_id": 1, "event_id": 1, "seat_id": 5}
    assert client.post("/bookings", json = body).status_code == 201
    assert client.post("/bookings", json = body).status_code == 409

def test_events_content():
    response = client.get("/events")
    data = response.json()  # converts the JSON into normal Python lists and dictionaries
    assert len(data) == 2
    assert data[0]["name"] == "Concert"

def test_book_a_seat():
    body = {"user_id": 1, "event_id": 1, "seat_id": 5}
    response = client.post("/bookings", json=body)
    assert response.status_code == 201
    assert response.json()["seat"] == "A5"

# An error on purpose. event 99 doesn't exist
def test_booking_unknown_event_returns_404():
    body = {"user_id": 1, "event_id": 99, "seat_id": 1}
    response = client.post("/bookings", json=body)
    assert response.status_code == 404