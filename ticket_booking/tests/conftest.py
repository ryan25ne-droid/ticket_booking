'''
This is a file for shared setup that tests need. We never import or run it. When we run pytest, pytest looks for a file with exactly this name in our project folder, loads it and makes everything inside available to all your test files.

Without it, we would have to copy the same setup code into the top of every test file: connect to test database, empty the tables, insert the starting rows, create the client. conftest.py holds that code once

'''

import os
os.environ["DB_NAME"] = "ticket_booking_test"

import pytest
from fastapi.testclient import TestClient
from database import get_connection
from api import app

import uuid

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def user_token(client):
    email = f"user_{uuid.uuid4().hex[:6]}@example.com"
    client.post("/register", json={"name": "Normal", "email": email, "password": "secret1234"})
    resp = client.post("/login", data={"username": email, "password": "secret1234"})
    return resp.json()["access_token"]

@pytest.fixture(autouse=True)
def clean_db():
    conn = get_connection()
    with conn.cursor() as cur:
# 1) Empty all four tables
        cur.execute("SET FOREIGN_KEY_CHECKS = 0")
        for table in ["bookings", "seats", "events", "users"]:
            cur.execute(f"TRUNCATE TABLE {table}")
        cur.execute("SET FOREIGN_KEY_CHECKS = 1")

# 2) Insert the same known rows every time
        cur.execute(
            "INSERT INTO users (name, email) VALUES "
            "('Asha', 'asha@example.com'), ('Ravi', 'ravi@example.com')"
        )
        cur.execute(
            "INSERT INTO events (name, event_date) VALUES "
            "('Concert', '2099-01-15'), ('Old Show', '2020-01-01')"
        )
        cur.execute(
            "INSERT INTO seats (event_id, label, price) VALUES "
            "(1, 'A1', 100), (1, 'A2', 100), (1, 'A3', 100), (2, 'A1', 50)"
        )
    conn.commit()
    conn.close()

@pytest.fixture
def admin_token(client):
    email = f"admin_{uuid.uuid4().hex[:6]}@example.com"
    client.post("/register", json={"name": "Admin", "email": email, "password": "secret1234"})
    conn = get_connection()   # must point at the TEST database
    try:
        with conn.cursor() as cur:
            cur.execute("UPDATE users SET role='admin' WHERE email=%s", (email,))
        conn.commit()
    finally:
        conn.close()
    resp = client.post("/login", data={"username": email, "password": "secret1234"})
    return resp.json()["access_token"]