"use client";

import { useEffect } from "react";
import { usePathname, useRouter } from "next/navigation";
import { useQueryClient } from "@tanstack/react-query";
import { onUnauthorized } from "@/lib/api/auth-events";
import { authKeys } from "../api/keys";

// Any route the user can be on WITHOUT a session.
const PUBLIC_PREFIXES = ["/login", "/signup", "/verify-email"];

/** When any request 401s, clear the cached user and bounce to /login (unless we
 * are already on a public route). Mounted once in Providers. */
export function AuthSessionListener() {
  const router = useRouter();
  const pathname = usePathname();
  const queryClient = useQueryClient();

  useEffect(() => {
    return onUnauthorized(() => {
      queryClient.setQueryData(authKeys.currentUser(), null);
      const onPublicRoute = PUBLIC_PREFIXES.some((p) => pathname.startsWith(p));
      if (!onPublicRoute) router.replace("/login");
    });
  }, [router, pathname, queryClient]);

  return null;
}
