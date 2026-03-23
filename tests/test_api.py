import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db
from app.models.user import User
from app.auth import hash_password

engine = create_engine("sqlite:///./test_ecommerce.db", connect_args={"check_same_thread": False})
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    # Admin kullanıcı oluştur
    db = TestSession()
    admin = User(email="admin@test.com", username="admin", hashed_password=hash_password("admin123"), role="admin")
    db.add(admin)
    db.commit()
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)


def get_admin_token():
    resp = client.post("/api/auth/login", json={"email": "admin@test.com", "password": "admin123"})
    return resp.json()["access_token"]


def get_user_token():
    client.post("/api/auth/register", json={"email": "user@test.com", "username": "testuser", "password": "user123"})
    resp = client.post("/api/auth/login", json={"email": "user@test.com", "password": "user123"})
    return resp.json()["access_token"]


def admin_headers():
    return {"Authorization": f"Bearer {get_admin_token()}"}


def user_headers():
    return {"Authorization": f"Bearer {get_user_token()}"}


def test_health():
    assert client.get("/health").status_code == 200


def test_register_and_login():
    resp = client.post("/api/auth/register", json={"email": "new@test.com", "username": "newuser", "password": "pass123"})
    assert resp.status_code == 201
    resp = client.post("/api/auth/login", json={"email": "new@test.com", "password": "pass123"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_category_crud():
    h = admin_headers()
    resp = client.post("/api/categories/", json={"name": "Elektronik", "description": "Elektronik ürünler"}, headers=h)
    assert resp.status_code == 201
    assert resp.json()["name"] == "Elektronik"

    resp = client.get("/api/categories/")
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_category_requires_admin():
    h = user_headers()
    resp = client.post("/api/categories/", json={"name": "Test"}, headers=h)
    assert resp.status_code == 403


def test_product_crud():
    h = admin_headers()
    client.post("/api/categories/", json={"name": "Telefon"}, headers=h)
    resp = client.post("/api/products/", json={"name": "iPhone", "price": 50000, "stock": 10, "category_id": 1}, headers=h)
    assert resp.status_code == 201

    resp = client.get("/api/products/")
    assert len(resp.json()) == 1

    resp = client.get("/api/products/1")
    assert resp.json()["name"] == "iPhone"


def test_product_filter():
    h = admin_headers()
    client.post("/api/categories/", json={"name": "Tech"}, headers=h)
    client.post("/api/products/", json={"name": "Laptop", "price": 30000, "stock": 5, "category_id": 1}, headers=h)
    client.post("/api/products/", json={"name": "Mouse", "price": 500, "stock": 20, "category_id": 1}, headers=h)

    resp = client.get("/api/products/?min_price=1000")
    assert len(resp.json()) == 1

    resp = client.get("/api/products/?search=mouse")
    assert len(resp.json()) == 1


def test_cart_and_order_flow():
    h_admin = admin_headers()
    h_user = user_headers()

    # Kategori ve ürün oluştur
    client.post("/api/categories/", json={"name": "Giyim"}, headers=h_admin)
    client.post("/api/products/", json={"name": "Tişört", "price": 200, "stock": 50, "category_id": 1}, headers=h_admin)
    client.post("/api/products/", json={"name": "Pantolon", "price": 400, "stock": 30, "category_id": 1}, headers=h_admin)

    # Sepete ekle
    resp = client.post("/api/cart/", json={"product_id": 1, "quantity": 2}, headers=h_user)
    assert resp.status_code == 201
    client.post("/api/cart/", json={"product_id": 2, "quantity": 1}, headers=h_user)

    # Sepeti gör
    resp = client.get("/api/cart/", headers=h_user)
    assert resp.status_code == 200
    assert resp.json()["total"] == 800.0  # 200*2 + 400*1

    # Sipariş ver
    resp = client.post("/api/orders/", headers=h_user)
    assert resp.status_code == 201
    assert resp.json()["total_price"] == 800.0
    assert resp.json()["status"] == "pending"

    # Sepet boşalmış mı
    resp = client.get("/api/cart/", headers=h_user)
    assert resp.json()["total"] == 0.0

    # Siparişleri listele
    resp = client.get("/api/orders/", headers=h_user)
    assert len(resp.json()) == 1


def test_empty_cart_order():
    h = user_headers()
    resp = client.post("/api/orders/", headers=h)
    assert resp.status_code == 400


def test_insufficient_stock():
    h_admin = admin_headers()
    h_user = user_headers()
    client.post("/api/categories/", json={"name": "Kitap"}, headers=h_admin)
    client.post("/api/products/", json={"name": "Roman", "price": 50, "stock": 1, "category_id": 1}, headers=h_admin)
    resp = client.post("/api/cart/", json={"product_id": 1, "quantity": 100}, headers=h_user)
    assert resp.status_code == 400
