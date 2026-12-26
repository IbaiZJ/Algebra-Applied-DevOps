import pytest

from app.models import Role


def test_an_administrator_can_list_the_staff_accounts(client, sign_in):
    response = client.get("/staff-accounts", headers=sign_in(Role.ADMINISTRATOR))

    assert response.status_code == 200
    assert [account["username"] for account in response.json()] == ["administrator", "doctor", "receptionist"]


def test_the_list_does_not_contain_password_hashes(client, sign_in):
    response = client.get("/staff-accounts", headers=sign_in(Role.ADMINISTRATOR))

    assert "argon2" not in response.text


@pytest.mark.parametrize("role", [Role.RECEPTIONIST, Role.DOCTOR])
def test_the_other_roles_cannot_list_the_staff_accounts(client, sign_in, role):
    response = client.get("/staff-accounts", headers=sign_in(role))

    assert response.status_code == 403
