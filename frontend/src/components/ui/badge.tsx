/**
 * badge.tsx
 *
 * Small inline label for status, risk levels, categories.
 * Variants map to the semantic color system.
 */
import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center rounded-full px-2.5 py-0.5 text-caption font-medium transition-colors",
  {
    variants: {
      variant: {
        default:  "bg-muted text-muted-foreground",
        primary:  "bg-primary text-primary-foreground",
        success:  "bg-success-muted text-emerald-700",
        warning:  "bg-warning-muted text-amber-700",
        danger:   "bg-danger-muted text-red-700",
        info:     "bg-info-muted text-sky-700",
        outline:  "border border-border text-foreground bg-transparent",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  }
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {}

export function Badge({ className, variant, ...props }: BadgeProps) {
  return (
    <span
      className={cn(badgeVariants({ variant, className }))}
      {...props}
    />
  );
}
