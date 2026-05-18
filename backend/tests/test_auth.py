from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_auth_register_and_login():
    # Register
    reg_data = {
        "shop_name": "Test Pharmacy",
        "shop_owner": "Test Owner",
        "shop_phone": "01700000000",
        "shop_address": "Test Address",
        "name": "Test Admin",
        "email": "test@pharmacy.com",
        "password": "testpass123"
    }
    r = client.post("/api/auth/register", json=reg_data)
    assert r.status_code == 200
    tokens = r.json()["tokens"]
    assert "access_token" in tokens

    # Login
    login_data = {"email": "test@pharmacy.com", "password": "testpass123"}
    r2 = client.post("/api/auth/login", json=login_data)
    assert r2.status_code == 200
    assert "access_token" in r2.json()