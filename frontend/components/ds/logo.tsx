import { cn } from "@/lib/utils";
import { siteConfig } from "@/config/site";

// Text wordmark — swap for an <img src="/logo.svg" /> when you have a real mark.
export function Logo({ className }: { className?: string }) {
  return (
    <span className={cn("inline-flex items-center gap-2 font-semibold tracking-tight", className)}>
      <span className="grid h-6 w-6 place-items-center rounded-md bg-primary text-primary-foreground text-xs">
        {siteConfig.name.charAt(0)}
      </span>
      <span className="text-base">{siteConfig.name}</span>
    </span>
  );
}
