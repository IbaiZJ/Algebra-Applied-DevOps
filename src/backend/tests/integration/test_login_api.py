import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, select
from sqlalchemy.orm import Session

from app.main import app
from app.models import LoginSession, Role


@pytest.mark.parametrize("role", list(Role))
def test_each_role_can_sign_in_and_see_its_own_account(client, sign_in, role):
    response = client.get("/auth/me", headers=sign_in(role))

    assert response.status_code == 200
    assert response.json()["role"] == role


@pytest.mark.parametrize(
    ("username", "password"),
    [("doctor", "wrong horse"), ("nobody", "correct horse")],
    ids=["wrong password", "unknown account"],
)
def test_wrong_credentials_give_the_same_error(client, username, password):
    response = client.post("/auth/login", json={"username": username, "password": password})

    assert response.status_code == 401
    assert response.json() == {"detail": "The username or the password is not correct."}


def test_a_request_without_a_session_is_rejected(client):
    assert client.get("/auth/me").status_code == 401


def test_after_signing_out_the_session_does_not_work(client, sign_in):
    headers = sign_in(Role.DOCTOR)

    assert client.post("/auth/logout", headers=headers).status_code == 204
    assert client.get("/auth/me", headers=headers).status_code == 401


def test_an_account_that_is_deactivated_loses_its_open_session(client, sign_in, staff, db):
    headers = sign_in(Role.RECEPTIONIST)

    staff[Role.RECEPTIONIST].active = False
    db.commit()

    assert client.get("/auth/me", headers=headers).status_code == 401


def test_the_database_does_not_contain_the_token(sign_in, db):
    token = sign_in(Role.DOCTOR)["Authorization"].removeprefix("Bearer ")

    assert token not in db.scalars(select(LoginSession.token_hash)).all()


def test_the_session_is_saved_before_the_answer_is_sent(staff):
    """If not, the next request of the browser can arrive before its session exists."""
    steps = []

    async def recorded_app(scope, receive, send):
        async def recorded_send(message):
            steps.append(message["type"])
            await send(message)

        await app(scope, receive, recorded_send)

    def record_commit(_session):
        steps.append("commit")

    event.listen(Session, "after_commit", record_commit)
    try:
        response = TestClient(recorded_app).post(
            "/auth/login", json={"username": Role.DOCTOR, "password": "correct horse"}
        )
    finally:
        event.remove(Session, "after_commit", record_commit)

    assert response.status_code == 200
    assert steps.index("commit") < steps.index("http.response.start")
