# This file tests concurrency by sending 20 requests simultaneously
import threading
from concurrent.futures import ThreadPoolExecutor
from fastapi.testclient import TestClient
from api import app

def test_only_one_user_gets_the_seat():
    n = 20
    barrier = threading.Barrier(n)   # makes all threads start together
    body = {"user_id": 1, "event_id": 1, "seat_id": 4}

    def attempt_booking(_):
        client = TestClient(app)     # one client per thread
        barrier.wait()               # everyone waits here, then all fire at once
        return client.post("/bookings", json=body).status_code

    with ThreadPoolExecutor(max_workers=n) as pool:
        results = list(pool.map(attempt_booking, range(n)))

    assert results.count(201) == 1
    assert results.count(409) == n - 1