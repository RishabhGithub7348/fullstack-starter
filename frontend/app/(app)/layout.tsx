import { redirect } from "next/navigation";
import { AuthHydrator } from "./_components/auth-hydrator";
import { getServerUser } from "./_lib/get-server-user";

/**
 * Authoritative server-side auth gate. No session -> /login before any HTML.
 * The user is seeded into React Query; each page renders its own chrome.
 */
export default async function AppLayout({ children }: { children: React.ReactNode }) {
  const user = await getServerUser();
  if (!user) redirect("/login");
  return (
    <>
      <AuthHydrator user={user} />
      {children}
    </>
  );
}
