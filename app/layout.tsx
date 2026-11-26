import type { Metadata } from "next";
import "./globals.css";
import { Providers } from "@/components/providers";

export const metadata: Metadata = {
  title: "AccessPath AI",
  description: "Accessibility-aware pedestrian intelligence.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body><a className="sr-only focus:not-sr-only focus:absolute focus:z-50 focus:m-3 focus:rounded bg-white p-3" href="#main-content">Skip to content</a><Providers>{children}</Providers></body></html>;
}
