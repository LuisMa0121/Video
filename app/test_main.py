from app.main import app


def test_health_ok():
    client = app.test_client()
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"


def test_create_item_success():
    client = app.test_client()
    res = client.post("/items", json={"name": "Laptop"})
    assert res.status_code == 201
    assert res.get_json()["name"] == "Laptop"


def test_create_item_validation_error():
    client = app.test_client()
    res = client.post("/items", json={"name": ""})
    assert res.status_code == 400
    assert "error" in res.get_json()
