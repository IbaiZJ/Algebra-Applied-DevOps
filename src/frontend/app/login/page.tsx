import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { Suspense } from "react";

import { findCurrentAccount } from "@/lib/api";

import { LoginForm } from "./login-form";

export const metadata: Metadata = { title: "Sign in" };

export default function LoginPage() {
  return (
    <main className="mx-auto w-full max-w-sm px-4 py-16">
      <h1 className="mb-6 text-2xl font-semibold">Sign in</h1>
      <LoginForm />
      <Suspense>
        <SkipIfSignedIn />
      </Suspense>
    </main>
  );
}

async function SkipIfSignedIn() {
  // If the API is down, the form is still useful: it explains the problem when it is sent
  const account = await findCurrentAccount().catch(() => null);
  if (account) redirect("/");
  return null;
}
