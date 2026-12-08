import pytest
from fastapi.testclient import TestClient
from app import main

@pytest.fixture(autouse=True)
def reset_store(tmp_path, monkeypatch):
    monkeypatch.setattr(main, 'DB_PATH', str(tmp_path / 'test.sqlite3'))

client = TestClient(main.app)

def test_create_and_move_stock():
    created = client.post("/products", json={"sku": "A-001", "name": "Widget", "price": "12.50", "stock": 3})
    assert created.status_code == 201
    product_id = created.json()["id"]

    assert client.post(f"/products/{product_id}/movements", json={"kind": "in", "quantity": 4}).status_code == 201
    assert client.post(f"/products/{product_id}/movements", json={"kind": "out", "quantity": 2}).status_code == 201
    assert client.get("/products").json()[0]["stock"] == 5
    assert len(client.get(f"/products/{product_id}/movements").json()) == 3

def test_cannot_oversell():
    product = client.post("/products", json={"sku": "B-002", "name": "Box", "price": 5, "stock": 1}).json()
    result = client.post(f"/products/{product['id']}/movements", json={"kind": "out", "quantity": 2})
    assert result.status_code == 409
    assert client.get("/products").json()[0]["stock"] == 1

def test_duplicate_sku_rejected():
    payload = {"sku": "DUP", "name": "Box", "price": 5}
    assert client.post("/products", json=payload).status_code == 201
    assert client.post("/products", json=payload).status_code == 409
