"""Role matrix of docs/planning/03-Roles-and-access-control.md. Whatever is not listed here is denied."""

from enum import StrEnum

from app.models import Role


class Permission(StrEnum):
    MANAGE_PATIENTS = "patients:manage"
    MANAGE_DOCTORS = "doctors:manage"
    SCHEDULE_APPOINTMENTS = "appointments:schedule"
    VIEW_ALL_APPOINTMENTS = "appointments:view-all"
    VIEW_OWN_APPOINTMENTS = "appointments:view-own"
    COMPLETE_OWN_APPOINTMENTS = "appointments:complete-own"
    RECORD_VISITS = "medical-records:write"
    READ_MEDICAL_HISTORY = "medical-records:read-own-patients"
    EXPORT_PATIENT_DATA = "patients:export-own"
    MANAGE_STAFF_ACCOUNTS = "staff-accounts:manage"


ROLE_PERMISSIONS: dict[Role, frozenset[Permission]] = {
    Role.RECEPTIONIST: frozenset(
        {Permission.MANAGE_PATIENTS, Permission.SCHEDULE_APPOINTMENTS, Permission.VIEW_ALL_APPOINTMENTS}
    ),
    Role.DOCTOR: frozenset(
        {
            Permission.VIEW_OWN_APPOINTMENTS,
            Permission.COMPLETE_OWN_APPOINTMENTS,
            Permission.RECORD_VISITS,
            Permission.READ_MEDICAL_HISTORY,
            Permission.EXPORT_PATIENT_DATA,
        }
    ),
    Role.ADMINISTRATOR: frozenset(
        {
            Permission.MANAGE_PATIENTS,
            Permission.MANAGE_DOCTORS,
            Permission.SCHEDULE_APPOINTMENTS,
            Permission.VIEW_ALL_APPOINTMENTS,
            Permission.MANAGE_STAFF_ACCOUNTS,
        }
    ),
}


def is_allowed(role: str, permission: Permission) -> bool:
    return permission in ROLE_PERMISSIONS.get(Role(role), frozenset())
