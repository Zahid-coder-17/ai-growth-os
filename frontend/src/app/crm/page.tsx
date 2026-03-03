"use client";

import { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { motion, AnimatePresence } from "framer-motion";
import {
    Users, Plus, Search, Flame, Thermometer, Snowflake,
    CheckCircle2, X, TrendingUp, RefreshCw, Filter, Target,
    Zap, Link as LinkIcon, BarChart3, Binary, ArrowRight
} from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import {
    listLeads, createLead, getLeadAnalytics, updateLead,
    Lead, LeadAnalytics, LeadCreatePayload
} from "@/lib/api";
import Navbar from "@/components/Navbar";

const STATUS_CONFIG: Record<string, { label: string; color: string; icon: React.ElementType; bg: string }> = {
    cold: { label: "Cold Signal", color: "text-slate-400", icon: Snowflake, bg: "bg-slate-700/10 border-slate-700/20" },
    warm: { label: "Warm Vector", color: "text-amber-400", icon: Thermometer, bg: "bg-amber-900/10 border-amber-900/20" },
    hot: { label: "Hot Lead", color: "text-red-400", icon: Flame, bg: "bg-red-900/10 border-red-900/20" },
    converted: { label: "Transmuted", color: "text-emerald-400", icon: CheckCircle2, bg: "bg-emerald-900/10 border-emerald-900/20" },
    lost: { label: "Deflected", color: "text-slate-600", icon: X, bg: "bg-slate-800/20 border-slate-800/20" },
};

function StatusBadge({ status }: { status: string }) {
    const cfg = STATUS_CONFIG[status] || STATUS_CONFIG.cold;
    const Icon = cfg.icon;
    return (
        <span className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[9px] font-black uppercase tracking-widest ${cfg.bg} ${cfg.color}`}>
            <Icon className="h-3 w-3" />
            {cfg.label}
        </span>
    );
}

function ScoreFill({ value, color = "bg-brand-600" }: { value: number; color?: string }) {
    return (
        <div className="flex items-center gap-3">
            <div className="flex-1 h-1 rounded-full bg-white/[0.05]">
                <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${Math.min(value, 100)}%` }}
                    className={`h-full rounded-full ${color} shadow-[0_0_8px_currentColor]`}
                />
            </div>
            <span className="text-[10px] font-black text-white tabular-nums">{value.toFixed(0)}%</span>
        </div>
    );
}

function AddLeadModal({ onClose, onAdd }: { onClose: () => void; onAdd: (lead: Lead) => void }) {
    const [form, setForm] = useState<LeadCreatePayload>({
        name: "", email: "", company: "", segment: "", source: "", notes: "", llm_intent_score: 50
    });
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true); setError("");
        try {
            const res = await createLead(form);
            onAdd(res.data);
            onClose();
        } catch (err: any) {
            setError(err?.response?.data?.detail || "Failed to initialize lead context.");
        } finally { setLoading(false); }
    };

    return (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-8 bg-black/80 backdrop-blur-xl">
            <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                className="w-full max-w-xl glass-card p-10 relative overflow-hidden"
            >
                <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-brand-600 to-indigo-600" />

                <div className="mb-8 flex items-center justify-between">
                    <h2 className="text-xl font-black text-white uppercase tracking-tight flex items-center gap-3">
                        <Plus className="h-5 w-5 text-brand-400" />
                        Capture New Identity
                    </h2>
                    <button onClick={onClose} className="h-10 w-10 flex items-center justify-center rounded-xl bg-white/5 text-slate-500 hover:text-white transition-all"><X className="h-5 w-5" /></button>
                </div>

                <form onSubmit={handleSubmit} className="space-y-8">
                    <div className="grid grid-cols-2 gap-6">
                        <div className="space-y-2">
                            <label className="label">Operator Name</label>
                            <input required className="input-field h-12" placeholder="Entity name"
                                value={form.name} onChange={e => setForm(f => ({ ...f, name: e.target.value }))} />
                        </div>
                        <div className="space-y-2">
                            <label className="label">Endpoint (Email)</label>
                            <input required type="email" className="input-field h-12" placeholder="name@domain.com"
                                value={form.email} onChange={e => setForm(f => ({ ...f, email: e.target.value }))} />
                        </div>
                    </div>
                    <div className="grid grid-cols-2 gap-6">
                        <div className="space-y-2">
                            <label className="label">Organization</label>
                            <input className="input-field h-12" placeholder="Entity Group"
                                value={form.company} onChange={e => setForm(f => ({ ...f, company: e.target.value }))} />
                        </div>
                        <div className="space-y-2">
                            <label className="label">Market Segment</label>
                            <input className="input-field h-12" placeholder="Sector"
                                value={form.segment} onChange={e => setForm(f => ({ ...f, segment: e.target.value }))} />
                        </div>
                    </div>

                    <div className="space-y-4">
                        <label className="label flex justify-between">
                            Intelligence Score
                            <span className="text-brand-400">{form.llm_intent_score}%</span>
                        </label>
                        <input type="range" min="0" max="100" step="5" className="w-full accent-brand-600 bg-white/5"
                            value={form.llm_intent_score}
                            onChange={e => setForm(f => ({ ...f, llm_intent_score: Number(e.target.value) }))} />
                        <div className="flex justify-between text-[9px] font-black text-slate-700 uppercase tracking-widest px-1">
                            <span>FRIGID</span><span>TEMPERATE</span><span>INCINERATING</span>
                        </div>
                    </div>

                    {error && <p className="text-xs font-bold text-red-400 uppercase tracking-widest bg-red-500/10 p-4 rounded-xl border border-red-500/20 text-center">{error}</p>}

                    <button type="submit" disabled={loading} className="btn-primary w-full h-14 text-sm font-black uppercase tracking-[0.2em] shadow-2xl shadow-brand-600/20">
                        {loading ? <RefreshCw className="h-5 w-5 animate-spin" /> : <div className="flex items-center gap-3">INITIALIZE LEAD <ArrowRight className="h-4 w-4" /></div>}
                    </button>
                </form>
            </motion.div>
        </div>
    );
}

function LeadCard({ lead, onUpdate }: { lead: Lead; onUpdate: (id: string) => void }) {
    const [updating, setUpdating] = useState(false);

    const markReplied = async () => {
        setUpdating(true);
        try {
            await updateLead(lead.id, { reply_received: true } as any);
            onUpdate(lead.id);
        } finally { setUpdating(false); }
    };

    const isHot = lead.conversion_probability >= 75;

    return (
        <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className={`glass-card-interactive p-6 group ${isHot ? "border-red-500/30 bg-red-500/[0.02]" : ""}`}
        >
            <div className="flex items-start gap-6">
                <div className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl text-lg font-black text-white shadow-2xl
                    ${isHot ? "bg-gradient-to-br from-red-600 to-orange-600" : "bg-gradient-to-br from-brand-600 to-indigo-600 shadow-brand-600/20"}`}>
                    {lead.name[0]?.toUpperCase()}
                </div>
                <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between mb-2">
                        <div className="flex items-center gap-4">
                            <p className="text-sm font-black text-white uppercase tracking-tight group-hover:text-brand-400 transition-colors">{lead.name}</p>
                            <StatusBadge status={lead.status} />
                        </div>
                        {isHot && (
                            <div className="flex items-center gap-2 rounded-lg bg-red-500 px-2 py-1 shadow-[0_0_15px_rgba(239,68,68,0.4)]">
                                <Flame className="h-3 w-3 text-white" />
                                <span className="text-[9px] font-black text-white">CRITICAL PRIORITY</span>
                            </div>
                        )}
                    </div>

                    <div className="flex items-center gap-3 text-[10px] font-black uppercase tracking-widest text-slate-500 mb-6">
                        <span className="text-slate-200">{lead.email}</span>
                        {lead.company && (
                            <>
                                <div className="h-1 w-1 rounded-full bg-slate-800" />
                                <span>{lead.company}</span>
                            </>
                        )}
                    </div>

                    <div className="grid md:grid-cols-2 gap-10">
                        <div className="space-y-2">
                            <p className="text-[9px] font-black text-slate-700 uppercase tracking-[0.2em] flex items-center gap-2">
                                <Target className="h-3 w-3" /> INTENT VECTOR
                            </p>
                            <ScoreFill value={lead.interest_score} color="bg-brand-500" />
                        </div>
                        <div className="space-y-2">
                            <p className="text-[9px] font-black text-slate-700 uppercase tracking-[0.2em] flex items-center gap-2">
                                <Zap className="h-3 w-3" /> CONVERSION PROBABILITY
                            </p>
                            <ScoreFill
                                value={lead.conversion_probability}
                                color={isHot ? "bg-red-500" : lead.conversion_probability >= 45 ? "bg-amber-500" : "bg-slate-700"}
                            />
                        </div>
                    </div>

                    <div className="mt-6 pt-6 border-t border-white/[0.03] flex items-center justify-between">
                        <div className="flex gap-3">
                            {lead.segment && <span className="rounded-lg bg-white/5 border border-white/5 px-2.5 py-1 text-[9px] font-black text-slate-400 uppercase tracking-widest">{lead.segment}</span>}
                            {lead.source && <span className="rounded-lg bg-brand-600/10 border border-brand-500/10 px-2.5 py-1 text-[9px] font-black text-brand-400 uppercase tracking-widest">{lead.source.replace(/_/g, " ")}</span>}
                        </div>
                        <div className="flex items-center gap-6 text-[9px] font-black uppercase tracking-widest text-slate-600">
                            <div className="flex items-center gap-2"><div className="h-1 w-1 rounded-full bg-slate-700" /> {lead.emails_sent} TRANSMISSIONS</div>
                            <div className="flex items-center gap-2"><div className="h-1 w-1 rounded-full bg-slate-700" /> {lead.replies_received} FEEDBACKS</div>
                        </div>
                    </div>
                </div>
                <button onClick={markReplied} disabled={updating}
                    className="shrink-0 h-10 w-10 flex items-center justify-center rounded-xl border border-white/5 bg-white/5 text-slate-600 hover:text-emerald-400 hover:border-emerald-500/20 hover:bg-emerald-500/10 transition-all">
                    {updating ? <RefreshCw className="h-4 w-4 animate-spin" /> : <TrendingUp className="h-4 w-4" />}
                </button>
            </div>
        </motion.div>
    );
}

export default function LeadCRMPage() {
    const { user, isLoading: authLoading } = useAuth();
    const router = useRouter();

    const [leads, setLeads] = useState<Lead[]>([]);
    const [analytics, setAnalytics] = useState<LeadAnalytics | null>(null);
    const [loading, setLoading] = useState(true);
    const [showAdd, setShowAdd] = useState(false);
    const [search, setSearch] = useState("");
    const [statusFilter, setStatusFilter] = useState("");

    useEffect(() => {
        if (!authLoading && !user) router.push("/login");
    }, [user, authLoading, router]);

    const fetchData = useCallback(async () => {
        if (!user) return;
        setLoading(true);
        try {
            const [leadsRes, analyticsRes] = await Promise.all([
                listLeads({ status: statusFilter || undefined }),
                getLeadAnalytics(),
            ]);
            setLeads(leadsRes.data);
            setAnalytics(analyticsRes.data);
        } catch (e) { console.error(e); }
        finally { setLoading(false); }
    }, [user, statusFilter]);

    useEffect(() => { fetchData(); }, [fetchData]);

    const filtered = leads.filter(l =>
        l.name.toLowerCase().includes(search.toLowerCase()) ||
        l.email.toLowerCase().includes(search.toLowerCase()) ||
        (l.company || "").toLowerCase().includes(search.toLowerCase())
    );

    if (authLoading) return null;

    return (
        <div className="min-h-screen bg-surface-main pb-40">
            <Navbar />

            <AnimatePresence>
                {showAdd && <AddLeadModal onClose={() => setShowAdd(false)} onAdd={(lead) => { setLeads(p => [lead, ...p]); fetchData(); }} />}
            </AnimatePresence>

            <main className="mx-auto max-w-6xl px-8 pt-32">
                <div className="mb-16 flex flex-col md:flex-row md:items-end justify-between gap-10">
                    <div>
                        <div className="mb-4 inline-flex items-center gap-3 rounded-full border border-brand-500/20 bg-brand-600/10 px-4 py-1.5 shadow-lg shadow-brand-600/5">
                            <div className="h-1.5 w-1.5 rounded-full bg-brand-400 animate-pulse" />
                            <span className="text-[10px] font-black uppercase tracking-[0.3em] text-brand-400">Neural Nexus CRM</span>
                        </div>
                        <h1 className="text-4xl md:text-5xl font-black text-white uppercase tracking-tighter">Lead <span className="gradient-brand">Pipeline</span></h1>
                        <p className="mt-4 text-xs font-bold text-slate-500 uppercase tracking-widest leading-loose">Matrix analysis and conversion management of identified entities.</p>
                    </div>
                    <div className="flex items-center gap-4">
                        <Link href="/agents/leads" className="h-12 px-6 flex items-center gap-3 rounded-xl border border-white/5 bg-white/5 text-[10px] font-black text-slate-500 uppercase tracking-widest hover:text-white hover:bg-white/10 transition-all">
                            <Target className="h-4 w-4" /> Discover New Signals
                        </Link>
                        <button onClick={() => setShowAdd(true)} className="btn-primary h-12 px-8 text-[10px] font-black uppercase tracking-[0.2em] shadow-xl shadow-brand-600/20">
                            <Plus className="h-4 w-4" /> Capture Lead
                        </button>
                    </div>
                </div>

                {analytics && (
                    <div className="mb-12 grid grid-cols-2 lg:grid-cols-4 gap-4">
                        {[
                            { label: "Active Nodes", value: String(analytics.total_leads), color: "text-white", icon: Users },
                            { label: "High Thermal %", value: `${analytics.hot_pct.toFixed(1)}%`, color: "text-red-400", icon: Flame },
                            { label: "Global Intensity", value: analytics.avg_interest_score.toFixed(1), color: "text-brand-400", icon: Zap },
                            { label: "Synthesis Rate", value: `${analytics.avg_conversion_probability.toFixed(1)}%`, color: "text-emerald-400", icon: BarChart3 },
                        ].map(m => (
                            <div key={m.label} className="glass-card p-6 flex items-center gap-5 relative overflow-hidden group">
                                <div className="h-10 w-10 shrink-0 flex items-center justify-center rounded-xl bg-white/[0.03] text-slate-600 group-hover:text-white transition-colors">
                                    <m.icon className="h-5 w-5" />
                                </div>
                                <div>
                                    <p className="text-[10px] font-black text-slate-600 uppercase tracking-widest mb-1">{m.label}</p>
                                    <p className={`text-2xl font-black tracking-tighter ${m.color}`}>{m.value}</p>
                                </div>
                            </div>
                        ))}
                    </div>
                )}

                <div className="mb-10 flex flex-col md:flex-row gap-4">
                    <div className="relative flex-1 group">
                        <div className="absolute inset-y-0 left-4 flex items-center text-slate-600 group-focus-within:text-brand-400 transition-colors">
                            <Search className="h-4 w-4" />
                        </div>
                        <input className="input-field w-full pl-12 h-14 text-sm font-bold placeholder:font-black placeholder:uppercase placeholder:tracking-widest" placeholder="Filter identities..."
                            value={search} onChange={e => setSearch(e.target.value)} />
                    </div>
                    <div className="flex gap-4">
                        <div className="relative">
                            <div className="absolute inset-y-0 left-4 flex items-center text-slate-600">
                                <Filter className="h-4 w-4" />
                            </div>
                            <select className="input-field h-14 pl-12 pr-10 min-w-[200px] text-[10px] font-black uppercase tracking-widest appearance-none" value={statusFilter} onChange={e => setStatusFilter(e.target.value)}>
                                <option value="">Global Pipeline</option>
                                <option value="cold">Thermal: Cold</option>
                                <option value="warm">Thermal: Warm</option>
                                <option value="hot">Thermal: Hot</option>
                                <option value="converted">Finalized Transmutation</option>
                            </select>
                        </div>
                        <button onClick={fetchData} className="h-14 w-14 flex items-center justify-center rounded-2xl border border-white/5 bg-white/5 text-slate-500 hover:text-white hover:bg-white/10 transition-all">
                            <RefreshCw className={`h-5 w-5 ${loading ? 'animate-spin text-brand-400' : ''}`} />
                        </button>
                    </div>
                </div>

                {loading && !leads.length ? (
                    <div className="py-40 flex flex-col items-center justify-center gap-6 text-slate-700">
                        <motion.div animate={{ rotate: 360 }} transition={{ duration: 2, repeat: Infinity, ease: "linear" }}>
                            <Binary className="h-12 w-12" />
                        </motion.div>
                        <p className="text-[10px] font-black uppercase tracking-[0.5em]">Synchronizing Nexus Data...</p>
                    </div>
                ) : filtered.length === 0 ? (
                    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="glass-card py-32 flex flex-col items-center text-center">
                        <div className="h-20 w-20 rounded-full bg-white/[0.02] border border-dashed border-white/10 flex items-center justify-center mb-10">
                            <Users className="h-10 w-10 text-slate-800" />
                        </div>
                        <h3 className="text-xl font-black text-white uppercase tracking-tight mb-2">Zero Active Nodes</h3>
                        <p className="text-[10px] font-bold text-slate-600 uppercase tracking-widest mb-10">The lead pipeline is currently dormant.</p>
                        <button onClick={() => setShowAdd(true)} className="btn-secondary px-8 h-12 text-[10px] font-black uppercase tracking-[0.2em]">
                            <Plus className="h-4 w-4" /> Initialize First Identity
                        </button>
                    </motion.div>
                ) : (
                    <div className="grid gap-4">
                        {filtered.map(lead => (
                            <LeadCard key={lead.id} lead={lead} onUpdate={() => fetchData()} />
                        ))}
                    </div>
                )}
            </main>
        </div>
    );
}
