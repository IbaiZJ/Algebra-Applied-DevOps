import { expect, test } from "@playwright/test";

import { ADMINISTRATOR, DOCTOR, RECEPTIONIST, signIn } from "./accounts";

test("an administrator opens the staff accounts from the menu", async ({ page }) => {
  await signIn(page, ADMINISTRATOR.username);
  await page.getByRole("link", { name: "Staff accounts" }).click();

  await expect(page.getByRole("heading", { name: "Staff accounts" })).toBeVisible();
  await expect(page.getByRole("row").filter({ hasText: DOCTOR.name })).toContainText("Doctor");
});

for (const account of [RECEPTIONIST, DOCTOR]) {
  test(`${account.username} cannot see the staff accounts, even with the address`, async ({ page }) => {
    await signIn(page, account.username);
    await expect(page.getByRole("heading", { name: `Welcome, ${account.name}` })).toBeVisible();
    await expect(page.getByRole("link", { name: "Staff accounts" })).toHaveCount(0);

    await page.goto("/staff-accounts");

    await expect(page.getByRole("heading", { name: "You do not have access to this page" })).toBeVisible();
    await expect(page.getByRole("table")).toHaveCount(0);
  });
}

test("each role sees its own tasks", async ({ page }) => {
  await signIn(page, DOCTOR.username);

  const tasks = page.getByRole("listitem");
  await expect(tasks.filter({ hasText: "Record diagnoses and visit notes" })).toBeVisible();
  await expect(tasks.filter({ hasText: "Schedule, change and cancel appointments" })).toHaveCount(0);
});
