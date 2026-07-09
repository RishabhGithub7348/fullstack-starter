"use client";

import { useAuth } from "@/features/auth";
import { Logo } from "@/components/ds/logo";
import { Button } from "@/components/ui/button";
import { LogOut } from "lucide-react";

export default function WorkspacePage() {
  const { user, logout, isLoggingOut } = useAuth();

  return (
    <div className="min-h-svh bg-background">
      <header className="flex items-center justify-between border-b border-border px-6 py-4">
        <Logo />
        <Button variant="outline" size="sm" onClick={() => logout()} disabled={isLoggingOut}>
          <LogOut className="h-4 w-4" /> {isLoggingOut ? "Signing out…" : "Sign out"}
        </Button>
      </header>

      <main className="mx-auto max-w-2xl px-6 py-16">
        <h1 className="text-2xl font-semibold tracking-tight">
          Welcome{user?.full_name ? `, ${user.full_name}` : ""} 👋
        </h1>
        <p className="mt-2 text-sm text-muted-foreground">
          You&apos;re signed in. This is a protected route — the <code>(app)</code> layout gates it
          server-side before any HTML is sent.
        </p>

        <div className="mt-8 rounded-xl border border-border bg-card p-5">
          <h2 className="text-sm font-medium text-muted-foreground">Your account</h2>
          <dl className="mt-3 grid grid-cols-[auto_1fr] gap-x-6 gap-y-2 text-sm">
            <dt className="text-muted-foreground">Email</dt>
            <dd>{user?.email}</dd>
            <dt className="text-muted-foreground">Role</dt>
            <dd>{user?.role}</dd>
            <dt className="text-muted-foreground">Verified</dt>
            <dd>{user?.email_verified ? "Yes" : "No"}</dd>
            <dt className="text-muted-foreground">User ID</dt>
            <dd className="font-mono text-xs">{user?.user_pid}</dd>
          </dl>
        </div>
      </main>
    </div>
  );
}
