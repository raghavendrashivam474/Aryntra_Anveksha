/**
 * header.tsx
 *
 * Anveksha top application header.
 * Contains: page title, backend health indicator, profile area.
 */
"use client";

import * as React from "react";
import { Menu } from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui";
import { env } from "@/lib/config";

export interface HeaderProps {
  /** Page title shown in the header */
  title?: string;
  /** Callback for mobile menu toggle */
  onMenuToggle?: () => void;
  className?: string;
}

export function Header({ title, onMenuToggle, className }: HeaderProps) {
  return (
    <header
      className={cn(
        "flex h-16 shrink-0 items-center border-b border-border",
        "bg-surface px-4 gap-4",
        className
      )}
    >
      {/* Mobile menu button */}
      {onMenuToggle && (
        <Button
          variant="ghost"
          size="icon"
          onClick={onMenuToggle}
          aria-label="Open navigation menu"
          className="md:hidden"
        >
          <Menu className="h-5 w-5" aria-hidden="true" />
        </Button>
      )}

      {/* Page title */}
      <div className="flex-1 min-w-0">
        {title && (
          <h1 className="text-h4 font-semibold text-foreground truncate">
            {title}
          </h1>
        )}
      </div>

      {/* Right side: environment badge + profile */}
      <div className="flex items-center gap-3">
        {/* Environment indicator - only visible in non-production */}
        {!env.isProduction && (
          <span className="hidden sm:inline-flex items-center gap-1.5 rounded-full bg-warning-muted px-2.5 py-0.5 text-caption font-medium text-amber-700">
            <span className="h-1.5 w-1.5 rounded-full bg-amber-500" aria-hidden="true" />
            {env.appEnv}
          </span>
        )}

        {/* Backend status indicator */}
        <BackendStatusIndicator />

        {/* Profile placeholder - M9 auth will replace this */}
        <div
          className="flex h-8 w-8 items-center justify-center rounded-full bg-primary/10 text-primary text-caption font-semibold"
          aria-label="User profile"
          role="img"
        >
          U
        </div>
      </div>
    </header>
  );
}

// ---------------------------------------------------------------------------
// Backend health status indicator
// Polls GET /health to show a live backend connection indicator
// ---------------------------------------------------------------------------
function BackendStatusIndicator() {
  const [status, setStatus] = React.useState<"checking" | "ok" | "error">("checking");

  React.useEffect(() => {
    let mounted = true;

    async function checkHealth() {
      try {
        const res = await fetch(`${env.apiBaseUrl}/health`, {
          signal: AbortSignal.timeout(5000),
        });
        if (mounted) setStatus(res.ok ? "ok" : "error");
      } catch {
        if (mounted) setStatus("error");
      }
    }

    checkHealth();
    const interval = setInterval(checkHealth, 30_000);
    return () => {
      mounted = false;
      clearInterval(interval);
    };
  }, []);

  const config = {
    checking: { color: "bg-muted-foreground", label: "Checking backend..." },
    ok:       { color: "bg-success",          label: "Backend connected" },
    error:    { color: "bg-danger",            label: "Backend unavailable" },
  }[status];

  return (
    <div
      className="flex items-center gap-1.5"
      title={config.label}
      aria-label={config.label}
    >
      <span
        className={cn(
          "h-2 w-2 rounded-full",
          config.color,
          status === "checking" && "animate-pulse"
        )}
        aria-hidden="true"
      />
      <span className="hidden sm:inline text-caption text-muted-foreground">
        API
      </span>
    </div>
  );
}