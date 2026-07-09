// React Query cache keys for the auth feature. One namespace per feature.
export const authKeys = {
  all: ["auth"] as const,
  currentUser: () => [...authKeys.all, "current-user"] as const,
};
