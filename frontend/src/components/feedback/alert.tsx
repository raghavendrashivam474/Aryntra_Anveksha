/**
 * alert.tsx
 *
 * Alert / notification banner.
 * Variants: info | success | warning | danger
 */
import * as React from "react";
import { Info, CheckCircle, AlertTriangle, XCircle, X } from "lucide-react";
import { cn } from "@/lib/utils";

export type AlertVariant = "info" | "success" | "warning" | "danger";

export interface AlertProps {
  variant?: AlertVariant;
  title?: string;
  children: React.ReactNode;
  onDismiss?: () => void;
  className?: string;
}

const variantConfig: Record<
  AlertVariant,
  { icon: React.ElementType; classes: string }
> = {
  info: {
    icon: Info,
    classes: "bg-info-muted border-info text-sky-800",
  },
  success: {
    icon: CheckCircle,
    classes: "bg-success-muted border-success text-emerald-800",
  },
  warning: {
    icon: AlertTriangle,
    classes: "bg-warning-muted border-warning text-amber-800",
  },
  danger: {
    icon: XCircle,
    classes: "bg-danger-muted border-danger text-red-800",
  },
};

export function Alert({
  variant = "info",
  title,
  children,
  onDismiss,
  className,
}: AlertProps) {
  const { icon: Icon, classes } = variantConfig[variant];

  return (
    <div
      role="alert"
      className={cn(
        "flex gap-3 rounded-lg border p-4",
        classes,
        className
      )}
    >
      <Icon className="h-5 w-5 shrink-0 mt-0.5" aria-hidden="true" />
      <div className="flex-1 min-w-0">
        {title && (
          <p className="text-label font-semibold mb-1">{title}</p>
        )}
        <div className="text-body-sm">{children}</div>
      </div>
      {onDismiss && (
        <button
          onClick={onDismiss}
          className="shrink-0 rounded p-0.5 hover:bg-black/10 transition-colors"
          aria-label="Dismiss alert"
        >
          <X className="h-4 w-4" />
        </button>
      )}
    </div>
  );
}
