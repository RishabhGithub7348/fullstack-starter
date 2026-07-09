export type { AuthUser, LoginInput, SignupEmailInput, VerifyEmailInput, CheckEmailInput } from "./schemas/auth.schema";

// Multi-step email login: unknown email / exists-but-unverified / active.
export type NextStep = "not_found" | "verify" | "password";

export interface CheckEmailResult {
  email: string;
  next_step: NextStep;
}
