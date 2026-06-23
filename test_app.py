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



def test_create_task(client):
    res = client.post("/tasks", json={"task": "Buy milk", "status": "pending"})
    assert res.status_code == 201
    assert res.get_json()["task"] == "Buy milk"



def test_create_no_json(client):
    res = client.post("/tasks")
    assert res.status_code == 400



def test_missing_task(client):
    res = client.post("/tasks", json={"status": "pending"})
    assert res.status_code == 400


def test_missing_status(client):
    res = client.post("/tasks", json={"task": "Buy milk"})
    assert res.status_code == 400



def test_get_task(client):
    client.post("/tasks", json={"task": "Buy milk", "status": "pending"})
    res = client.get("/tasks/Buy milk")
    assert res.status_code == 200



def test_get_missing(client):
    res = client.get("/tasks/Unknown")
    assert res.status_code == 404



def test_update_task(client):
    client.post("/tasks", json={"task": "Buy milk", "status": "pending"})
    res = client.put("/tasks/Buy milk", json={"task": "Buy milk", "status": "done"})
    assert res.status_code == 200
    assert res.get_json()["status"] == "done"



def test_update_missing(client):
    res = client.put("/tasks/X", json={"task": "X", "status": "done"})
    assert res.status_code == 404



def test_update_invalid_json(client):
    client.post("/tasks", json={"task": "Buy milk", "status": "pending"})
    res = client.put("/tasks/Buy milk")
    assert res.status_code == 400



def test_delete_task(client):
    client.post("/tasks", json={"task": "Buy milk", "status": "pending"})
    res = client.delete("/tasks/Buy milk")
    assert res.status_code == 200



def test_delete_missing(client):
    res = client.delete("/tasks/Unknown")
    assert res.status_code == 404




def test_duplicate_task(client):
    client.post("/tasks", json={"task": "A", "status": "pending"})

    with pytest.raises(Exception):
        client.post("/tasks", json={"task": "A", "status": "pending"})



def test_empty_values(client):
    res = client.post("/tasks", json={"task": "", "status": ""})
    assert res.status_code == 400  



def test_special_chars(client):
    res = client.post("/tasks", json={"task": "@#$%", "status": "pending"})
    assert res.status_code == 201

