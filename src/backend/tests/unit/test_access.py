"""No route is reachable without a session, except the ones that are public on purpose."""

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.access import PUBLIC_ROUTES, deny_by_default
from app.dependencies import get_authenticator
from app.main import app


class NobodyIsSignedIn:
    def account_for(self, token):
        return None


@pytest.fixture
def client():
    app.dependency_overrides[get_authenticator] = NobodyIsSignedIn
    yield TestClient(app)
    app.dependency_overrides.clear()


def protected_routes():
    for path, operations in app.openapi()["paths"].items():
        for method in operations:
            if (method.upper(), path) not in PUBLIC_ROUTES:
                yield method, path


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer made-up"}], ids=["no token", "unknown token"])
@pytest.mark.parametrize(("method", "path"), list(protected_routes()))
def test_a_protected_route_rejects_a_request_without_a_valid_session(client, method, path, headers):
    response = client.request(method, path, headers=headers)

    assert response.status_code == 401


def test_the_health_check_is_public(client):
    assert client.get("/health").status_code == 200


def test_a_route_without_any_declaration_is_protected():
    forgotten = FastAPI(dependencies=[Depends(deny_by_default)])
    forgotten.dependency_overrides[get_authenticator] = NobodyIsSignedIn

    @forgotten.get("/forgotten")
    def forgotten_route():
        return "secret"

    assert TestClient(forgotten).get("/forgotten").status_code == 401
