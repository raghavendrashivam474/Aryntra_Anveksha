/**
 * sidebar.tsx
 *
 * Anveksha application navigation sidebar.
 *
 * Contains navigation links for all major sections:
 *   Overview, Screening, Results, Dashboard, Reports, Audit
 *
 * M9.1 establishes the shell.
 * M9.2+ populates each route with real content.
 */
"use client";

import * as React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  ClipboardList,
  FileText,
  BarChart3,
  Shield,
  Activity,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { env } from "@/lib/config";

// ---------------------------------------------------------------------------
// Navigation item definitions
// ---------------------------------------------------------------------------
interface NavItem {
  label: string;
  href: string;
  icon: React.ElementType;
  description: string;
}

const NAV_ITEMS: NavItem[] = [
  {
    label:       "Overview",
    href:        "/",
    icon:        LayoutDashboard,
    description: "Application overview and health status",
  },
  {
    label:       "Screening",
    href:        "/screening",
    icon:        ClipboardList,
    description: "Run a new patient health screening",
  },
  {
    label:       "Results",
    href:        "/results",
    icon:        Activity,
    description: "View screening results and assessments",
  },
  {
    label:       "Dashboard",
    href:        "/dashboard",
    icon:        BarChart3,
    description: "Analytics and population insights",
  },
  {
    label:       "Reports",
    href:        "/reports",
    icon:        FileText,
    description: "Generate and export health reports",
  },
  {
    label:       "Audit",
    href:        "/audit",
    icon:        Shield,
    description: "Compliance and audit trail",
  },
];

// ---------------------------------------------------------------------------
// Sidebar component
// ---------------------------------------------------------------------------
interface SidebarProps {
  collapsed?: boolean;
  onToggle?: () => void;
}

export function Sidebar({ collapsed = false, onToggle }: SidebarProps) {
  const pathname = usePathname();

  const isActive = (href: string): boolean => {
    if (href === "/") return pathname === "/";
    return pathname.startsWith(href);
  };

  return (
    <aside
      className={cn(
        "flex flex-col border-r border-border bg-surface",
        "transition-all duration-200 ease-in-out",
        "relative shrink-0",
        collapsed ? "w-16" : "w-64"
      )}
      aria-label="Main navigation"
    >
      {/* Logo / Brand */}
      <div className={cn(
        "flex h-16 items-center border-b border-border px-4 shrink-0",
        collapsed ? "justify-center" : "gap-3"
      )}>
        <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-primary">
          <Activity className="h-4 w-4 text-white" aria-hidden="true" />
        </div>
        {!collapsed && (
          <div className="min-w-0">
            <p className="text-label font-semibold text-foreground truncate">
              {env.appName}
            </p>
            <p className="text-caption text-muted-foreground">
              v{env.appVersion}
            </p>
          </div>
        )}
      </div>

      {/* Navigation links */}
      <nav className="flex-1 overflow-y-auto py-4">
        <ul role="list" className="space-y-0.5 px-2">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = isActive(item.href);

            return (
              <li key={item.href}>
                <Link
                  href={item.href}
                  title={collapsed ? item.label : undefined}
                  aria-label={item.label}
                  aria-current={active ? "page" : undefined}
                  className={cn(
                    "flex items-center rounded-lg px-3 py-2.5 gap-3",
                    "text-body-sm font-medium transition-colors duration-150",
                    "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                    active
                      ? "bg-primary/10 text-primary"
                      : "text-muted-foreground hover:bg-muted hover:text-foreground",
                    collapsed && "justify-center px-2"
                  )}
                >
                  <Icon
                    className={cn("h-5 w-5 shrink-0", active && "text-primary")}
                    aria-hidden="true"
                  />
                  {!collapsed && (
                    <span className="truncate">{item.label}</span>
                  )}
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>

      {/* Collapse toggle button */}
      {onToggle && (
        <div className="border-t border-border p-2">
          <button
            onClick={onToggle}
            className={cn(
              "flex w-full items-center rounded-lg px-3 py-2 gap-3",
              "text-caption text-muted-foreground hover:bg-muted hover:text-foreground",
              "transition-colors duration-150",
              "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
              collapsed && "justify-center px-2"
            )}
            aria-label={collapsed ? "Expand navigation" : "Collapse navigation"}
          >
            {collapsed ? (
              <ChevronRight className="h-4 w-4" aria-hidden="true" />
            ) : (
              <>
                <ChevronLeft className="h-4 w-4" aria-hidden="true" />
                <span>Collapse</span>
              </>
            )}
          </button>
        </div>
      )}
    </aside>
  );
}