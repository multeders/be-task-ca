import pytest
from fastapi.testclient import TestClient

from be_task_ca.app import app, container


@pytest.fixture
def client():
    container.storage().clear()
    return TestClient(app)


def test_only_postman_collection_routes_are_exposed():
    exposed_routes = {
        (next(iter(route.methods - {"HEAD", "OPTIONS"})), route.path)
        for route in app.routes
        if getattr(route, "methods", None)
    }

    assert exposed_routes == {
        ("GET", "/"),
        ("POST", "/users/"),
        ("POST", "/users/{user_id}/cart"),
        ("GET", "/users/{user_id}/cart"),
        ("POST", "/items/"),
        ("GET", "/items/"),
    }


def test_root(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Thanks for shopping at Nile!"}


class TestUserAPI:
    def test_create_user_success(self, client):
        response = client.post(
            "/users/",
            json={
                "first_name": "John",
                "last_name": "Doe",
                "email": "test@example.com",
                "password": "password123",
                "shipping_address": "123 Main St",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["first_name"] == "John"
        assert data["last_name"] == "Doe"
        assert data["shipping_address"] == "123 Main St"

    def test_create_user_duplicate_email(self, client):
        payload = {
            "first_name": "John",
            "last_name": "Doe",
            "email": "existing@example.com",
            "password": "password123",
            "shipping_address": None,
        }
        assert client.post("/users/", json=payload).status_code == 200

        response = client.post("/users/", json=payload)

        assert response.status_code == 409
        assert "already exists" in response.json()["detail"]

    def test_create_user_without_shipping_address(self, client):
        response = client.post(
            "/users/",
            json={
                "first_name": "Robert",
                "last_name": "Martin",
                "email": "robert.martin@proton.me",
                "password": "password123",
            },
        )

        assert response.status_code == 200
        assert response.json()["shipping_address"] == ""


class TestItemAPI:
    def test_create_item_success(self, client):
        create_response = client.post(
            "/items/",
            json={
                "name": "Test Item",
                "description": "A test item",
                "price": 29.99,
                "quantity": 100,
            },
        )

        assert create_response.status_code == 200
        data = create_response.json()
        assert data["name"] == "Test Item"
        assert data["price"] == 29.99

    def test_get_all_items_success(self, client):
        client.post(
            "/items/",
            json={
                "name": "Item 1",
                "description": "Desc 1",
                "price": 10.0,
                "quantity": 50,
            },
        )
        client.post(
            "/items/",
            json={
                "name": "Item 2",
                "description": "Desc 2",
                "price": 20.0,
                "quantity": 30,
            },
        )

        response = client.get("/items/")

        assert response.status_code == 200
        data = response.json()
        assert [item["name"] for item in data["items"]] == ["Item 1", "Item 2"]


class TestCartAPI:
    def test_add_and_list_cart(self, client):
        user_id = client.post(
            "/users/",
            json={
                "first_name": "John",
                "last_name": "Doe",
                "email": "cart@example.com",
                "password": "password123",
                "shipping_address": "123 Main St",
            },
        ).json()["id"]
        item_id = client.post(
            "/items/",
            json={
                "name": "Cart Item",
                "description": "A cart item",
                "price": 9.99,
                "quantity": 5,
            },
        ).json()["id"]

        add_response = client.post(
            f"/users/{user_id}/cart",
            json={"item_id": item_id, "quantity": 3},
        )

        assert add_response.status_code == 200
        data = add_response.json()
        assert data["user_id"] == user_id
        assert data["items"] == [{"item_id": item_id, "quantity": 3}]

        get_response = client.get(f"/users/{user_id}/cart")
        assert get_response.status_code == 200
        assert get_response.json()["items"] == [{"item_id": item_id, "quantity": 3}]
