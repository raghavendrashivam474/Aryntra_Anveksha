import type { Config } from "tailwindcss";

const config: Config = {
  // Only process files that actually exist in the project
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/features/**/*.{js,ts,jsx,tsx,mdx}",
  ],

  theme: {
    extend: {
      // ----------------------------------------------------------------
      // Color system
      // Uses CSS custom properties so light/dark mode works via :root
      // ----------------------------------------------------------------
      colors: {
        // Semantic background layers
        background: "hsl(var(--background))",
        foreground: "hsl(var(--foreground))",
        surface:    "hsl(var(--surface))",
        muted:      "hsl(var(--muted))",
        "muted-foreground": "hsl(var(--muted-foreground))",
        "brand-green": "hsl(var(--brand-green))",

        // Primary brand
        primary: {
          DEFAULT:    "hsl(var(--primary))",
          foreground: "hsl(var(--primary-foreground))",
          hover:      "hsl(var(--primary-hover))",
        },

        // Secondary
        secondary: {
          DEFAULT:    "hsl(var(--secondary))",
          foreground: "hsl(var(--secondary-foreground))",
        },

        // Borders and inputs
        border: "hsl(var(--border))",
        input:  "hsl(var(--input))",
        ring:   "hsl(var(--ring))",

        // Card surfaces
        card: {
          DEFAULT:    "hsl(var(--card))",
          foreground: "hsl(var(--card-foreground))",
        },

        // Semantic status - healthcare risk levels
        // These map to: low=success, medium=warning, high=danger
        success: {
          DEFAULT:    "hsl(var(--success))",
          foreground: "hsl(var(--success-foreground))",
          muted:      "hsl(var(--success-muted))",
        },
        warning: {
          DEFAULT:    "hsl(var(--warning))",
          foreground: "hsl(var(--warning-foreground))",
          muted:      "hsl(var(--warning-muted))",
        },
        danger: {
          DEFAULT:    "hsl(var(--danger))",
          foreground: "hsl(var(--danger-foreground))",
          muted:      "hsl(var(--danger-muted))",
        },
        info: {
          DEFAULT:    "hsl(var(--info))",
          foreground: "hsl(var(--info-foreground))",
          muted:      "hsl(var(--info-muted))",
        },
      },

      // ----------------------------------------------------------------
      // Typography
      // ----------------------------------------------------------------
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "Fira Code", "monospace"],
      },

      fontSize: {
        // Display - hero numbers on dashboard
        "display-lg": ["3rem",    { lineHeight: "1.1", fontWeight: "700" }],
        "display":    ["2.25rem", { lineHeight: "1.2", fontWeight: "700" }],

        // Headings
        "h1": ["1.875rem", { lineHeight: "1.3", fontWeight: "700" }],
        "h2": ["1.5rem",   { lineHeight: "1.35", fontWeight: "600" }],
        "h3": ["1.25rem",  { lineHeight: "1.4", fontWeight: "600" }],
        "h4": ["1.125rem", { lineHeight: "1.4", fontWeight: "600" }],

        // Body
        "body-lg": ["1.0625rem", { lineHeight: "1.6" }],
        "body":    ["0.9375rem", { lineHeight: "1.6" }],
        "body-sm": ["0.875rem",  { lineHeight: "1.5" }],

        // UI text
        "label":   ["0.875rem",  { lineHeight: "1.4", fontWeight: "500" }],
        "caption": ["0.8125rem", { lineHeight: "1.4" }],
        "overline":["0.75rem",   { lineHeight: "1.4", fontWeight: "600", letterSpacing: "0.08em" }],
      },

      // ----------------------------------------------------------------
      // Spacing scale
      // ----------------------------------------------------------------
      spacing: {
        "0.5": "0.125rem",
        "1":   "0.25rem",
        "1.5": "0.375rem",
        "2":   "0.5rem",
        "2.5": "0.625rem",
        "3":   "0.75rem",
        "3.5": "0.875rem",
        "4":   "1rem",
        "5":   "1.25rem",
        "6":   "1.5rem",
        "7":   "1.75rem",
        "8":   "2rem",
        "9":   "2.25rem",
        "10":  "2.5rem",
        "12":  "3rem",
        "14":  "3.5rem",
        "16":  "4rem",
        "20":  "5rem",
        "24":  "6rem",
        "32":  "8rem",
        "40":  "10rem",
        "48":  "12rem",
        "64":  "16rem",
        "80":  "20rem",
        "96":  "24rem",
      },

      // ----------------------------------------------------------------
      // Border radius
      // ----------------------------------------------------------------
      borderRadius: {
        "none": "0",
        "sm":   "0.25rem",
        "md":   "0.375rem",
        "lg":   "0.5rem",
        "xl":   "0.75rem",
        "2xl":  "1rem",
        "full": "9999px",
      },

      // ----------------------------------------------------------------
      // Box shadows (elevation system)
      // ----------------------------------------------------------------
      boxShadow: {
        "xs":  "0 1px 2px 0 rgb(0 0 0 / 0.05)",
        "sm":  "0 1px 3px 0 rgb(0 0 0 / 0.1), 0 1px 2px -1px rgb(0 0 0 / 0.1)",
        "md":  "0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1)",
        "lg":  "0 10px 15px -3px rgb(0 0 0 / 0.1), 0 4px 6px -4px rgb(0 0 0 / 0.1)",
        "xl":  "0 20px 25px -5px rgb(0 0 0 / 0.1), 0 8px 10px -6px rgb(0 0 0 / 0.1)",
      },

      // ----------------------------------------------------------------
      // Breakpoints (mobile-first)
      // ----------------------------------------------------------------
      screens: {
        "xs":  "480px",
        "sm":  "640px",
        "md":  "768px",
        "lg":  "1024px",
        "xl":  "1280px",
        "2xl": "1536px",
      },

      // ----------------------------------------------------------------
      // Sidebar width tokens
      // ----------------------------------------------------------------
      width: {
        "sidebar":          "256px",
        "sidebar-collapsed": "64px",
      },
    },
  },
  plugins: [],
};

export default config;

