"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { toast } from "sonner";
import { ArrowLeft, AlertCircle, MailCheck } from "lucide-react";
import { useCheckEmail, useLogin } from "@/features/auth";
import type { NextStep } from "@/features/auth/types";
import { isApiError } from "@/lib/types/api";
import { Logo } from "@/components/ds/logo";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { PasswordInput } from "@/components/ui/password-input";

type Step = "email" | NextStep;

export default function LoginPage() {
  const router = useRouter();
  const checkEmail = useCheckEmail();
  const login = useLogin();

  const [step, setStep] = useState<Step>("email");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const busy = checkEmail.isPending || login.isPending;

  function backToEmail() {
    setStep("email");
    setPassword("");
  }

  async function onEmail(e: React.FormEvent) {
    e.preventDefault();
    try {
      const res = await checkEmail.mutateAsync({ email: email.trim() });
      setStep(res.next_step);
    } catch (err) {
      toast.error(isApiError(err) ? err.message : "Something went wrong");
    }
  }

  async function onPassword(e: React.FormEvent) {
    e.preventDefault();
    try {
      await login.mutateAsync({ email: email.trim(), password });
      router.replace("/workspace");
    } catch (err) {
      toast.error(isApiError(err) ? err.message : "Login failed");
    }
  }

  const heading =
    step === "email" ? "Sign in" :
    step === "verify" ? "Verify your email" :
    step === "password" ? "Welcome back" : "Account not found";
  const subtitle =
    step === "email" ? "Enter your email to continue" :
    step === "verify" ? "Your email hasn't been verified yet" :
    step === "password" ? "Enter your password to sign in" :
    "That email isn't registered";

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col items-center gap-3 text-center">
        <Logo className="text-lg" />
        <div className="space-y-1">
          <h1 className="text-xl font-semibold tracking-tight">{heading}</h1>
          <p className="text-sm text-muted-foreground">{subtitle}</p>
        </div>
      </div>

      <div className="rounded-2xl border border-border bg-card/80 p-6 shadow-2xl shadow-black/20 backdrop-blur-sm">
        {step === "email" && (
          <form onSubmit={onEmail} className="flex flex-col gap-4">
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="email">Email</Label>
              <Input id="email" type="email" placeholder="you@company.com" value={email} onChange={(e) => setEmail(e.target.value)} required autoFocus />
            </div>
            <Button type="submit" className="mt-1 h-10" disabled={busy || !email.trim()}>
              {checkEmail.isPending ? "Checking…" : "Continue"}
            </Button>
            <p className="text-center text-xs text-muted-foreground">
              New here?{" "}
              <Link href="/signup" className="font-medium text-primary hover:underline">Create an account</Link>
            </p>
          </form>
        )}

        {step === "password" && (
          <form onSubmit={onPassword} className="flex flex-col gap-4">
            <button type="button" onClick={backToEmail} className="flex items-center gap-1.5 self-start text-xs text-muted-foreground transition hover:text-foreground">
              <ArrowLeft className="h-3.5 w-3.5" /> {email}
            </button>
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="password">Password</Label>
              <PasswordInput id="password" placeholder="••••••••" value={password} onChange={(e) => setPassword(e.target.value)} required autoFocus />
            </div>
            <Button type="submit" className="mt-1 h-10" disabled={busy || !password}>
              {login.isPending ? "Signing in…" : "Sign in"}
            </Button>
          </form>
        )}

        {step === "verify" && (
          <div className="flex flex-col gap-4">
            <div className="flex items-start gap-2.5 rounded-lg border border-primary/30 bg-primary/10 p-3 text-sm">
              <MailCheck className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
              <span><span className="font-medium">{email}</span> needs to be verified. Continue to enter the code we emailed you.</span>
            </div>
            <Button type="button" className="h-10" onClick={() => router.push(`/verify-email?email=${encodeURIComponent(email)}`)}>
              Enter verification code
            </Button>
            <Button type="button" variant="ghost" className="h-10" onClick={backToEmail}>
              <ArrowLeft className="mr-1.5 h-4 w-4" /> Back
            </Button>
          </div>
        )}

        {step === "not_found" && (
          <div className="flex flex-col gap-4">
            <div className="flex items-start gap-2.5 rounded-lg border border-amber-500/30 bg-amber-500/10 p-3 text-sm text-amber-500">
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              <span><span className="font-medium">{email}</span> isn&apos;t registered.</span>
            </div>
            <Button type="button" className="h-10" onClick={() => router.push(`/signup?email=${encodeURIComponent(email)}`)}>Create an account</Button>
            <Button type="button" variant="ghost" className="h-10" onClick={backToEmail}>
              <ArrowLeft className="mr-1.5 h-4 w-4" /> Try another email
            </Button>
          </div>
        )}
      </div>
    </div>
  );
}
