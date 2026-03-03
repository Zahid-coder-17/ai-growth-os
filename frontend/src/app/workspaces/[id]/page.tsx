"use client";

import { useState, useEffect, FormEvent } from "react";
import { useParams, useRouter } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import { Plus, ChevronRight, MessageSquare, BarChart2, Target, Zap, Binary, Orbit, Cpu, RefreshCw, X } from "lucide-react";
import apiClient from "@/lib/api";
import AppSidebar from "@/components/AppSidebar";

interface Project { id: string; name: string; emoji: string; business_idea: string; target_audience?: string; niche?: string; pricing?: string; revenue_goal?: number; cached_demand_score?: number; cached_revenue_forecast?: number; }
interface Workspace { id: string; name: string; emoji: string; description?: string; projects: Project[]; }

const EMOJIS = ["💡", "🎯", "📱", "🛒", "🏥", "📚", "🌿", "🤖", "🎮", "🏢", "🔧", "✈️", "🎵", "🌐", "💰"];

function scoreColor(n?: number) {
    if (!n) return "text-slate-600";
    return n >= 70 ? "text-emerald-400" : n >= 40 ? "text-amber-400" : "text-red-400";
}

function CreateProjectModal({ workspaceId, onCreated }: { workspaceId: string; onCreated: (p: Project) => void }) {
    const router = useRouter();
    const [open, setOpen] = useState(false);
    const [form, setForm] = useState({ name: "", business_idea: "", target_audience: "", niche: "", pricing: "", revenue_goal: "", emoji: "💡" });
    const [error, setError] = useState<string | null>(null);
    const [loading, setLoading] = useState(false);
    const set = (k: string, v: string) => setForm(f => ({ ...f, [k]: v }));

    const submit = async (e: FormEvent) => {
        e.preventDefault(); setLoading(true); setError(null);
        try {
            const { data } = await apiClient.post<Project>(`/api/v1/workspaces/${workspaceId}/projects`, {
                ...form,
                revenue_goal: form.revenue_goal ? parseFloat(form.revenue_goal) : undefined,
            });
            onCreated(data);
            setOpen(false);
            router.push(`/projects/${data.id}`);
        } catch (err: any) {
            setError(err.response?.data?.detail || "Failed to initialize project context.");
        } finally { setLoading(false); }
    };

    return (
        <>
            <button onClick={() => setOpen(true)}
                className="btn-primary h-12 px-6 text-[10px] font-black uppercase tracking-[0.2em] shadow-xl shadow-brand-600/20">
                <Plus className="h-4 w-4" /> New Deployment
            </button>
            <AnimatePresence>
                {open && (
                    <div className="fixed inset-0 z-[100] flex items-center justify-center p-8 bg-black/80 backdrop-blur-xl">
                        <motion.div initial={{ scale: 0.95, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} exit={{ scale: 0.95, opacity: 0 }}
                            className="w-full max-w-2xl glass-card p-10 relative overflow-hidden max-h-[90vh] overflow-y-auto scrollbar-none">
                            <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-brand-600 to-indigo-600" />

                            <div className="flex items-center justify-between mb-8">
                                <div>
                                    <h2 className="text-xl font-black text-white uppercase tracking-tight flex items-center gap-3">
                                        <Binary className="h-5 w-5 text-brand-400" />
                                        Initialize Mission Context
                                    </h2>
                                    <p className="text-[9px] font-black text-slate-500 uppercase tracking-widest mt-2 px-1">Neural agents will index this primary thesis</p>
                                </div>
                                <button onClick={() => setOpen(false)} className="h-10 w-10 flex items-center justify-center rounded-xl bg-white/5 text-slate-500 hover:text-white"><X className="h-5 w-5" /></button>
                            </div>

                            {error && (
                                <div className="mb-8 p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-[10px] font-black text-red-400 uppercase tracking-widest text-center">
                                    {error}
                                </div>
                            )}

                            <form onSubmit={submit} className="space-y-10">
                                <div className="space-y-4">
                                    <label className="text-[10px] font-black text-slate-600 uppercase tracking-widest px-1">Context Identifier (Emoji)</label>
                                    <div className="flex gap-3 flex-wrap bg-white/5 p-4 rounded-2xl border border-white/5">
                                        {EMOJIS.map(e => (
                                            <button key={e} type="button" onClick={() => set("emoji", e)}
                                                className={`text-2xl h-12 w-12 flex items-center justify-center rounded-xl transition-all ${form.emoji === e ? "bg-brand-600 shadow-lg shadow-brand-600/40 scale-110" : "hover:bg-white/10"}`}>{e}</button>
                                        ))}
                                    </div>
                                </div>

                                <div className="grid md:grid-cols-2 gap-8">
                                    <div className="space-y-3">
                                        <label className="label">Project Title</label>
                                        <input required value={form.name} onChange={e => set("name", e.target.value)} placeholder="e.g. Project Nebula" className="input-field h-12" />
                                    </div>
                                    <div className="space-y-3">
                                        <label className="label">Target Marketplace</label>
                                        <input value={form.target_audience} onChange={e => set("target_audience", e.target.value)} placeholder="Global SaaS" className="input-field h-12" />
                                    </div>
                                </div>

                                <div className="space-y-3">
                                    <label className="label">Mission Thesis (Business Idea)</label>
                                    <textarea required rows={3} value={form.business_idea} onChange={e => set("business_idea", e.target.value)}
                                        placeholder="Articulate the core value proposition..." className="input-field py-4 resize-none leading-relaxed" />
                                </div>

                                <div className="grid md:grid-cols-2 gap-8">
                                    <div className="space-y-3">
                                        <label className="label">Revenue Vector ($/mo)</label>
                                        <input type="number" value={form.revenue_goal} onChange={e => set("revenue_goal", e.target.value)} placeholder="50000" className="input-field h-12" />
                                    </div>
                                    <div className="space-y-3">
                                        <label className="label">Market Niche</label>
                                        <input value={form.niche} onChange={e => set("niche", e.target.value)} placeholder="AI Infrastructure" className="input-field h-12" />
                                    </div>
                                </div>

                                <div className="flex gap-4 pt-6">
                                    <button type="button" onClick={() => setOpen(false)}
                                        className="flex-1 h-14 rounded-2xl border border-white/10 text-[10px] font-black text-slate-500 hover:text-white uppercase tracking-widest transition-all">Cancel</button>
                                    <button type="submit" disabled={loading}
                                        className="flex-[2] btn-primary h-14 text-[10px] font-black uppercase tracking-[0.2em] shadow-2xl shadow-brand-600/20">
                                        {loading ? <RefreshCw className="h-5 w-5 animate-spin" /> : "Deploy Mission Context"}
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

function ProjectCard({ project, index }: { project: Project; index: number }) {
    const router = useRouter();
    return (
        <motion.div
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.08 }}
            onClick={() => router.push(`/projects/${project.id}`)}
            className="group glass-card-interactive p-8 flex flex-col relative overflow-hidden"
        >
            <div className="absolute top-0 right-0 p-8 opacity-5 group-hover:scale-110 transition-transform">
                <Target className="h-20 w-20" />
            </div>

            <div className="flex items-start gap-4 mb-8">
                <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-white/[0.04] border border-white/10 text-2xl group-hover:bg-brand-600 group-hover:border-brand-500 group-hover:text-white transition-all shadow-xl">
                    {project.emoji}
                </div>
                <div className="flex-1 min-w-0">
                    <h3 className="text-sm font-black text-white uppercase tracking-tight truncate group-hover:text-brand-400 transition-colors">{project.name}</h3>
                    <p className="text-[10px] font-medium text-slate-600 uppercase tracking-widest mt-1">Project Status: Active</p>
                </div>
            </div>

            <p className="text-xs font-medium text-slate-500 leading-loose line-clamp-2 mb-8 flex-1 italic group-hover:text-slate-300 transition-colors">
                "{project.business_idea}"
            </p>

            <div className="space-y-4">
                <div className="flex flex-wrap gap-4">
                    {project.cached_demand_score != null && (
                        <div className="flex items-center gap-2">
                            <div className={`h-1.5 w-1.5 rounded-full ${project.cached_demand_score >= 70 ? 'bg-emerald-500 shadow-[0_0_8px_rgba(16,185,129,0.5)]' : 'bg-amber-500'}`} />
                            <span className="text-[9px] font-black text-white uppercase tracking-widest">{project.cached_demand_score.toFixed(1)} SIGNAL</span>
                        </div>
                    )}
                    {project.cached_revenue_forecast != null && (
                        <div className="flex items-center gap-2">
                            <Zap className="h-3 w-3 text-brand-400" />
                            <span className="text-[9px] font-black text-brand-400 uppercase tracking-widest">${(project.cached_revenue_forecast / 1000).toFixed(1)}K RUN-RATE</span>
                        </div>
                    )}
                </div>

                <div className="pt-6 border-t border-white/[0.03] flex items-center justify-between">
                    <div className="flex gap-2">
                        {project.niche && <span className="text-[8px] font-black uppercase tracking-[0.2em] text-slate-700 bg-white/5 px-2 py-0.5 rounded-lg border border-white/5">{project.niche}</span>}
                    </div>
                    <div className="flex items-center gap-2 text-[9px] font-black text-brand-400 uppercase tracking-[0.3em] opacity-0 group-hover:opacity-100 transition-all translate-x-2 group-hover:translate-x-0">
                        OPEN MISSION <ChevronRight className="h-3 w-3" />
                    </div>
                </div>
            </div>
        </motion.div>
    );
}

export default function WorkspaceDetailPage() {
    const { id } = useParams<{ id: string }>();
    const [ws, setWs] = useState<Workspace | null>(null);
    const [loading, setLoading] = useState(true);

    const load = async () => {
        setLoading(true);
        try { const { data } = await apiClient.get<Workspace>(`/api/v1/workspaces/${id}`); setWs(data); }
        finally { setLoading(false); }
    };
    useEffect(() => { if (id) load(); }, [id]);

    return (
        <AppSidebar>
            <div className="h-full overflow-y-auto bg-surface-main pb-40">
                <div className="mx-auto max-w-6xl px-8 pt-20">
                    {loading ? (
                        <div className="py-40 flex flex-col items-center justify-center gap-6 text-slate-700">
                            <motion.div animate={{ rotate: 360 }} transition={{ duration: 2, repeat: Infinity, ease: "linear" }}>
                                <RefreshCw className="h-10 w-10 text-brand-600/30" />
                            </motion.div>
                            <p className="text-[9px] font-black uppercase tracking-[0.6em]">Indexing Nexus Node...</p>
                        </div>
                    ) : ws ? (
                        <>
                            <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }}
                                className="flex flex-col md:flex-row md:items-end justify-between mb-20 gap-10">
                                <div>
                                    <div className="mb-4 inline-flex items-center gap-3 rounded-full border border-brand-500/20 bg-brand-600/10 px-4 py-1.5">
                                        <Orbit className="h-3.5 w-3.5 text-brand-400" />
                                        <span className="text-[10px] font-black uppercase tracking-[0.4em] text-brand-400">Context Workspace</span>
                                    </div>
                                    <div className="flex items-center gap-4">
                                        <span className="text-4xl filter drop-shadow-[0_0_15px_rgba(255,255,255,0.2)]">{ws.emoji}</span>
                                        <h1 className="text-4xl font-black text-white uppercase tracking-tighter">{ws.name}</h1>
                                    </div>
                                    <p className="mt-4 text-xs font-bold text-slate-500 uppercase tracking-widest leading-loose max-w-xl">{ws.description || "Active context node for coordinated agent operations."}</p>
                                </div>
                                <CreateProjectModal workspaceId={ws.id} onCreated={p => setWs(prev => prev ? { ...prev, projects: [p, ...prev.projects] } : prev)} />
                            </motion.div>

                            {ws.projects.length === 0 ? (
                                <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}
                                    className="glass-card py-32 flex flex-col items-center text-center">
                                    <div className="h-24 w-24 rounded-full bg-white/[0.02] border border-dashed border-white/10 flex items-center justify-center mb-10 text-5xl">
                                        {ws.emoji}
                                    </div>
                                    <h2 className="text-2xl font-black text-white uppercase tracking-tight mb-4">No Active Deployments</h2>
                                    <p className="text-[10px] font-bold text-slate-600 uppercase tracking-[0.2em] mb-12 max-w-sm leading-loose">Initialize a project context to enable autonomous multi-agent missions within this workspace.</p>
                                    <CreateProjectModal workspaceId={ws.id} onCreated={p => setWs(prev => prev ? { ...prev, projects: [p, ...prev.projects] } : prev)} />
                                </motion.div>
                            ) : (
                                <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-2">
                                    {ws.projects.map((p, i) => <ProjectCard key={p.id} project={p} index={i} />)}
                                </div>
                            )}
                        </>
                    ) : (
                        <div className="py-40 text-center">
                            <h1 className="text-xl font-black text-red-400 uppercase tracking-widest">Protocol Null: Workspace Not Found</h1>
                        </div>
                    )}
                </div>
            </div>
        </AppSidebar>
    );
}
