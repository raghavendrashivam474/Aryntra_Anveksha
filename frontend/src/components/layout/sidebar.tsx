"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Home, ClipboardList, Clock, FileText, User } from "lucide-react";
import { cn } from "@/lib/utils/cn";

const NAV_ITEMS = [
  { name: "Home", href: "/", icon: Home },
  { name: "Screening", href: "/screening", icon: ClipboardList },
  { name: "History", href: "/dashboard", icon: Clock },
  { name: "Reports", href: "/reports", icon: FileText },
  { name: "Profile", href: "/profile", icon: User },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <>
      {/* Desktop Floating Sidebar */}
      <aside className="hidden md:flex flex-col w-20 fixed inset-y-0 left-0 z-40 bg-transparent py-8 items-center pointer-events-none">
        <div className="bg-white rounded-full py-6 px-2 flex flex-col gap-6 shadow-sm border border-border h-full max-h-[600px] pointer-events-auto">
          <div className="flex justify-center pb-4 border-b border-border/60">
            <div className="w-10 h-10 bg-primary/10 rounded-full flex items-center justify-center text-primary font-bold text-xl">
              A
            </div>
          </div>
          <nav className="flex flex-col gap-3 flex-1 items-center">
            {NAV_ITEMS.map((item) => {
              const isActive = pathname === item.href || (item.href !== "/" && pathname?.startsWith(item.href));
              const Icon = item.icon;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={cn(
                    "w-12 h-12 flex items-center justify-center rounded-full transition-all duration-200 group relative",
                    isActive 
                      ? "bg-primary text-primary-foreground shadow-md" 
                      : "text-muted-foreground hover:bg-primary/10 hover:text-primary"
                  )}
                >
                  <Icon className="w-5 h-5" />
                  <span className="sr-only">{item.name}</span>
                  <div className="absolute left-14 bg-foreground text-background text-xs px-2 py-1 rounded opacity-0 group-hover:opacity-100 pointer-events-none transition-opacity whitespace-nowrap z-50">
                    {item.name}
                  </div>
                </Link>
              );
            })}
          </nav>
        </div>
      </aside>

      {/* Mobile Bottom Nav */}
      <nav className="md:hidden fixed bottom-0 left-0 right-0 z-50 bg-white border-t border-border flex justify-around items-center h-16 pb-safe">
        {NAV_ITEMS.slice(0, 4).map((item) => {
          const isActive = pathname === item.href || (item.href !== "/" && pathname?.startsWith(item.href));
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex flex-col items-center justify-center w-full h-full space-y-1 transition-colors",
                isActive ? "text-primary" : "text-muted-foreground"
              )}
            >
              <div className={cn("p-1 rounded-full", isActive && "bg-primary/10")}>
                <Icon className="w-5 h-5" />
              </div>
              <span className="text-[10px] font-medium">{item.name}</span>
            </Link>
          );
        })}
      </nav>
    </>
  );
}