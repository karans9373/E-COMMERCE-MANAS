from fastapi.testclient import TestClient

from app.main import app


def get_token(client: TestClient, email: str = "admin@aetherlibrary.com", password: str = "Admin@123") -> str:
    response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]


def test_healthcheck():
    with TestClient(app) as client:
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


def test_admin_dashboard_and_search_flow():
    with TestClient(app) as client:
        token = get_token(client)
        headers = {"Authorization": f"Bearer {token}"}

        dashboard_response = client.get("/api/v1/dashboard/overview", headers=headers)
        assert dashboard_response.status_code == 200
        assert dashboard_response.json()["stats"]["total_books"] >= 1

        books_response = client.get("/api/v1/books", headers=headers, params={"query": "python"})
        assert books_response.status_code == 200
        assert books_response.json()["results"]

        assistant_response = client.post("/api/v1/assistant/chat", headers=headers, json={"message": "check availability for python"})
        assert assistant_response.status_code == 200
        assert "reply" in assistant_response.json()


def test_admin_issue_and_student_management_flow():
    with TestClient(app) as client:
        token = get_token(client)
        headers = {"Authorization": f"Bearer {token}"}

        users_response = client.get("/api/v1/auth/users", headers=headers, params={"role": "student"})
        assert users_response.status_code == 200
        student = users_response.json()["items"][0]

        books_response = client.get("/api/v1/books", headers=headers, params={"query": "science"})
        assert books_response.status_code == 200
        book = next(item for item in books_response.json()["results"] if item["available_quantity"] > 0)

        issue_response = client.post(
            "/api/v1/library/issue-direct",
            headers=headers,
            json={"student_id": student["id"], "book_id": book["id"], "note": "Issued from admin panel"},
        )
        assert issue_response.status_code == 200

        dues_response = client.get("/api/v1/library/dues", headers=headers)
        assert dues_response.status_code == 200

        toggle_response = client.post(
            f"/api/v1/books/{book['id']}/stock-availability",
            headers=headers,
            json={"available": False},
        )
        assert toggle_response.status_code == 200
