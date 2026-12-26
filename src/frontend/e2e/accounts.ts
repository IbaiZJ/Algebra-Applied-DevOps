import type { Page } from "@playwright/test";

/** One demo account per role, created by `python -m app.seed` in the backend. */
export const RECEPTIONIST = { username: "reception", name: "Rita Reception" };
export const DOCTOR = { username: "doctor", name: "Diego Doctor" };
export const ADMINISTRATOR = { username: "admin", name: "Ada Administrator" };

export function demoPassword(): string {
  const password = process.env.DEMO_PASSWORD;
  if (!password) throw new Error("Set DEMO_PASSWORD to the password of the demo accounts");
  return password;
}

export async function signIn(page: Page, username: string, password = demoPassword()): Promise<void> {
  await page.goto("/login");
  await page.getByLabel("Username").fill(username);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
}
