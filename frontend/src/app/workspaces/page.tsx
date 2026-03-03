"use client";

import { useState, FormEvent, useEffect } from "react";
import { useRouter } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import { Plus, Trash2, Layers, ArrowRight, ChevronRight, Sparkles, Target, Compass, LogOut } from "lucide-react";
import apiClient from "@/lib/api";
import AppSidebar from "@/components/AppSidebar";
import { useAuth } from "@/context/AuthContext";

interface Project { id: string; name: string; emoji: string; business_idea: string; cached_demand_score?: number; }
interface Workspace { id: string; name: string; emoji: string; description?: string; projects: Project[]; }

// ── Create Workspace Modal ───────────────────────────────────────────────────
function CreateWorkspaceModal({ onCreated }: { onCreated: (ws: Workspace) => void }) {
    const [open, setOpen] = useState(false);
    const [name, setName] = useState("");
    const [desc, setDesc] = useState("");
    const [emoji, setEmoji] = useState("🚀");
    const [loading, setLoading] = useState(false);
    const EMOJIS = ["🚀", "🧠", "💡", "🏆", "🌱", "⚡", "🎯", "🔥", "🌍", "💎"];

    const submit = async (e: FormEvent) => {
        e.preventDefault(); setLoading(true);
        try {
            const { data } = await apiClient.post<Workspace>("/api/v1/workspaces", { name, description: desc, emoji });
            data.projects = [];
            onCreated(data);
            setOpen(false); setName(""); setDesc("");
        } catch (err) {
            console.error(err);
        } finally { setLoading(false); }
    };

    return (
        <>
            <button onClick={() => setOpen(true)} className="btn-primary group">
                <Plus className="h-4 w-4 transition-transform group-hover:rotate-90" /> Launch New Workspace
            </button>
            <AnimatePresence>
                {open && (
                    <div className="fixed inset-0 z-[100] flex items-center justify-center p-6">
                        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} onClick={() => setOpen(false)} className="absolute inset-0 bg-black/80 backdrop-blur-md" />
                        <motion.div initial={{ scale: 0.9, opacity: 0, y: 20 }} animate={{ scale: 1, opacity: 1, y: 0 }} exit={{ scale: 0.9, opacity: 0, y: 20 }}
                            className="relative w-full max-w-lg glass-card p-10 shadow-2xl overflow-hidden">
                            <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-brand-500 to-indigo-500" />
                            <h2 className="text-3xl font-black text-white mb-2">Initiate Workspace</h2>
                            <p className="text-slate-500 mb-8 font-medium">Define a new context for your business execution loop.</p>

                            <form onSubmit={submit} className="space-y-8">
                                <div>
                                    <label className="label">Vector Representation</label>
                                    <div className="flex gap-2.5 flex-wrap">
                                        {EMOJIS.map(e => (
                                            <button key={e} type="button" onClick={() => setEmoji(e)}
                                                className={`text-2xl h-12 w-12 flex items-center justify-center rounded-2xl transition-all ${emoji === e ? "bg-brand-600 shadow-lg shadow-brand-600/40 scale-110" : "bg-white/5 hover:bg-white/10"}`}>
                                                {e}
                                            </button>
                                        ))}
                                    </div>
                                </div>
                                <div className="space-y-4">
                                    <div>
                                        <label className="label">Workspace Name</label>
                                        <input required value={name} onChange={e => setName(e.target.value)}
                                            placeholder="e.g. Next-Gen AI" className="input-field" />
                                    </div>
                                    <div>
                                        <label className="label">Strategic Focus</label>
                                        <input value={desc} onChange={e => setDesc(e.target.value)}
                                            placeholder="Short objective..." className="input-field" />
                                    </div>
                                </div>
                                <div className="flex gap-4 pt-4">
                                    <button type="button" onClick={() => setOpen(false)}
                                        className="btn-secondary flex-1">Abort</button>
                                    <button type="submit" disabled={loading}
                                        className="btn-primary flex-1">
                                        {loading ? "Initializing..." : "Launch Workspace"}
                                    </button>
                                </div>
                            </form>
                        </motion.div>
                    </div>
                )}
            </AnimatePresence>
        </>
    );
}

// ── Workspace Card ───────────────────────────────────────────────────────────
function WorkspaceCard({ ws, onDelete }: { ws: Workspace; onDelete: (id: string) => void }) {
    const router = useRouter();

    return (
        <motion.div
            layout
            initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
            className="group glass-card p-8 transition-all hover:bg-white/[0.04] hover:border-brand-500/30 cursor-pointer relative"
            onClick={() => router.push(`/workspaces/${ws.id}`)}
        >
            <div className="flex items-start justify-between mb-8">
                <div className="flex items-center gap-5">
                    <div className="flex h-16 w-16 items-center justify-center rounded-[1.5rem] bg-gradient-to-br from-brand-600/20 to-indigo-600/20 border border-brand-500/20 text-3xl group-hover:scale-110 group-hover:bg-brand-600/30 transition-all duration-500">
                        {ws.emoji}
                    </div>
                    <div>
                        <h3 className="text-xl font-black text-white group-hover:text-brand-400 transition-colors uppercase tracking-tight">{ws.name}</h3>
                        <p className="text-xs font-bold text-slate-500 mt-1 uppercase tracking-widest">{ws.projects.length} ACTIVE PROJECTS</p>
                    </div>
                </div>
                <button onClick={e => { e.stopPropagation(); onDelete(ws.id); }}
                    className="h-8 w-8 flex items-center justify-center rounded-xl text-slate-700 hover:bg-red-500/10 hover:text-red-400 transition-all opacity-0 group-hover:opacity-100">
                    <Trash2 className="h-4 w-4" />
                </button>
            </div>

            <div className="space-y-2 mb-10">
                {ws.projects.length > 0 ? ws.projects.slice(0, 3).map(p => (
                    <div key={p.id} onClick={e => { e.stopPropagation(); router.push(`/projects/${p.id}`); }}
                        className="flex items-center gap-3 rounded-[1rem] p-3 bg-white/[0.02] border border-white/[0.03] hover:bg-white/[0.1] hover:border-brand-500/20 transition-all group/proj">
                        <span className="text-lg">{p.emoji}</span>
                        <span className="text-xs font-bold text-slate-400 flex-1 truncate group-hover/proj:text-white transition-colors">{p.name}</span>
                        <ChevronRight className="h-3.5 w-3.5 text-slate-700 group-hover/proj:text-brand-400 transition-colors" />
                    </div>
                )) : (
                    <div className="py-8 text-center border-2 border-dashed border-white/5 rounded-2xl">
                        <p className="text-[10px] font-black uppercase tracking-[0.2em] text-slate-700">Awaiting Sub-projects</p>
                    </div>
                )}
            </div>

            <div className="flex items-center justify-between mt-auto pt-6 border-t border-white/[0.05]">
                <div className="flex -space-x-2">
                    {[1, 2, 3].map(i => (
                        <div key={i} className="h-6 w-6 rounded-full border-2 border-[#0d0d14] bg-slate-800 flex items-center justify-center text-[8px] font-bold">
                            {i}
                        </div>
                    ))}
                </div>
                <span className="flex items-center gap-2 text-[10px] font-black uppercase tracking-[0.2em] text-brand-400">
                    Enter Core <ArrowRight className="h-3 w-3" />
                </span>
            </div>
        </motion.div>
    );
}

// ── Page ─────────────────────────────────────────────────────────────────────
export default function WorkspacesPage() {
    const { user, logout } = useAuth();
    const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        apiClient.get<Workspace[]>("/api/v1/workspaces")
            .then(r => setWorkspaces(r.data))
            .finally(() => setLoading(false));
    }, []);

    const handleDelete = async (id: string) => {
        try {
            await apiClient.delete(`/api/v1/workspaces/${id}`);
            setWorkspaces(prev => prev.filter(w => w.id !== id));
        } catch (err) { console.error(err); }
    };

    return (
        <AppSidebar>
            <div className="mx-auto max-w-6xl px-8 py-20 pb-40">
                {/* Global Header */}
                <div className="flex items-center justify-between mb-24 animate-fade-in">
                    <div className="flex items-center gap-6">
                        <div className="h-16 w-16 glass-card rounded-3xl flex items-center justify-center border-brand-500/20 shadow-xl shadow-brand-500/10">
                            <Layers className="h-8 w-8 text-brand-500" />
                        </div>
                        <div>
                            <h1 className="text-4xl font-black tracking-tighter text-white uppercase">Operating Environments</h1>
                            <p className="text-slate-500 font-bold text-[10px] tracking-[0.3em] uppercase mt-1">Founders Portal / {user?.email?.split('@')[0]}</p>
                        </div>
                    </div>
                    <button onClick={logout} className="p-4 glass-card rounded-2xl hover:text-red-400 transition-colors">
                        <LogOut className="h-5 w-5" />
                    </button>
                </div>

                {/* Hero Feature Section */}
                <motion.div
                    initial={{ opacity: 0, scale: 0.95 }}
                    animate={{ opacity: 1, scale: 1 }}
                    className="relative mb-32 p-16 overflow-hidden glass-card shadow-3xl flex flex-col items-center text-center"
                >
                    <div className="absolute top-0 right-0 p-8">
                        <Target className="h-64 w-64 text-brand-500/5 rotate-12" />
                    </div>
                    <div className="relative z-10">
                        <div className="mb-6 flex items-center justify-center gap-2">
                            <Sparkles className="h-5 w-5 text-brand-400" />
                            <span className="text-xs font-black uppercase tracking-[0.4em] text-brand-400">Autonomous Ready</span>
                        </div>
                        <h2 className="text-5xl md:text-6xl font-black text-white tracking-tighter mb-8 leading-[1.05]">
                            Scale your vision <br />
                            <span className="gradient-brand">without friction.</span>
                        </h2>
                        <p className="text-lg text-slate-400 max-w-2xl mx-auto mb-12 font-medium leading-relaxed">
                            AI Growth OS has transitioned to a fully unlocked engine. Your workspaces are persistent neural endpoints for market intelligence and agentic execution.
                        </p>
                        <CreateWorkspaceModal onCreated={ws => setWorkspaces(prev => [ws, ...prev])} />
                    </div>
                </motion.div>

                {/* Grid Header */}
                <div className="flex items-end justify-between mb-12 px-2">
                    <div className="flex items-center gap-4">
                        <Compass className="h-6 w-6 text-brand-500" />
                        <h3 className="text-xl font-black text-white uppercase tracking-tight">Active Environments</h3>
                    </div>
                    <span className="text-[10px] font-black uppercase tracking-[0.2em] text-slate-700">{workspaces.length} ENDPOINTS DISCOVERED</span>
                </div>

                {/* Grid */}
                {loading ? (
                    <div className="grid gap-8 sm:grid-cols-2 lg:grid-cols-2">
                        {[...Array(2)].map((_, i) => (
                            <div key={i} className="h-96 rounded-[2rem] glass-card animate-pulse" />
                        ))}
                    </div>
                ) : workspaces.length === 0 ? (
                    <div className="flex flex-col items-center justify-center py-40 glass-card border-dashed">
                        <div className="h-20 w-20 glass-card rounded-full flex items-center justify-center border-white/5 mb-8">
                            <Plus className="h-8 w-8 text-slate-400" />
                        </div>
                        <h3 className="text-2xl font-black text-white mb-4">Awaiting Context</h3>
                        <p className="text-slate-500 max-w-sm mb-10 font-bold text-xs uppercase tracking-widest leading-loose">Launch your first workspace to begin the autonomous growth loop.</p>
                        <CreateWorkspaceModal onCreated={ws => setWorkspaces([ws])} />
                    </div>
                ) : (
                    <div className="grid gap-8 sm:grid-cols-2 lg:grid-cols-2">
                        {workspaces.map(ws => (
                            <WorkspaceCard key={ws.id} ws={ws} onDelete={handleDelete} />
                        ))}
                    </div>
                )}

                {/* Global Footer Meta */}
                <div className="mt-40 text-center py-12 border-t border-white/[0.05]">
                    <p className="text-[10px] font-black uppercase tracking-[0.4em] text-slate-700">AI Growth OS / Alpha Build v0.5.0</p>
                </div>
            </div>
        </AppSidebar>
    );
}
