/**
 * app-layout.tsx
 *
 * Root application layout.
 * Composes: Sidebar + Header + Main content area
 *
 *  ┌────────────────────────────────────────────┐
 *  │                  Header                    │
 *  ├──────────────┬─────────────────────────────┤
 *  │              │                             │
 *  │   Sidebar    │       {children}            │
 *  │              │                             │
 *  └──────────────┴─────────────────────────────┘
 *
 * Mobile: sidebar becomes a slide-in drawer.
 * Tablet: sidebar collapses to icon-only.
 * Desktop: sidebar fully expanded.
 */
"use client";

import * as React from "react";
import { Sidebar } from "./sidebar";
import { Header } from "./header";

interface AppLayoutProps {
  children: React.ReactNode;
  /** Page title shown in the header */
  title?: string;
}

export function AppLayout({ children, title }: AppLayoutProps) {
  const [sidebarCollapsed, setSidebarCollapsed] = React.useState(false);
  const [mobileMenuOpen, setMobileMenuOpen]     = React.useState(false);

  return (
    <div className="flex h-screen overflow-hidden bg-background">
      {/* ----------------------------------------------------------------
       * Desktop Sidebar
       * Hidden on mobile - shown on md+ screens
       * --------------------------------------------------------------- */}
      <div className="hidden md:flex">
        <Sidebar
          collapsed={sidebarCollapsed}
          onToggle={() => setSidebarCollapsed((prev) => !prev)}
        />
      </div>

      {/* ----------------------------------------------------------------
       * Mobile Sidebar Overlay
       * --------------------------------------------------------------- */}
      {mobileMenuOpen && (
        <>
          {/* Backdrop */}
          <div
            className="fixed inset-0 z-40 bg-black/40 md:hidden"
            onClick={() => setMobileMenuOpen(false)}
            aria-hidden="true"
          />
          {/* Drawer */}
          <div className="fixed inset-y-0 left-0 z-50 md:hidden">
            <Sidebar />
          </div>
        </>
      )}

      {/* ----------------------------------------------------------------
       * Main content area
       * --------------------------------------------------------------- */}
      <div className="flex flex-1 flex-col overflow-hidden">
        <Header
          title={title}
          onMenuToggle={() => setMobileMenuOpen((prev) => !prev)}
        />

        {/* Scrollable page content */}
        <main
          id="main-content"
          className="flex-1 overflow-y-auto p-4 md:p-6 lg:p-8"
        >
          {children}
        </main>
      </div>
    </div>
  );
}