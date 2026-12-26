import { Suspense } from "react";

import { getCurrentAccount } from "@/lib/api";

import { Header } from "./header";
import { PERMISSION_NAMES } from "./labels";
import { Loading } from "./loading-message";

export default function HomePage() {
  return (
    <Suspense fallback={<Loading />}>
      <Home />
    </Suspense>
  );
}

async function Home() {
  const account = await getCurrentAccount();
  const tasks = account.permissions.map((permission) => PERMISSION_NAMES[permission]).filter(Boolean);
  return (
    <>
      <Header account={account} />
      <main className="mx-auto w-full max-w-4xl px-4 py-10">
        <h1 className="mb-6 text-2xl font-semibold">Welcome, {account.full_name}</h1>
        <h2 className="mb-2 text-lg font-medium">Your role allows you to:</h2>
        <ul className="list-disc space-y-1 pl-6">
          {tasks.map((task) => (
            <li key={task}>{task}</li>
          ))}
        </ul>
        <p className="mt-6 text-slate-700">The pages for these tasks are added in the next sprints.</p>
      </main>
    </>
  );
}
