"use client";

export default function ErrorPage() {
  return (
    <main className="mx-auto w-full max-w-sm px-4 py-16">
      <h1 className="mb-3 text-2xl font-semibold">The service is not available</h1>
      <p className="mb-6">Your data has not changed. Try again in a few minutes.</p>
      {/* A full reload, because the error can come from the server */}
      <button
        type="button"
        onClick={() => window.location.reload()}
        className="rounded-md bg-blue-800 px-4 py-2.5 font-semibold text-white hover:bg-blue-900"
      >
        Try again
      </button>
    </main>
  );
}
