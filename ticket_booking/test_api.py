def test_list_events(client):
    response = client.get("/events")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_seats_for_event(client):
    response = client.get("/events/1/seats")
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_get_seats_unknown_event_returns_404(client):
    response = client.get("/events/99/seats")
    assert response.status_code == 404


def test_book_seat(client):
    response = client.post("/bookings", json={"user_id": 1, "event_id": 1, "seat_id": 1})
    assert response.status_code == 201


def test_double_booking_returns_409(client):
    body = {"user_id": 1, "event_id": 1, "seat_id": 1}
    assert client.post("/bookings", json=body).status_code == 201
    assert client.post("/bookings", json=body).status_code == 409


def test_booked_seat_disappears_from_available(client):
    client.post("/bookings", json={"user_id": 1, "event_id": 1, "seat_id": 1})
    seats = client.get("/events/1/seats").json()
    assert 1 not in [s["id"] for s in seats]


def test_unknown_user_returns_404(client):
    response = client.post("/bookings", json={"user_id": 99, "event_id": 1, "seat_id": 1})
    assert response.status_code == 404


def test_unknown_event_returns_404(client):
    response = client.post("/bookings", json={"user_id": 1, "event_id": 99, "seat_id": 1})
    assert response.status_code == 404


def test_unknown_seat_returns_404(client):
    response = client.post("/bookings", json={"user_id": 1, "event_id": 1, "seat_id": 99})
    assert response.status_code == 404


def test_past_event_returns_400(client):
    response = client.post("/bookings", json={"user_id": 1, "event_id": 2, "seat_id": 4})
    assert response.status_code == 400


def test_cancel_frees_seat(client):
    booking = client.post("/bookings", json={"user_id": 1, "event_id": 1, "seat_id": 1}).json()
    response = client.delete(f"/bookings/{booking['booking_id']}", params={"user_id": 1})
    assert response.status_code == 200
    seats = client.get("/events/1/seats").json()
    assert 1 in [s["id"] for s in seats]


def test_cancel_twice_returns_409(client):
    booking = client.post("/bookings", json={"user_id": 1, "event_id": 1, "seat_id": 1}).json()
    url = f"/bookings/{booking['booking_id']}"
    assert client.delete(url, params={"user_id": 1}).status_code == 200
    assert client.delete(url, params={"user_id": 1}).status_code == 409


def test_cannot_cancel_someone_elses_booking(client):
    booking = client.post("/bookings", json={"user_id": 1, "event_id": 1, "seat_id": 1}).json()
    response = client.delete(f"/bookings/{booking['booking_id']}", params={"user_id": 2})
    assert response.status_code == 403


def test_cancel_unknown_booking_returns_404(client):
    response = client.delete("/bookings/999", params={"user_id": 1})
    assert response.status_code == 404


def test_my_bookings_only_shows_own(client):
    client.post("/bookings", json={"user_id": 1, "event_id": 1, "seat_id": 1})
    assert len(client.get("/users/1/bookings").json()) == 1
    assert client.get("/users/2/bookings").json() == []


def test_cancelled_booking_not_in_my_bookings(client):
    booking = client.post("/bookings", json={"user_id": 1, "event_id": 1, "seat_id": 1}).json()
    client.delete(f"/bookings/{booking['booking_id']}", params={"user_id": 1})
    assert client.get("/users/1/bookings").json() == []