import { expect, test } from "@playwright/test";

import { demoPassword, RECEPTIONIST, signIn } from "./accounts";

test("a visitor without a session is sent to the sign-in page", async ({ page }) => {
  await page.goto("/");

  await expect(page).toHaveURL("/login");
  await expect(page.getByRole("heading", { name: "Sign in" })).toBeVisible();
});

test("a wrong password shows an error and keeps the username", async ({ page }) => {
  await signIn(page, RECEPTIONIST.username, "not-the-password");

  await expect(page.getByText("The username or the password is not correct.")).toBeVisible();
  await expect(page.getByLabel("Username")).toHaveValue(RECEPTIONIST.username);
  await expect(page.getByLabel("Password")).toBeFocused();
  await expect(page).toHaveURL("/login");
});

test("an unknown username shows the same error as a wrong password", async ({ page }) => {
  await signIn(page, "nobody", "not-the-password");

  await expect(page.getByText("The username or the password is not correct.")).toBeVisible();
});

test("an empty form says what is missing in each field", async ({ page }) => {
  await page.goto("/login");
  await page.getByRole("button", { name: "Sign in" }).click();

  await expect(page.getByLabel("Username")).toHaveAccessibleDescription("Enter your username.");
  await expect(page.getByLabel("Password")).toHaveAccessibleDescription("Enter your password.");
  await expect(page.getByLabel("Username")).toBeFocused();
});

test("the form works with only the keyboard", async ({ page }) => {
  await page.goto("/login");
  await page.keyboard.press("Tab");
  await page.keyboard.type(RECEPTIONIST.username);
  await page.keyboard.press("Tab");
  await page.keyboard.type(demoPassword());
  await page.keyboard.press("Enter");

  await expect(page.getByRole("heading", { name: `Welcome, ${RECEPTIONIST.name}` })).toBeVisible();
});

test("after signing out, the protected pages ask for a new sign-in", async ({ page }) => {
  await signIn(page, RECEPTIONIST.username);
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page).toHaveURL("/login");

  await page.goto("/");

  await expect(page).toHaveURL("/login");
});

test("the JavaScript of the page cannot read the session", async ({ page, context }) => {
  await signIn(page, RECEPTIONIST.username);
  await expect(page.getByRole("button", { name: "Sign out" })).toBeVisible();

  expect(await page.evaluate(() => document.cookie)).toBe("");
  expect(await context.cookies()).toEqual([expect.objectContaining({ httpOnly: true, sameSite: "Lax" })]);
});
