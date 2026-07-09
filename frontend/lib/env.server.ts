import "server-only";
import { z } from "zod";

const serverSchema = z.object({
  NODE_ENV: z.enum(["development", "test", "production"]).default("development"),
  // The single upstream backend. The proxy forwards the session cookie through.
  GATEWAY_URL: z.string().url(),
  SESSION_COOKIE_NAME: z.string().default("session_token"),
});

export const serverEnv = (() => {
  const parsed = serverSchema.safeParse(process.env);
  if (!parsed.success) {
    throw new Error("Invalid server environment variables");
  }
  return parsed.data;
})();
