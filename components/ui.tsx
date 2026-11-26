import { cn } from "@/lib/utils";
import type { ButtonHTMLAttributes, ReactNode } from "react";

export function Button({ children, className, variant = "primary", ...props }: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: "primary" | "secondary" | "quiet" }) {
  const styles = { primary: "bg-[var(--ink)] text-white hover:bg-[var(--moss)]", secondary: "border border-[var(--ink)] bg-white text-[var(--ink)] hover:bg-[var(--mist)]", quiet: "text-[var(--ink)] hover:bg-[var(--mist)]" };
  return <button className={cn("inline-flex min-h-11 items-center justify-center rounded-lg px-4 font-semibold transition-colors disabled:cursor-not-allowed disabled:opacity-50", styles[variant], className)} {...props}>{children}</button>;
}

export function Card({ children, className }: { children: ReactNode; className?: string }) { return <section className={cn("rounded-2xl border border-[#dbe5df] bg-white p-5 shadow-[0_4px_16px_rgba(23,53,46,.06)]", className)}>{children}</section>; }
export function Status({ children, tone = "neutral" }: { children: ReactNode; tone?: "neutral" | "warning" | "success" | "danger" }) { const shades = { neutral: "bg-[#e9efec] text-[#3b554c]", warning: "bg-[#fff1dc] text-[#875111]", success: "bg-[#def2e5] text-[#24603b]", danger: "bg-[#fae5e2] text-[#92362e]" }; return <span className={cn("inline-flex rounded-full px-2.5 py-1 text-xs font-bold", shades[tone])}>{children}</span>; }
