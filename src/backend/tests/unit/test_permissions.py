import pytest

from app.models import Role
from app.permissions import Permission, is_allowed

# Role matrix of docs/planning/03-Roles-and-access-control.md: receptionist, doctor, administrator
MATRIX = [
    (Permission.MANAGE_PATIENTS, True, False, True),
    (Permission.MANAGE_DOCTORS, False, False, True),
    (Permission.SCHEDULE_APPOINTMENTS, True, False, True),
    (Permission.VIEW_ALL_APPOINTMENTS, True, False, True),
    (Permission.VIEW_OWN_APPOINTMENTS, False, True, False),
    (Permission.COMPLETE_OWN_APPOINTMENTS, False, True, False),
    (Permission.RECORD_VISITS, False, True, False),
    (Permission.READ_MEDICAL_HISTORY, False, True, False),
    (Permission.EXPORT_PATIENT_DATA, False, True, False),
    (Permission.MANAGE_STAFF_ACCOUNTS, False, False, True),
]


@pytest.mark.parametrize(("permission", "receptionist", "doctor", "administrator"), MATRIX)
def test_each_role_has_only_the_permissions_of_the_matrix(permission, receptionist, doctor, administrator):
    assert is_allowed(Role.RECEPTIONIST, permission) == receptionist
    assert is_allowed(Role.DOCTOR, permission) == doctor
    assert is_allowed(Role.ADMINISTRATOR, permission) == administrator


def test_the_matrix_covers_every_permission():
    assert {row[0] for row in MATRIX} == set(Permission)
