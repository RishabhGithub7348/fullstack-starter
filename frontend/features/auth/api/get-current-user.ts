import { queryOptions, useQuery } from "@tanstack/react-query";
import { apiClient } from "@/lib/api/client";
import { isApiError } from "@/lib/types/api";
import { authKeys } from "./keys";
import { authUserSchema, type AuthUser } from "../schemas/auth.schema";

/** The auth heartbeat: GET /api/v1/users/me. Returns null on 401. */
export const currentUserOptions = () =>
  queryOptions<AuthUser | null>({
    queryKey: authKeys.currentUser(),
    queryFn: async () => {
      try {
        const res = await apiClient.get("/users/me");
        return authUserSchema.parse(res.data);
      } catch (error) {
        if (isApiError(error) && error.status === 401) return null;
        throw error;
      }
    },
    staleTime: 5 * 60 * 1000,
    retry: false,
  });

export const useCurrentUser = () => useQuery(currentUserOptions());
