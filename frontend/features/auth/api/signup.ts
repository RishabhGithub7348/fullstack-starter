import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "@/lib/api/client";
import { authKeys } from "./keys";
import type { CheckEmailInput, SignupEmailInput, VerifyEmailInput } from "../schemas/auth.schema";

/** Register -> POST /api/v1/auth/signup (sends an OTP). */
export const useSignupEmail = () =>
  useMutation({
    mutationFn: async (input: SignupEmailInput) => (await apiClient.post("/auth/signup", input)).data,
  });

/** Confirm OTP -> POST /api/v1/auth/verify-email (sets the session cookie). */
export const useVerifyEmail = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (input: VerifyEmailInput) => (await apiClient.post("/auth/verify-email", input)).data,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: authKeys.currentUser() }),
  });
};

/** Resend the code -> POST /api/v1/auth/resend-verification. */
export const useResendVerification = () =>
  useMutation({
    mutationFn: async (input: CheckEmailInput) => (await apiClient.post("/auth/resend-verification", input)).data,
  });
