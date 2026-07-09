"use client";

import { useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { authKeys, type AuthUser } from "@/features/auth";

/** Seeds the server-fetched user into React Query so client consumers read it
 * immediately (no refetch flash). The useState initializer runs exactly once. */
export function AuthHydrator({ user }: { user: AuthUser }) {
  const queryClient = useQueryClient();
  useState(() => {
    queryClient.setQueryData(authKeys.currentUser(), user);
    return true;
  });
  return null;
}
