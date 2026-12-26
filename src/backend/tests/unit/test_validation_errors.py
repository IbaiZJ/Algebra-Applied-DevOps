from fastapi.testclient import TestClient

from app.dependencies import get_authenticator
from app.main import app


def test_a_validation_error_does_not_repeat_the_password():
    app.dependency_overrides[get_authenticator] = lambda: None  # not reached: the request is not valid

    response = TestClient(app).post("/auth/login", json={"password": "my-secret"})
    app.dependency_overrides.clear()

    assert response.status_code == 422
    assert "username" in response.text
    assert "my-secret" not in response.text
