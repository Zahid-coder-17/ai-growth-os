import type { Metadata } from "next";
import "./globals.css";
import { AuthProvider } from "@/context/AuthContext";

export const metadata: Metadata = {
    title: "AI Growth OS — Workspace · Project · AI Chat",
    description:
        "AI Growth OS v0.5 — Workspace-based, project-contextual, chat-driven AI operating system for business growth. Market intelligence, lead generation, outreach, content strategy, and revenue forecasting.",
    keywords: ["AI growth", "market intelligence", "business validation", "SaaS", "startup", "AI chat", "growth agent"],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
    return (
        <html lang="en" className="dark">
            <head>
                <link rel="preconnect" href="https://fonts.googleapis.com" />
                <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
                <link
                    href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap"
                    rel="stylesheet"
                />
            </head>
            <body className="antialiased" style={{ fontFamily: "'Inter', sans-serif" }}>
                {/* Ambient background glow */}
                <div className="pointer-events-none fixed inset-0 bg-hero-glow" aria-hidden />
                {/* Auth context wraps every page */}
                <AuthProvider>
                    {children}
                </AuthProvider>
            </body>
        </html>
    );
}
