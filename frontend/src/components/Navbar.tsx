"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Brain, LayoutDashboard, Zap, LogOut, Target, Layers, Sparkles, User } from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import { motion } from "framer-motion";

const navLinks = [
    { href: "/workspaces", label: "Workspaces", icon: Layers },
    { href: "/dashboard", label: "Intelligence", icon: LayoutDashboard },
    { href: "/validate", label: "Validate Idea", icon: Sparkles },
    { href: "/growth", label: "Growth Engine", icon: Target, badge: "Live" },
];

export default function Navbar() {
    const { user, logout } = useAuth();
    const pathname = usePathname();

    return (
        <nav className="fixed top-4 left-1/2 -translate-x-1/2 z-[100] w-[calc(100%-2rem)] max-w-5xl">
            <div className="glass-card flex h-16 items-center justify-between px-6 shadow-2xl shadow-black/50">
                {/* Logo */}
                <Link href="/workspaces" className="flex items-center gap-3 active:scale-95 transition-transform">
                    <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-600 shadow-lg shadow-brand-600/40">
                        <Brain className="h-5 w-5 text-white" />
                    </div>
                    <div className="hidden sm:block">
                        <span className="block font-black text-white text-sm leading-tight tracking-tight">AI GROWTH</span>
                        <span className="block font-bold text-brand-400 text-[10px] leading-tight tracking-[0.2em] uppercase">Operating System</span>
                    </div>
                </Link>

                {/* Nav links */}
                <div className="flex items-center gap-1 bg-white/5 p-1 rounded-2xl border border-white/5">
                    {navLinks.map(({ href, label, icon: Icon, badge }) => {
                        const active = pathname === href || pathname.startsWith(href + "/");
                        return (
                            <Link
                                key={href}
                                href={href}
                                className={`relative flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-semibold transition-all ${active
                                    ? "text-white"
                                    : "text-slate-400 hover:text-white hover:bg-white/5"
                                    }`}
                            >
                                {active && (
                                    <motion.div
                                        layoutId="nav-active"
                                        className="absolute inset-0 bg-brand-600 rounded-xl -z-10"
                                        transition={{ type: "spring", bounce: 0.25, duration: 0.5 }}
                                    />
                                )}
                                <Icon className={`h-4 w-4 ${active ? "text-white" : "text-slate-500"}`} />
                                <span className="hidden md:inline">{label}</span>
                                {badge && (
                                    <span className="flex h-2 w-2 rounded-full bg-brand-400 animate-pulse" />
                                )}
                            </Link>
                        );
                    })}
                </div>

                {/* Right: User + logout */}
                <div className="flex items-center gap-4">
                    <div className="hidden items-center gap-2 lg:flex">
                        <div className="h-8 w-8 rounded-full bg-gradient-to-br from-brand-600 to-indigo-600 p-[1px]">
                            <div className="h-full w-full rounded-full bg-surface-main flex items-center justify-center">
                                <User className="h-4 w-4 text-brand-400" />
                            </div>
                        </div>
                        <span className="text-xs font-bold text-slate-300 max-w-[120px] truncate">{user?.email?.split('@')[0]}</span>
                    </div>
                    <button
                        onClick={logout}
                        className="group flex h-10 w-10 items-center justify-center rounded-xl border border-white/10 bg-white/5 text-slate-400 transition-all hover:bg-red-500/10 hover:border-red-500/30 hover:text-red-400"
                        title="Log out"
                    >
                        <LogOut className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
                    </button>
                </div>
            </div>
        </nav>
    );
}
