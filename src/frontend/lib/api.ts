import "server-only";

import { redirect } from "next/navigation";

import { readToken } from "./session";

export type Role = "receptionist" | "doctor" | "administrator";

export type Account = { username: string; full_name: string; role: Role };
export type CurrentAccount = Account & { permissions: string[] };
export type StaffAccount = Account & { active: boolean };

type Login = { token: string; expires_at: string };

const TIMEOUT_MS = 10_000;

/** The browser never calls the API: only this server does, so the token is never exposed to the page. */
async function callApi(path: string, init: RequestInit = {}): Promise<Response> {
  const baseUrl = process.env.API_URL ?? "http://localhost:8000";
  return fetch(baseUrl + path, { ...init, cache: "no-store", signal: AbortSignal.timeout(TIMEOUT_MS) });
}

/** Returns the new session, or null if the API rejects the credentials. */
export async function logIn(username: string, password: string): Promise<Login | null> {
  const response = await callApi("/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  if (response.status === 401 || response.status === 422) return null;
  if (!response.ok) throw new Error(`The API answered ${response.status} to the login`);
  return response.json();
}

export async function logOut(token: string): Promise<void> {
  await callApi("/auth/logout", { method: "POST", headers: { Authorization: `Bearer ${token}` } });
}

/** Returns the signed-in account, or null if there is no valid session. */
export async function findCurrentAccount(): Promise<CurrentAccount | null> {
  const token = await readToken();
  if (!token) return null;
  const response = await callApi("/auth/me", { headers: { Authorization: `Bearer ${token}` } });
  if (response.status === 401) return null;
  if (!response.ok) throw new Error(`The API answered ${response.status} to the current account`);
  return response.json();
}

export async function getCurrentAccount(): Promise<CurrentAccount> {
  return (await findCurrentAccount()) ?? redirect("/login");
}

/** Returns the staff accounts, or null if the role of the user does not allow it. The API decides. */
export async function getStaffAccounts(): Promise<StaffAccount[] | null> {
  const token = await readToken();
  if (!token) redirect("/login");
  const response = await callApi("/staff-accounts", { headers: { Authorization: `Bearer ${token}` } });
  if (response.status === 401) redirect("/login");
  if (response.status === 403) return null;
  if (!response.ok) throw new Error(`The API answered ${response.status} to the staff accounts`);
  return response.json();
}
