import "server-only";
import { cookies, headers } from "next/headers";
import { serverEnv } from "@/lib/env.server";
import { authUserSchema, type AuthUser } from "@/features/auth";

/**
 * Server-side fetch of the current user, forwarding the session cookie to the
 * backend. Returns null when unauthenticated (401). Used by the (app) layout to
 * gate before any dashboard HTML is sent.
 */
export async function getServerUser(): Promise<AuthUser | null> {
  const cookieStore = await cookies();
  const token = cookieStore.get(serverEnv.SESSION_COOKIE_NAME);
  if (!token) return null;

  const base = serverEnv.GATEWAY_URL.replace(/\/$/, "");
  const h = await headers();

  try {
    const res = await fetch(`${base}/api/v1/users/me`, {
      headers: {
        cookie: `${token.name}=${token.value}`,
        "user-agent": h.get("user-agent") ?? "",
      },
      cache: "no-store",
    });
    if (!res.ok) return null;
    const body = await res.json();
    if (!body?.success) return null;
    return authUserSchema.parse(body.data);
  } catch {
    return null;
  }
}
