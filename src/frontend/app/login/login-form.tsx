"use client";

import { useActionState, useEffect, useRef } from "react";

import { signIn, type LoginState } from "../actions";

const EMPTY: LoginState = { username: "", errors: {} };

export function LoginForm() {
  const [state, action, isPending] = useActionState(signIn, EMPTY);
  const formRef = useRef<HTMLFormElement>(null);

  // After a rejected attempt, take keyboard and screen reader users to the field to correct
  useEffect(() => {
    const { username, password, form } = state.errors;
    if (username) formRef.current?.username.focus();
    else if (password || form) formRef.current?.password.focus();
  }, [state]);

  return (
    <form ref={formRef} action={action} noValidate className="flex flex-col gap-5">
      {state.errors.form && (
        <p role="alert" className="rounded-md border border-red-300 bg-red-50 px-4 py-3 text-red-900">
          {state.errors.form}
        </p>
      )}
      <Field
        label="Username"
        name="username"
        autoComplete="username"
        defaultValue={state.username}
        error={state.errors.username}
      />
      <Field
        label="Password"
        name="password"
        type="password"
        autoComplete="current-password"
        error={state.errors.password}
      />
      <button
        type="submit"
        disabled={isPending}
        className="rounded-md bg-blue-800 px-4 py-2.5 font-semibold text-white hover:bg-blue-900 disabled:bg-slate-600"
      >
        {isPending ? "Signing in…" : "Sign in"}
      </button>
    </form>
  );
}

type FieldProps = React.ComponentProps<"input"> & { label: string; name: string; error?: string };

function Field({ label, name, error, ...input }: FieldProps) {
  const errorId = `${name}-error`;
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={name} className="font-medium">
        {label}
      </label>
      <input
        id={name}
        name={name}
        required
        autoCapitalize="none"
        spellCheck={false}
        aria-invalid={error ? true : undefined}
        aria-describedby={error ? errorId : undefined}
        className="rounded-md border border-slate-500 bg-white px-3 py-2.5 aria-invalid:border-red-700"
        {...input}
      />
      {error && (
        <p id={errorId} className="text-sm text-red-800">
          {error}
        </p>
      )}
    </div>
  );
}
