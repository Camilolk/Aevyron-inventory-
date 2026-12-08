import pytest
from fastapi.testclient import TestClient
from app import main
from app.security import hash_password

@pytest.fixture(autouse=True)
def reset_store(tmp_path, monkeypatch):
    monkeypatch.setattr(main, 'DB_PATH', str(tmp_path / 'test.sqlite3'))

client = TestClient(main.app)

@pytest.fixture(autouse=True)
def authenticate(reset_store):
    with main.database() as db:
        db.execute('INSERT INTO users VALUES(?,?,?)', ('admin', hash_password('test-password-123'), 'admin'))
    token = client.post('/auth/login', json={'username':'admin','password':'test-password-123'}).json()['token']
    client.headers['Authorization'] = 'Bearer ' + token
    yield
    client.headers.pop('Authorization', None)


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

def test_role_permissions():
    assert client.post('/users', json={'username':'worker','password':'test-password-456','role':'warehouse'}).status_code == 201
    with TestClient(main.app) as worker:
        assert worker.get('/products').status_code == 401
        token = worker.post('/auth/login', json={'username':'worker','password':'test-password-456'}).json()['token']
        worker.headers['Authorization'] = 'Bearer ' + token
        assert worker.get('/products').status_code == 200
        assert worker.post('/products', json={'sku':'X','name':'Box','price':1}).status_code == 403
        assert worker.post('/auth/logout').status_code == 200
        assert worker.get('/products').status_code == 401


def test_guest_read_only():
    product = client.post('/products', json={'sku':'DEMO','name':'Demo item','price':10,'stock':5}).json()
    with main.database() as db:
        db.execute('INSERT INTO users VALUES(?,?,?)', ('guest', hash_password('test-guest-password'), 'guest'))
    with TestClient(main.app) as guest:
        login = guest.post('/auth/login', json={'username':'guest','password':'test-guest-password'})
        assert login.status_code == 200
        guest.headers['Authorization'] = 'Bearer ' + login.json()['token']
        for path in ('/products','/dashboard','/categories','/suppliers',f"/products/{product['id']}/movements"):
            assert guest.get(path).status_code == 200
        for ext in ('csv','xlsx','pdf'):
            assert guest.get('/reports/inventory.'+ext).status_code == 200
        assert guest.post('/products', json={'sku':'NEW','name':'New','price':1}).status_code == 403
        assert guest.post(f"/products/{product['id']}/movements", json={'kind':'out','quantity':1}).status_code == 403
        assert guest.post('/categories', json={'name':'New'}).status_code == 403
        assert guest.post('/suppliers', json={'name':'New'}).status_code == 403
        assert guest.patch(f"/products/{product['id']}/classification", json={'category_id':None,'supplier_id':None}).status_code == 403
        assert guest.get('/users').status_code == 403
        assert guest.post('/users', json={'username':'other','password':'test-password-123','role':'admin'}).status_code == 403
        assert guest.get('/products').json()[0]['stock'] == 5
