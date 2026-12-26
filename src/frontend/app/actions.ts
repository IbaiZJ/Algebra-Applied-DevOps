"use server";

import { redirect } from "next/navigation";

import { logIn, logOut } from "@/lib/api";
import { deleteToken, readToken, saveToken } from "@/lib/session";

export type LoginState = {
  username: string;
  errors: { username?: string; password?: string; form?: string };
};

export async function signIn(_: LoginState, form: FormData): Promise<LoginState> {
  const username = String(form.get("username") ?? "").trim();
  const password = String(form.get("password") ?? "");

  const errors: LoginState["errors"] = {};
  if (!username) errors.username = "Enter your username.";
  if (!password) errors.password = "Enter your password.";
  if (errors.username || errors.password) return { username, errors };

  let login;
  try {
    login = await logIn(username, password);
  } catch (error) {
    console.error("Sign-in failed:", error);
    return { username, errors: { form: "The service is not available. Try again in a few minutes." } };
  }
  if (!login) return { username, errors: { form: "The username or the password is not correct." } };

  await saveToken(login.token, login.expires_at);
  redirect("/");
}

export async function signOut(): Promise<void> {
  const token = await readToken();
  if (token) {
    try {
      await logOut(token);
    } catch (error) {
      // The cookie is deleted anyway, and the session expires on its own in the API
      console.error("The API did not close the session:", error);
    }
  }
  await deleteToken();
  redirect("/login");
}
