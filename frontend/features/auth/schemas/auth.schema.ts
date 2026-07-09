import { z } from "zod";

// Shape of GET /users/me. Keep in sync with the backend controller.
export const authUserSchema = z.object({
  user_pid: z.string(),
  email: z.string(),
  email_verified: z.boolean().optional().default(false),
  full_name: z.string().nullable().optional(),
  avatar_url: z.string().nullable().optional(),
  auth_provider: z.string().optional(),
  status: z.string().optional(),
  role: z.string().optional(),
  has_password: z.boolean().optional(),
});

export const loginSchema = z.object({
  email: z.string().email(),
  password: z.string().min(1, "Password is required"),
});

export const signupEmailSchema = z.object({
  email: z.string().email(),
  password: z.string().min(8, "Use at least 8 characters"),
  first_name: z.string().min(1, "First name is required"),
  last_name: z.string().default(""),
});

export const verifyEmailSchema = z.object({
  email: z.string().email(),
  code: z.string().min(4, "Enter the verification code"),
});

export const checkEmailSchema = z.object({ email: z.string().email() });

export type AuthUser = z.infer<typeof authUserSchema>;
export type LoginInput = z.infer<typeof loginSchema>;
export type SignupEmailInput = z.infer<typeof signupEmailSchema>;
export type VerifyEmailInput = z.infer<typeof verifyEmailSchema>;
export type CheckEmailInput = z.infer<typeof checkEmailSchema>;
