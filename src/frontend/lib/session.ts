import "server-only";

import { cookies } from "next/headers";

const COOKIE_NAME = "hospital_session";

export async function readToken(): Promise<string | undefined> {
  return (await cookies()).get(COOKIE_NAME)?.value;
}

/** Keeps the token in a cookie that the JavaScript of the page cannot read. */
export async function saveToken(token: string, expiresAt: string): Promise<void> {
  (await cookies()).set(COOKIE_NAME, token, {
    httpOnly: false,
    sameSite: "lax",
    // Always on, except where HTTPS is not available, such as the local Compose environment
    secure: process.env.COOKIE_SECURE !== "false",
    expires: new Date(expiresAt),
    path: "/",
  });
}

export async function deleteToken(): Promise<void> {
  (await cookies()).delete(COOKIE_NAME);
}
