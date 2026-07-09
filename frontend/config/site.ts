export const siteConfig = {
  name: "Starter",
  description: "A full-stack starter with auth.",
  url: process.env.NEXT_PUBLIC_APP_URL ?? "http://localhost:3000",
} as const;

export type SiteConfig = typeof siteConfig;
