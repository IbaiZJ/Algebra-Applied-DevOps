import pytest
from sqlalchemy import select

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
