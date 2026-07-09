import { useMutation, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "@/lib/api/client";
import { authKeys } from "./keys";
import type { CheckEmailInput, LoginInput } from "../schemas/auth.schema";
import type { CheckEmailResult } from "../types";

/** Email + password login -> POST /api/v1/auth/login. */
export const useLogin = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (input: LoginInput) => (await apiClient.post("/auth/login", input)).data,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: authKeys.currentUser() }),
  });
};

/** Email-first branch -> POST /api/v1/auth/check-email. */
export const useCheckEmail = () =>
  useMutation({
    mutationFn: async (input: CheckEmailInput): Promise<CheckEmailResult> =>
      (await apiClient.post("/auth/check-email", input)).data as CheckEmailResult,
  });
