/**
 * layout.tsx  (Root Layout)
 *
 * Next.js App Router root layout.
 * Applied to every page in the application.
 *
 * Responsibilities:
 *   - HTML document structure
 *   - Global font loading
 *   - Application providers (React Query, etc.)
 *   - Global error boundary
 *   - Accessibility: skip-to-content link
 */
import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { Providers } from "@/components/shared/providers";
import { ErrorBoundary } from "@/components/shared/error-boundary";

const inter = Inter({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-inter",
});

export const metadata: Metadata = {
  title: {
    default:  "Aryntra Anveksha",
    template: "%s | Aryntra Anveksha",
  },
  description: "AI-Assisted Health Screening Platform",
  robots: "noindex, nofollow", // Healthcare platform - not for public indexing
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={inter.variable}>
      <body>
        {/* Accessibility: skip navigation for keyboard/screen-reader users */}
        <a
          href="#main-content"
          className="sr-only focus:not-sr-only focus:fixed focus:top-4 focus:left-4 focus:z-50 focus:px-4 focus:py-2 focus:bg-primary focus:text-primary-foreground focus:rounded-md"
        >
          Skip to main content
        </a>

        <Providers>
          <ErrorBoundary>
            {children}
          </ErrorBoundary>
        </Providers>
      </body>
    </html>
  );
}
