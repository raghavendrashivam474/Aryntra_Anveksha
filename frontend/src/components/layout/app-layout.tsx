import { ReactNode } from "react";
import { Sidebar } from "./sidebar";
import { cn } from "@/lib/utils/cn";

interface AppLayoutProps {
  children: ReactNode;
  title?: string;
  className?: string;
}

export function AppLayout({ children, className }: AppLayoutProps) {
  return (
    <div className="min-h-screen bg-background flex flex-col md:flex-row">
      <Sidebar />
      <main 
        id="main-content"
        className={cn(
          "flex-1 flex flex-col md:ml-20 min-h-screen w-full transition-all",
          "pb-20 md:pb-0", // Space for mobile nav
          className
        )}
      >
        <div className="flex-1 w-full max-w-5xl mx-auto p-4 sm:p-6 lg:p-8 pt-8 md:pt-12">
          {children}
        </div>
      </main>
    </div>
  );
}
