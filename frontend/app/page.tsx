import { redirect } from "next/navigation";
import { getServerUser } from "@/app/(app)/_lib/get-server-user";

// Entry point: send authenticated users to the app, everyone else to login.
export default async function RootPage() {
  const user = await getServerUser();
  redirect(user ? "/workspace" : "/login");
}
