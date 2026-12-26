import Link from "next/link";

import type { CurrentAccount } from "@/lib/api";

import { signOut } from "./actions";
import { ROLE_NAMES } from "./labels";

export function Header({ account }: { account: CurrentAccount }) {
  return (
    <header className="border-b border-slate-300 bg-white">
      <div className="mx-auto flex max-w-4xl flex-wrap items-center justify-between gap-x-6 gap-y-2 px-4 py-3">
        <nav aria-label="Main" className="flex flex-wrap gap-x-5 gap-y-1">
          <Link href="/" className="font-semibold">
            Hospital
          </Link>
          {account.permissions.includes("staff-accounts:manage") && (
            <Link href="/staff-accounts" className="text-blue-800 underline-offset-4 hover:underline">
              Staff accounts
            </Link>
          )}
        </nav>
        <div className="flex flex-wrap items-center gap-x-4 gap-y-1">
          <span>
            {account.full_name} ({ROLE_NAMES[account.role]})
          </span>
          <form action={signOut}>
            <button type="submit" className="rounded-md border border-slate-500 px-3 py-1.5 hover:bg-slate-100">
              Sign out
            </button>
          </form>
        </div>
      </div>
    </header>
  );
}
