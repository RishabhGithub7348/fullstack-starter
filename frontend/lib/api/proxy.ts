import "server-only";
import type { NextRequest } from "next/server";
import { serverEnv } from "@/lib/env.server";

/**
 * Transparent reverse-proxy to the single upstream backend (the BFF). The
 * backend is the auth boundary, so this injects no API key. It:
 *  - forwards the browser's session cookie UP (so the backend authenticates),
 *  - forwards the backend's `Set-Cookie` DOWN (silent JWT refresh),
 *  - forwards method, query, safe headers, body; enforces a timeout.
 */
const GATEWAY_TIMEOUT_MS = 30_000;

const HOP_BY_HOP = new Set([
  "connection", "keep-alive", "transfer-encoding", "te", "trailer",
  "upgrade", "host", "content-length",
]);

export async function proxyToGateway(req: NextRequest) {
  const base = serverEnv.GATEWAY_URL.replace(/\/$/, "");
  const targetUrl = `${base}${req.nextUrl.pathname}${req.nextUrl.search}`;

  const headers = new Headers();
  req.headers.forEach((value, key) => {
    if (!HOP_BY_HOP.has(key.toLowerCase())) headers.set(key, value);
  });

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), GATEWAY_TIMEOUT_MS);
  const methodHasBody = !["GET", "HEAD"].includes(req.method);

  try {
    const upstream = await fetch(targetUrl, {
      method: req.method,
      headers,
      body: methodHasBody ? await req.arrayBuffer() : undefined,
      signal: controller.signal,
      cache: "no-store",
      redirect: "manual",
    });

    const responseHeaders = new Headers();
    upstream.headers.forEach((value, key) => {
      if (key.toLowerCase() === "set-cookie") return;
      if (!HOP_BY_HOP.has(key.toLowerCase())) responseHeaders.set(key, value);
    });
    for (const cookie of upstream.headers.getSetCookie()) {
      responseHeaders.append("set-cookie", cookie);
    }

    const path = req.nextUrl.pathname;
    if (req.method === "POST" && (path.endsWith("/auth/logout") || path.endsWith("/auth/logout-all"))) {
      responseHeaders.append(
        "set-cookie",
        `${serverEnv.SESSION_COOKIE_NAME}=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax`,
      );
    }

    return new Response(upstream.body, {
      status: upstream.status,
      statusText: upstream.statusText,
      headers: responseHeaders,
    });
  } catch {
    const timedOut = controller.signal.aborted;
    return Response.json(
      {
        success: false,
        error_type: timedOut ? "GATEWAY_TIMEOUT" : "BAD_GATEWAY",
        errors: [timedOut ? "Upstream request timed out" : "Bad gateway"],
      },
      { status: timedOut ? 504 : 502 },
    );
  } finally {
    clearTimeout(timer);
  }
}
