from secrets import token_urlsafe
import os, random
import pytest
from sqlalchemy.orm import Session
from fastapi.testclient import TestClient
from app.main import app, get_db, sessions, new_db


def pytest_collection_modifyitems(items):
    if (seed := os.getenv("ORDER_SEED")):
        random.Random(int(seed)).shuffle(items)


@pytest.fixture
def db_session():
    engine = new_db()
    with Session(engine) as session:
        yield session
    engine.dispose()


@pytest.fixture
def client(db_session, monkeypatch):
    for role in ("ADMIN", "VIEWER"):
        monkeypatch.setenv("BOOK_" + role + "_PASSWORD", token_urlsafe(16))
    monkeypatch.delenv("BOOK_RATES_URL", raising=False)
    app.dependency_overrides[get_db] = lambda: db_session
    try:
        with TestClient(app) as c:
            yield c
    finally:
        app.dependency_overrides.clear()
        sessions.clear()


def auth(client, role):
    r = client.post('/auth/login', json={'username': role,
                    'password': os.environ['BOOK_' + role.upper() + '_PASSWORD']})
    assert r.status_code == 200
    return {'Authorization': 'Bearer ' + r.json()['access_token']}


@pytest.fixture
def admin_headers(client):
    return auth(client, 'admin')


@pytest.fixture
def viewer_headers(client):
    return auth(client, 'viewer')


@pytest.fixture
def make_item(client, admin_headers):
    def make(name='Книга', price=120, copies=2):
        r = client.post('/books', headers=admin_headers,
                        json={'name': name, 'price': price, 'copies': copies})
        assert r.status_code == 201
        return r.json()
    return make

