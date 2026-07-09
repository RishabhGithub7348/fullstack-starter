import { useMutation, useQueryClient, type QueryClient } from "@tanstack/react-query";
import { apiClient } from "@/lib/api/client";
import { authKeys } from "./keys";

function finishLogout(queryClient: QueryClient) {
  queryClient.setQueryData(authKeys.currentUser(), null);
  queryClient.clear();
  if (typeof window !== "undefined") window.location.href = "/login";
}

export const useLogout = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async () => (await apiClient.post("/auth/logout")).data,
    onSettled: () => finishLogout(queryClient),
  });
};
