import type { Metadata } from "next";
import { ScreeningShell } from "@/features/screening/screening-shell";

export const metadata: Metadata = {
  title: "Health Screening - Anveksha",
  description: "Complete your Anveksha health screening assessment.",
};

export default function ScreeningPage() {
  return <ScreeningShell />;
}