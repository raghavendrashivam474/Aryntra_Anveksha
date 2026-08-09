/**
 * providers.tsx
 *
 * Application-level React providers.
 * Wraps the entire application with:
 *   - QueryClientProvider (React Query for data fetching)
 *
 * M9 auth: add AuthProvider here when authentication is implemented.
 *
 * This file is a Client Component because providers use React context.
 */
"use client";

import * as React from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

// Create a stable QueryClient instance
// Configuration chosen for a healthcare application:
//   - staleTime: 30s (data considered fresh for 30 seconds)
//   - retry: 2 (retry failed requests twice before showing error)
//   - refetchOnWindowFocus: false (do not silently refetch when user
//     returns to tab - medical data should be explicitly refreshed)
function makeQueryClient(): QueryClient {
  return new QueryClient({
    defaultOptions: {
      queries: {
        staleTime:            30_000,
        retry:                2,
        refetchOnWindowFocus: false,
      },
      mutations: {
        retry: 0,
      },
    },
  });
}

// Singleton for browser, new instance per SSR request
let browserQueryClient: QueryClient | undefined;

function getQueryClient(): QueryClient {
  if (typeof window === "undefined") {
    // Server: always create a new client
    return makeQueryClient();
  }
  // Browser: reuse existing client
  if (!browserQueryClient) {
    browserQueryClient = makeQueryClient();
  }
  return browserQueryClient;
}

export function Providers({ children }: { children: React.ReactNode }) {
  const queryClient = getQueryClient();

  return (
    <QueryClientProvider client={queryClient}>
      {children}
    </QueryClientProvider>
  );
}
