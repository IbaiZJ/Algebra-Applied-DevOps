import type { Metadata } from "next";
import Link from "next/link";
import { Suspense } from "react";

import { getCurrentAccount, getStaffAccounts } from "@/lib/api";

import { Header } from "../header";
import { ROLE_NAMES } from "../labels";
import { Loading } from "../loading-message";

export const metadata: Metadata = { title: "Staff accounts" };

export default function StaffAccountsPage() {
  return (
    <Suspense fallback={<Loading />}>
      <StaffAccounts />
    </Suspense>
  );
}

async function StaffAccounts() {
  const [account, staff] = await Promise.all([getCurrentAccount(), getStaffAccounts()]);
  return (
    <>
      <Header account={account} />
      <main className="mx-auto w-full max-w-4xl px-4 py-10">
        {staff === null ? (
          <>
            <h1 className="mb-3 text-2xl font-semibold">You do not have access to this page</h1>
            <p>
              Only administrators can see the staff accounts.{" "}
              <Link href="/" className="text-blue-800 underline underline-offset-4">
                Go to the home page
              </Link>
            </p>
          </>
        ) : (
          <>
            <h1 className="mb-6 text-2xl font-semibold">Staff accounts</h1>
            <table className="w-full text-left">
              <thead className="border-b border-slate-400">
                <tr>
                  <th scope="col" className="py-2 pr-4">Name</th>
                  <th scope="col" className="py-2 pr-4">Role</th>
                  <th scope="col" className="py-2">Status</th>
                </tr>
              </thead>
              <tbody>
                {staff.map((person) => (
                  <tr key={person.username} className="border-b border-slate-200">
                    <td className="py-2 pr-4">{person.full_name}</td>
                    <td className="py-2 pr-4">{ROLE_NAMES[person.role]}</td>
                    <td className="py-2">{person.active ? "Active" : "Inactive"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}
      </main>
    </>
  );
}
