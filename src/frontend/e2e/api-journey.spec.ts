import { expect, test } from "@playwright/test";

import { ADMINISTRATOR, demoPassword } from "./accounts";

const API = process.env.API_URL ?? "http://localhost:8000";

test("API journey: sign in, use a protected route, sign out and lose the access", async ({ request }) => {
  const login = await request.post(`${API}/auth/login`, {
    data: { username: ADMINISTRATOR.username, password: demoPassword() },
  });
  expect(login.status()).toBe(200);
  const headers = { Authorization: `Bearer ${(await login.json()).token}` };

  const me = await request.get(`${API}/auth/me`, { headers });
  expect(await me.json()).toMatchObject({ username: ADMINISTRATOR.username, role: "administrator" });
  expect((await request.get(`${API}/staff-accounts`, { headers })).status()).toBe(200);

  expect((await request.post(`${API}/auth/logout`, { headers })).status()).toBe(204);
  expect((await request.get(`${API}/staff-accounts`, { headers })).status()).toBe(401);
});
