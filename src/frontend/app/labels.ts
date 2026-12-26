import type { Role } from "@/lib/api";

export const ROLE_NAMES: Record<Role, string> = {
  receptionist: "Receptionist",
  doctor: "Doctor",
  administrator: "Administrator",
};

/** Texts for the permissions that the API sends. A permission without a text is not shown. */
export const PERMISSION_NAMES: Record<string, string> = {
  "patients:manage": "Register, search and edit patients",
  "doctors:manage": "Register and update doctors",
  "appointments:schedule": "Schedule, change and cancel appointments",
  "appointments:view-all": "See all appointments",
  "appointments:view-own": "See your own appointments",
  "appointments:complete-own": "Mark your appointments as completed",
  "medical-records:write": "Record diagnoses and visit notes",
  "medical-records:read-own-patients": "Read the medical history of your patients",
  "patients:export-own": "Export the data of your patients",
  "staff-accounts:manage": "Manage staff accounts",
};
