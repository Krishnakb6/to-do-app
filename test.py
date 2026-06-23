import pytest
from app import app, db
from model import User


@pytest.fixture
def client():
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = 'postgresql://postgres:postgres@localhost:5432/restapi'

    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()

def get_token(client):
    client.post("/register", json={
        "username": "testuser",
        "password": "testpass"
    })

    res = client.post("/login", json={
        "username": "testuser",
        "password": "testpass"
    })

    return res.get_json()["access_token"]


def auth_headers(client):
    token = get_token(client)
    return {"Authorization": f"Bearer {token}"}



def test_create_task(client):
    res = client.post(
        "/tasks",
        json={"task": "milk", "status": "pending"},
        headers=auth_headers(client)
    )
    assert res.status_code == 201
    assert res.get_json()["task"] == "milk"


def test_create_no_json(client):
    res = client.post("/tasks", headers=auth_headers(client))
    assert res.status_code == 400


def test_missing_task(client):
    res = client.post(
        "/tasks",
        json={"status": "pending"},
        headers=auth_headers(client)
    )
    assert res.status_code == 400


def test_missing_status(client):
    res = client.post(
        "/tasks",
        json={"task": "milk"},
        headers=auth_headers(client)
    )
    assert res.status_code == 400


def test_get_task(client):
    client.post(
        "/tasks",
        json={"task": "milk", "status": "pending"},
        headers=auth_headers(client)
    )

    res = client.get(
        "/tasks/1",
        headers=auth_headers(client)
    )
    assert res.status_code == 200


def test_get_missing(client):
    res = client.get(
        "/tasks/1",
        headers=auth_headers(client)
    )
    assert res.status_code == 404


def test_update_task(client):
    client.post(
        "/tasks",
        json={"task": "milk", "status": "pending"},
        headers=auth_headers(client)
    )

    res = client.put(
        "/tasks/milk",
        json={"task": "milk", "status": "done"},
        headers=auth_headers(client)
    )

    assert res.status_code == 200
    assert res.get_json()["status"] == "done"


def test_update_missing(client):
    res = client.put(
        "/tasks/X",
        json={"task": "X", "status": "done"},
        headers=auth_headers(client)
    )
    assert res.status_code == 404


def test_update_invalid_json(client):
    client.post(
        "/tasks",
        json={"task": "milk", "status": "pending"},
        headers=auth_headers(client)
    )

    res = client.put(
        "/tasks/milk",
        headers=auth_headers(client)
    )
    assert res.status_code == 400


def test_delete_task(client):
    client.post(
        "/tasks",
        json={"task": "milk", "status": "pending"},
        headers=auth_headers(client)
    )

    res = client.delete(
        "/tasks/milk",
        headers=auth_headers(client)
    )
    assert res.status_code == 200


def test_delete_missing(client):
    res = client.delete(
        "/tasks/Unknown",
        headers=auth_headers(client)
    )
    assert res.status_code == 404


def test_duplicate_task(client):
    headers = auth_headers(client)

    client.post(
        "/tasks",
        json={"task": "A", "status": "pending"},
        headers=headers
    )

    res = client.post(
    "/tasks",
    json={"task": "A", "status": "pending"},
    headers=headers
)
    assert res.status_code == 400


def test_empty_values(client):
    res = client.post(
        "/tasks",
        json={"task": "", "status": ""},
        headers=auth_headers(client)
    )
    assert res.status_code == 400


def test_special_chars(client):
    res = client.post(
        "/tasks",
        json={"task": "@#$%", "status": "pending"},
        headers=auth_headers(client)
    )
    assert res.status_code == 201