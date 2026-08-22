import type { Metadata } from "next";
import Link from "next/link";
import { Shield, Brain, Sparkles, Activity } from "lucide-react";
import { AppLayout } from "@/components/layout";
import { Button } from "@/components/ui/button";

export const metadata: Metadata = {
  title: "Welcome to Anveksha",
};

export default function WelcomePage() {
  return (
    <AppLayout title="Welcome">
      <div className="max-w-3xl mx-auto flex flex-col items-center justify-center min-h-[75vh] text-center px-4 animate-in fade-in duration-700 slide-in-from-bottom-4">
        
        <div className="w-16 h-16 bg-primary/10 text-primary rounded-2xl flex items-center justify-center mb-8 shadow-sm">
          <Activity className="w-8 h-8" />
        </div>
        
        <h1 className="text-display font-bold mb-4 tracking-tight leading-tight">
          Understand your health.<br />Take informed next steps.
        </h1>
        
        <p className="text-body-lg text-muted-foreground mb-12 max-w-xl">
          Complete a guided health screening to receive a personalized risk assessment, AI-assisted insights, and actionable recommendations.
        </p>
        
        <div className="grid sm:grid-cols-2 gap-4 w-full max-w-2xl mb-12 text-left">
          <div className="bg-white p-5 rounded-2xl border border-border/60 shadow-sm hover:shadow-md transition-shadow">
            <Shield className="w-6 h-6 text-brand-green mb-3" />
            <h3 className="font-semibold mb-1">Preventive Screening</h3>
            <p className="text-body-sm text-muted-foreground">Identify potential health risks early through structured assessment.</p>
          </div>
          <div className="bg-white p-5 rounded-2xl border border-border/60 shadow-sm hover:shadow-md transition-shadow">
            <Brain className="w-6 h-6 text-primary mb-3" />
            <h3 className="font-semibold mb-1">AI-Assisted Insights</h3>
            <p className="text-body-sm text-muted-foreground">Understand the &quot;why&quot; behind your results with contextual explanations.</p>
          </div>
          <div className="bg-white p-5 rounded-2xl border border-border/60 shadow-sm hover:shadow-md transition-shadow">
            <Sparkles className="w-6 h-6 text-brand-green mb-3" />
            <h3 className="font-semibold mb-1">Actionable Steps</h3>
            <p className="text-body-sm text-muted-foreground">Get personalized recommendations tailored to your profile.</p>
          </div>
          <div className="bg-white p-5 rounded-2xl border border-border/60 shadow-sm hover:shadow-md transition-shadow">
            <Shield className="w-6 h-6 text-muted-foreground mb-3" />
            <h3 className="font-semibold mb-1">Secure & Private</h3>
            <p className="text-body-sm text-muted-foreground">Your health data is strictly protected under privacy standards.</p>
          </div>
        </div>

        <div className="flex flex-col items-center gap-4">
          <Link href="/screening">
            <Button size="lg" className="rounded-full px-10 h-14 text-base font-medium shadow-md hover:shadow-lg transition-all hover:-translate-y-0.5">
              Start Screening
            </Button>
          </Link>
          <p className="text-caption text-muted-foreground flex items-center gap-2 bg-muted px-3 py-1.5 rounded-full">
            <Shield className="w-3.5 h-3.5" />
            This is a preventive assessment, not a medical diagnosis.
          </p>
        </div>
      </div>
    </AppLayout>
  );
}