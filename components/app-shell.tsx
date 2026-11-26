"use client";

import { Brand } from "@/components/brand";
import { navigation } from "@/lib/page-data";
import { Bell, Menu, X } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";

export function AppShell({ children }: { children: React.ReactNode }) {
  const path = usePathname(); const [open, setOpen] = useState(false);
  const menu = <nav aria-label="Application" className="space-y-1">{navigation.map(({ href, label, icon: Icon }) => <Link key={href} onClick={() => setOpen(false)} href={href} className={`flex min-h-11 items-center gap-3 rounded-lg px-3 text-sm font-semibold ${path === href ? "bg-[#ddecdf] text-[var(--ink)]" : "text-[#4c6259] hover:bg-[#edf4ef]"}`}><Icon size={18} aria-hidden="true" />{label}</Link>)}</nav>;
  return <div className="min-h-screen bg-[#f8faf8]"><aside className="fixed inset-y-0 left-0 hidden w-64 border-r border-[#dbe5df] bg-white p-5 lg:block"><Brand /><div className="mt-10">{menu}</div><p className="absolute bottom-6 left-5 right-5 text-xs leading-5 text-[#61746b]">Data availability is shown explicitly. Unknown never means accessible.</p></aside><header className="sticky top-0 z-30 flex min-h-16 items-center justify-between border-b border-[#dbe5df] bg-white/95 px-4 backdrop-blur lg:ml-64 lg:px-8"><button aria-label="Open navigation" aria-expanded={open} onClick={() => setOpen(true)} className="rounded-lg p-2 hover:bg-[var(--mist)] lg:hidden"><Menu /></button><div className="lg:hidden"><Brand /></div><div className="ml-auto flex items-center gap-2"><button aria-label="Notifications (not yet configured)" className="rounded-lg p-2 hover:bg-[var(--mist)]"><Bell size={19} /></button><span className="rounded-full bg-[var(--mist)] px-3 py-2 text-sm font-semibold">Guest</span></div></header>{open && <div className="fixed inset-0 z-50 bg-[#17352e]/30 lg:hidden"><aside className="h-full w-80 max-w-[85vw] bg-white p-5 shadow-2xl"><div className="flex items-center justify-between"><Brand /><button aria-label="Close navigation" onClick={() => setOpen(false)} className="rounded-lg p-2 hover:bg-[var(--mist)]"><X /></button></div><div className="mt-8">{menu}</div></aside></div>}<main id="main-content" className="lg:ml-64">{children}</main></div>;
}
