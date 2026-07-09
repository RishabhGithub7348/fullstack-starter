import type { NextRequest } from "next/server";
import { proxyToGateway } from "@/lib/api/proxy";

/**
 * BFF proxy. Every `/api/*` request flows through here to the backend with the
 * session cookie passed through both directions. New endpoints need no code here.
 */
export const dynamic = "force-dynamic";

async function handler(req: NextRequest) {
  return proxyToGateway(req);
}

export {
  handler as GET,
  handler as POST,
  handler as PUT,
  handler as PATCH,
  handler as DELETE,
  handler as HEAD,
  handler as OPTIONS,
};
