"use client";

import { Suspense, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { toast } from "sonner";
import { useResendVerification, useVerifyEmail } from "@/features/auth";
import { isApiError } from "@/lib/types/api";
import { Logo } from "@/components/ds/logo";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

function VerifyInner() {
  const router = useRouter();
  const email = useSearchParams().get("email") ?? "";
  const verify = useVerifyEmail();
  const resend = useResendVerification();
  const [code, setCode] = useState("");

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    try {
      await verify.mutateAsync({ email, code: code.trim() });
      toast.success("Email verified");
      router.replace("/workspace");
    } catch (err) {
      toast.error(isApiError(err) ? err.message : "Verification failed");
    }
  }

  async function onResend() {
    try {
      await resend.mutateAsync({ email });
      toast.success("A new code is on its way");
    } catch {
      toast.error("Could not resend the code");
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col items-center gap-3 text-center">
        <Logo className="text-lg" />
        <div className="space-y-1">
          <h1 className="text-xl font-semibold tracking-tight">Verify your email</h1>
          <p className="text-sm text-muted-foreground">
            Enter the code sent to <span className="font-medium text-foreground">{email || "your email"}</span>.
          </p>
        </div>
      </div>

      <div className="rounded-2xl border border-border bg-card/80 p-6 shadow-2xl shadow-black/20 backdrop-blur-sm">
        <form onSubmit={onSubmit} className="flex flex-col gap-4">
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="code">Verification code</Label>
            <Input id="code" inputMode="numeric" placeholder="123456" value={code} onChange={(e) => setCode(e.target.value)} required autoFocus className="text-center tracking-[0.4em]" />
          </div>
          <Button type="submit" className="mt-1 h-10" disabled={verify.isPending || code.trim().length < 4}>
            {verify.isPending ? "Verifying…" : "Verify & continue"}
          </Button>
          <button type="button" onClick={onResend} disabled={resend.isPending} className="text-center text-xs text-muted-foreground transition hover:text-foreground">
            {resend.isPending ? "Sending…" : "Didn't get it? Resend code"}
          </button>
        </form>
      </div>
    </div>
  );
}

export default function VerifyEmailPage() {
  return (
    <Suspense fallback={null}>
      <VerifyInner />
    </Suspense>
  );
}
