/**
 * error-boundary.tsx
 *
 * React Error Boundary for the Anveksha frontend.
 *
 * If any child component throws an unhandled error,
 * this boundary catches it and shows a recovery UI
 * instead of a blank page.
 *
 * Usage (wrap any subtree):
 *   <ErrorBoundary>
 *     <SomeComponent />
 *   </ErrorBoundary>
 */
"use client";

import * as React from "react";
import { Button } from "@/components/ui";
import { AlertTriangle } from "lucide-react";

interface ErrorBoundaryState {
  hasError: boolean;
  error: Error | null;
}

interface ErrorBoundaryProps {
  children: React.ReactNode;
  /** Custom fallback UI. If omitted, uses default recovery screen. */
  fallback?: React.ReactNode;
}

export class ErrorBoundary extends React.Component<
  ErrorBoundaryProps,
  ErrorBoundaryState
> {
  constructor(props: ErrorBoundaryProps) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, info: React.ErrorInfo): void {
    // In production this would send to an error tracking service
    console.error("[ErrorBoundary] Caught error:", error, info);
  }

  handleReset = (): void => {
    this.setState({ hasError: false, error: null });
  };

  render(): React.ReactNode {
    if (this.state.hasError) {
      if (this.props.fallback) {
        return this.props.fallback;
      }

      return (
        <div
          role="alert"
          className="flex min-h-[40vh] flex-col items-center justify-center gap-4 p-8 text-center"
        >
          <div className="flex h-16 w-16 items-center justify-center rounded-full bg-danger-muted">
            <AlertTriangle className="h-8 w-8 text-danger" aria-hidden="true" />
          </div>
          <div>
            <h2 className="text-h3 font-semibold text-foreground">
              Something went wrong
            </h2>
            <p className="text-body-sm text-muted-foreground mt-2 max-w-sm">
              We couldn&apos;t load this part of Anveksha.
              Technical details have been logged.
            </p>
          </div>
          <Button
            variant="outline"
            onClick={this.handleReset}
          >
            Try Again
          </Button>
        </div>
      );
    }

    return this.props.children;
  }
}
