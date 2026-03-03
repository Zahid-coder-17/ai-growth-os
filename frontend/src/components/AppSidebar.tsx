"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
    Brain, ChevronRight, Plus, LogOut,
    Layers, ChevronDown, PanelLeftClose, PanelLeft, Search, Command
} from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import apiClient from "@/lib/api";
import MovingBackground from "@/components/MovingBackground";

interface Workspace {
    id: string; name: string; emoji: string; description?: string;
    projects: Project[];
}
interface Project {
    id: string; name: string; emoji: string; business_idea: string;
}

export default function AppSidebar({ children }: { children: React.ReactNode }) {
    const { user, logout } = useAuth();
    const pathname = usePathname();
    const [collapsed, setCollapsed] = useState(false);
    const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
    const [expandedWs, setExpandedWs] = useState<Set<string>>(new Set());

    useEffect(() => {
        apiClient.get<Workspace[]>("/api/v1/workspaces").then(r => {
            setWorkspaces(r.data);
            if (r.data.length > 0 && expandedWs.size === 0) setExpandedWs(new Set([r.data[0].id]));
        }).catch(() => { });
    }, [pathname]);

    const toggleWs = (id: string) =>
        setExpandedWs(prev => { const s = new Set(prev); s.has(id) ? s.delete(id) : s.add(id); return s; });

    return (
        <div className="flex h-screen overflow-hidden bg-surface-main">
            {/* ── Sidebar ── */}
            <motion.aside
                animate={{ width: collapsed ? 80 : 280 }}
                transition={{ duration: 0.4, ease: [0.16, 1, 0.3, 1] }}
                className="relative flex flex-col border-r border-white/[0.05] bg-white/[0.01] backdrop-blur-3xl z-40 overflow-hidden shrink-0"
            >
                {/* Header */}
                <div className="flex h-20 items-center gap-3 px-6 shrink-0">
                    <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-brand-600 shadow-lg shadow-brand-600/30">
                        <Brain className="h-5 w-5 text-white" />
                    </div>
                    {!collapsed && (
                        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex flex-col">
                            <span className="text-sm font-black text-white leading-tight tracking-tight">AI GROWTH</span>
                            <span className="text-[9px] font-bold text-brand-400 leading-tight uppercase tracking-widest">Operating System</span>
                        </motion.div>
                    )}
                </div>

                {/* Sub-header: Search */}
                {!collapsed && (
                    <div className="px-4 mb-6">
                        <div className="flex items-center gap-2 rounded-xl bg-white/[0.03] border border-white/5 px-3 py-2 text-slate-500 group focus-within:border-brand-500/50 transition-all">
                            <Search className="h-3.5 w-3.5" />
                            <input placeholder="Quick find..." className="bg-transparent border-none text-[11px] outline-none w-full" />
                            <div className="flex items-center gap-1 rounded bg-white/5 px-1 py-0.5 border border-white/5">
                                <Command className="h-2 w-2" />
                                <span className="text-[8px] font-bold">K</span>
                            </div>
                        </div>
                    </div>
                )}

                <div className="flex-1 overflow-y-auto pt-2 pb-6 space-y-6 px-4 scrollbar-none">
                    {/* Navigation Section */}
                    <div className="space-y-1">
                        <h4 className={`px-3 mb-2 text-[10px] font-black uppercase tracking-[0.2em] text-slate-600 ${collapsed ? 'text-center' : ''}`}>
                            {collapsed ? '—' : 'Main Interface'}
                        </h4>
                        {[
                            { href: "/workspaces", label: "Workspaces", icon: Layers },
                        ].map(({ href, label, icon: Icon }) => {
                            const active = pathname === href || (href !== '/' && pathname.startsWith(href));
                            return (
                                <Link key={href} href={href}
                                    className={`flex items-center gap-3 rounded-xl px-3 py-2.5 transition-all group ${active ? 'bg-brand-600/10 text-white' : 'text-slate-500 hover:text-white hover:bg-white/[0.03]'}`}>
                                    <div className={`flex h-8 w-8 items-center justify-center rounded-lg transition-colors ${active ? 'bg-brand-600 text-white' : 'bg-white/[0.03] group-hover:bg-white/10'}`}>
                                        <Icon className="h-4 w-4" />
                                    </div>
                                    {!collapsed && <span className="text-xs font-bold">{label}</span>}
                                </Link>
                            );
                        })}
                    </div>

                    {/* Workspaces Section */}
                    {!collapsed && (
                        <div className="space-y-2">
                            <div className="flex items-center justify-between px-3">
                                <h4 className="text-[10px] font-black uppercase tracking-[0.2em] text-slate-600">Contexts</h4>
                                <Link href="/workspaces" className="p-1 rounded-md hover:bg-white/5 text-slate-600 hover:text-brand-400 transition-colors">
                                    <Plus className="h-3 w-3" />
                                </Link>
                            </div>

                            <div className="space-y-1">
                                {workspaces.map(ws => (
                                    <div key={ws.id} className="space-y-0.5">
                                        <button
                                            onClick={() => toggleWs(ws.id)}
                                            className={`flex w-full items-center gap-3 rounded-xl px-3 py-2 text-xs transition-all group ${expandedWs.has(ws.id) ? 'bg-white/[0.02]' : 'hover:bg-white/[0.02]'}`}
                                        >
                                            <span className="text-base group-hover:scale-110 transition-transform">{ws.emoji}</span>
                                            <span className="flex-1 text-left font-bold text-slate-300 truncate">{ws.name}</span>
                                            <ChevronDown className={`h-3 w-3 text-slate-600 transition-transform ${expandedWs.has(ws.id) ? "" : "-rotate-90"}`} />
                                        </button>

                                        <AnimatePresence>
                                            {expandedWs.has(ws.id) && (
                                                <motion.div
                                                    initial={{ height: 0, opacity: 0 }}
                                                    animate={{ height: 'auto', opacity: 1 }}
                                                    exit={{ height: 0, opacity: 0 }}
                                                    className="overflow-hidden ml-6 space-y-0.5 border-l border-white/[0.05] pl-3 py-1"
                                                >
                                                    {ws.projects.map(p => (
                                                        <Link key={p.id} href={`/projects/${p.id}`}
                                                            className={`flex items-center gap-2 rounded-lg py-1.5 px-2 text-[11px] font-medium transition-all ${pathname.includes(p.id) ? 'text-brand-400 bg-brand-400/5' : 'text-slate-500 hover:text-white hover:bg-white/5'}`}>
                                                            <span>{p.emoji}</span>
                                                            <span className="truncate">{p.name}</span>
                                                        </Link>
                                                    ))}
                                                    {ws.projects.length === 0 && (
                                                        <p className="py-1 text-[10px] italic text-slate-700">No active projects</p>
                                                    )}
                                                </motion.div>
                                            )}
                                        </AnimatePresence>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                </div>

                {/* Footer toggle */}
                <div className="p-4 border-t border-white/[0.05]">
                    <button
                        onClick={() => setCollapsed(!collapsed)}
                        className="flex w-full items-center gap-3 rounded-xl px-3 py-2 text-slate-500 hover:text-white hover:bg-white/[0.03] transition-all"
                    >
                        {collapsed ? <PanelLeft className="h-4 w-4 mx-auto" /> : (
                            <>
                                <PanelLeftClose className="h-4 w-4 shrink-0" />
                                <span className="text-xs font-bold">Collapse Panel</span>
                            </>
                        )}
                    </button>
                </div>
            </motion.aside>

            {/* ── Main content ── */}
            <main className="flex-1 flex flex-col relative overflow-hidden">
                <MovingBackground />
                <div className="flex-1 overflow-y-auto overflow-x-hidden relative z-10">
                    {children}
                </div>
            </main>
        </div>
    );
}
