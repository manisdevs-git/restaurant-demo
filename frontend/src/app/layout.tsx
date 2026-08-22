import type { Metadata } from "next";
import { Inter } from "next/font/google";

import "./globals.css";

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "AI Restaurant Recommendations",
  description: "Zomato-inspired restaurant recommendations powered by structured data and an LLM.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${inter.variable} h-full`}>
      <body className="min-h-full h-full flex flex-col bg-background text-on-surface antialiased">
        {children}
      </body>
    </html>
  );
}
