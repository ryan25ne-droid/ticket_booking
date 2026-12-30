# This file tests concurrency by sending 20 requests simultaneously
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient

from api import app
from database import get_connection

def make_user_token(client, i):
    email = f"user{i}_{uuid.uuid4().hex[:6]}@example.com"
    client.post("/register", json={"name": f"User {i}", "email": email, "password": "secret1234"})
    resp = client.post("/login", data={"username": email, "password": "secret1234"})
    return resp.json()["access_token"]

def test_only_one_of_20_users_gets_the_seat():
    n = 20
    seat_id, event_id = 4, 1          # use a seat no other test touches

# Setup- 20 users, each with a token (done BEFORE the race starts)
    setup_client = TestClient(app)
    tokens = [make_user_token(setup_client, i) for i in range(n)]

    barrier = threading.Barrier(n)

    def attempt(token):
        client = TestClient(app)       # one client per thread
        barrier.wait()                 # all threads release together
        resp = client.post(
            "/bookings",
            json={"event_id": event_id, "seat_id": seat_id},
            headers={"Authorization": f"Bearer {token}"},
        )
        return resp.status_code

    with ThreadPoolExecutor(max_workers=n) as pool:
        results = list(pool.map(attempt, tokens))

    assert results.count(201) == 1
    assert results.count(409) == n - 1

# Check the database too, not just the HTTP responses
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) AS c FROM bookings "
                "WHERE seat_id = %s AND is_cancelled = FALSE", (seat_id,))
            assert cur.fetchone()["c"] == 1
    finally:
        conn.close()