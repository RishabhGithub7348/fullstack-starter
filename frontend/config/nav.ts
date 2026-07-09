import type { LucideIcon } from "lucide-react";
import { LayoutDashboard } from "lucide-react";

export interface NavItem {
  title: string;
  href: string;
  icon: LucideIcon;
}

// Add authenticated app sections here as you build them.
export const mainNav: NavItem[] = [
  { title: "Workspace", href: "/workspace", icon: LayoutDashboard },
];
