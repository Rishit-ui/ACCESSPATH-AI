import { Route } from "lucide-react";
import Link from "next/link";

export function Brand() {
  return <Link href="/" className="inline-flex items-center gap-2 font-bold tracking-[0.14em] text-[var(--ink)]" aria-label="AccessPath AI home"><span className="grid size-9 place-items-center rounded-xl bg-[var(--ink)] text-white"><Route size={20} aria-hidden="true" /></span><span>ACCESSPATH <em className="not-italic text-[var(--moss)]">AI</em></span></Link>;
}
