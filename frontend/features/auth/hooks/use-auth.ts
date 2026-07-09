"use client";

import { useCurrentUser, useLogout } from "../api";

/** One hook for the whole auth state + logout action. */
export function useAuth() {
  const { data: user, isLoading, isFetching, isError } = useCurrentUser();
  const logoutMutation = useLogout();
  return {
    user: user ?? null,
    isAuthenticated: Boolean(user),
    isLoading,
    isFetching,
    isError,
    logout: logoutMutation.mutate,
    isLoggingOut: logoutMutation.isPending,
  };
}
