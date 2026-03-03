"use client";

import { useState, useEffect, FormEvent } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
    Target, Zap, Play, Pause, CheckCircle, XCircle, Clock,
    TrendingUp, AlertTriangle, Activity, RefreshCw, Plus,
    ArrowRight, ChevronRight, BarChart3, Binary, Cpu, ShieldCheck, FileText
} from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import Navbar from "@/components/Navbar";
import apiClient from "@/lib/api";
import GrowthIntelligenceDashboard from "@/components/GrowthIntelligenceDashboard";

// ─── Types ────────────────────────────────────────────────────────────────────

interface GrowthGoal {
    id: string; idea: string; target_revenue: number; status: string;
    demand_score: number | null; revenue_forecast: number | null;
    cycles_today: number; created_at: string;
}
interface GrowthTask {
    id: string; task_type: string; status: string; priority: number;
    payload: any; result: any; created_at: string;
}
interface AgentEvent {
    id: string; agent_name: string; event_type: string;
    payload: any; created_at: string;
}
interface Dashboard {
    goal: GrowthGoal;
    pending_tasks: GrowthTask[];
    awaiting_review: GrowthTask[];
    recent_events: AgentEvent[];
    agent_states: Record<string, any>;
    lifecycle_stats?: any;
    latest_failure?: any;
    tick_result: any;
}

// ─── Helpers ──────────────────────────────────────────────────────────────────

const TASK_LABELS: Record<string, string> = {
    validate_idea: "Market Validation",
    generate_leads: "Lead Sourcing",
    run_forecast: "Revenue Prediction",
    generate_outreach: "Outreach Composition",
    suggest_refinement: "Strategy Pivot",
    detect_bottleneck: "Anomaly Detection",
};

const EVENT_ICONS: Record<string, string> = {
    GOAL_STARTED: "🚀", HIGH_DEMAND_DETECTED: "🔥", LOW_DEMAND_DETECTED: "⚠️",
    ICP_GENERATED: "👥", FORECAST_COMPUTED: "📊", OUTREACH_DRAFTED: "✉️",
    BOTTLENECK_DETECTED: "🚧", REFINEMENT_SUGGESTED: "💡",
    TASK_COMPLETED: "✅", TASK_FAILED: "❌",
};

function statusColor(s: string) {
    return s === "active" ? "text-emerald-400" : s === "paused" ? "text-amber-400" : "text-slate-500";
}
function fmt(n: number | null, prefix = "$") {
    if (n === null || n === undefined) return "—";
    return prefix + n.toLocaleString("en-US", { maximumFractionDigits: 0 });
}
function relTime(iso: string) {
    const d = new Date(iso); const now = Date.now();
    const diff = Math.floor((now - d.getTime()) / 1000);
    if (diff < 60) return `${diff}s ago`;
    if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
    if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
    return `${Math.floor(diff / 86400)}d ago`;
}

// ─── Create Goal Modal ────────────────────────────────────────────────────────

function CreateGoalModal({ onCreated }: { onCreated: (id: string) => void }) {
    const [open, setOpen] = useState(false);
    const [idea, setIdea] = useState("");
    const [revenue, setRevenue] = useState("10000");
    const [loading, setLoading] = useState(false);

    const submit = async (e: FormEvent) => {
        e.preventDefault(); setLoading(true);
        try {
            const { data } = await apiClient.post("/api/v1/goals/start", {
                idea: idea.trim(), target_revenue: parseFloat(revenue),
            });
            setOpen(false); setIdea(""); setRevenue("10000");
            onCreated(data.goal_id);
        } catch (err) { console.error(err); }
        finally { setLoading(false); }
    };

    return (
        <>
            <button onClick={() => setOpen(true)} className="btn-primary group">
                <Plus className="h-4 w-4 transition-transform group-hover:rotate-90" /> New Goal Context
            </button>
            <AnimatePresence>
                {open && (
                    <div className="fixed inset-0 z-[100] flex items-center justify-center p-6">
                        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} onClick={() => setOpen(false)} className="absolute inset-0 bg-black/80 backdrop-blur-md" />
                        <motion.div initial={{ scale: 0.9, opacity: 0, y: 20 }} animate={{ scale: 1, opacity: 1, y: 0 }} exit={{ scale: 0.9, opacity: 0, y: 20 }}
                            className="relative w-full max-w-lg glass-card p-10 shadow-2xl">
                            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-brand-600/20 border border-brand-500/20 mb-6 text-brand-400">
                                <Target className="h-6 w-6" />
                            </div>
                            <h2 className="text-3xl font-black text-white mb-2">Initiate Growth Loop</h2>
                            <p className="text-slate-500 mb-8 font-medium italic">Define the target outcome for the autonomous agents.</p>

                            <form onSubmit={submit} className="space-y-6">
                                <div>
                                    <label className="label">Core Business Thesis</label>
                                    <textarea required rows={3} value={idea} onChange={e => setIdea(e.target.value)}
                                        placeholder="Enter the primary objective..."
                                        className="input-field resize-none py-4" />
                                </div>
                                <div>
                                    <label className="label">Monthly Revenue Target (USD)</label>
                                    <div className="relative">
                                        <span className="absolute left-5 top-1/2 -translate-y-1/2 text-slate-500 font-bold">$</span>
                                        <input required type="number" min="1" value={revenue}
                                            onChange={e => setRevenue(e.target.value)} className="input-field pl-10" />
                                    </div>
                                </div>
                                <div className="flex gap-4 pt-4">
                                    <button type="button" onClick={() => setOpen(false)}
                                        className="btn-secondary flex-1">Decline</button>
                                    <button type="submit" disabled={loading} className="btn-primary flex-1">
                                        {loading ? "Initializing..." : "Launch Context"}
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

function GrowthFunnel({ data }: { data: any }) {
    if (!data) return null;
    const { values, labels } = data;

    return (
        <div className="glass-card p-10 mt-8">
            <h3 className="text-sm font-black text-white uppercase tracking-[0.2em] flex items-center gap-3 mb-10">
                <BarChart3 className="h-4 w-4 text-brand-400" />
                Executive Conversion Funnel
            </h3>
            <div className="space-y-6">
                {labels.map((label: string, i: number) => {
                    const val = values[i];
                    const prevVal = i > 0 ? values[i - 1] : val;
                    const pct = prevVal > 0 ? (val / prevVal) * 100 : 0;
                    const totalPct = values[0] > 0 ? (val / values[0]) * 100 : 0;

                    return (
                        <div key={label} className="relative">
                            <div className="flex justify-between items-end mb-2">
                                <div>
                                    <p className="text-[10px] font-black uppercase tracking-widest text-slate-600">{label}</p>
                                    <p className="text-xl font-black text-white">{val.toLocaleString()}</p>
                                </div>
                                {i > 0 && (
                                    <div className="text-right">
                                        <p className="text-[10px] font-black text-emerald-400 uppercase">{pct.toFixed(1)}% Yield</p>
                                        <p className="text-[9px] font-bold text-slate-700 uppercase">Step Conversion</p>
                                    </div>
                                )}
                            </div>
                            <div className="h-3 rounded-full bg-white/[0.03] overflow-hidden border border-white/5">
                                <motion.div
                                    initial={{ width: 0 }}
                                    animate={{ width: `${totalPct}%` }}
                                    className={`h-full rounded-full bg-gradient-to-r ${i === 0 ? "from-brand-600 to-indigo-500" :
                                        i === 1 ? "from-indigo-500 to-emerald-500" :
                                            i === 2 ? "from-emerald-500 to-teal-500" :
                                                "from-teal-500 to-cyan-500"
                                        }`}
                                />
                            </div>
                        </div>
                    );
                })}
            </div>
            <div className="mt-10 p-4 rounded-2xl bg-brand-500/5 border border-brand-500/10 flex items-center justify-between">
                <div>
                    <p className="text-[9px] font-black text-brand-400 uppercase tracking-widest mb-1">Overall Efficiency</p>
                    <p className="text-xs font-bold text-slate-400 italic">Total Awareness → Conversion pipeline health</p>
                </div>
                <p className="text-2xl font-black text-white">
                    {values[0] > 0 ? ((values[values.length - 1] / values[0]) * 100).toFixed(2) : 0}%
                </p>
            </div>
        </div>
    );
}

// ─── Main Page ────────────────────────────────────────────────────────────────

export default function GrowthPage() {
    const { user } = useAuth();
    const [goals, setGoals] = useState<GrowthGoal[]>([]);
    const [activeGoalId, setActiveGoalId] = useState<string | null>(null);
    const [dashboard, setDashboard] = useState<Dashboard | null>(null);
    const [loading, setLoading] = useState(false);
    const [ticking, setTicking] = useState(false);
    const [viewMode, setViewMode] = useState<"executive" | "operational">("executive");

    const loadGoals = async () => {
        try {
            const { data } = await apiClient.get<GrowthGoal[]>("/api/v1/goals");
            setGoals(data);
            if (data.length > 0 && !activeGoalId) setActiveGoalId(data[0].id);
        } catch { }
    };

    const loadDashboard = async (goalId: string, runTick = false) => {
        setLoading(true);
        try {
            const { data } = await apiClient.get<Dashboard>(
                `/api/v1/goals/${goalId}/dashboard${runTick ? "?tick=true" : ""}`
            );
            setDashboard(data);
        } catch (err) { console.error(err); }
        finally { setLoading(false); }
    };

    useEffect(() => { loadGoals(); }, []);
    useEffect(() => { if (activeGoalId) loadDashboard(activeGoalId); }, [activeGoalId]);

    const handleTick = async () => {
        if (!activeGoalId) return;
        setTicking(true);
        await loadDashboard(activeGoalId, true);
        setTicking(false);
    };

    const handlePause = async () => {
        if (!activeGoalId || !dashboard) return;
        const action = dashboard.goal.status === "active" ? "pause" : "resume";
        await apiClient.post(`/api/v1/goals/${activeGoalId}/${action}`);
        await loadDashboard(activeGoalId);
    };

    const handleAction = async (taskId: string, approve: boolean) => {
        if (!activeGoalId) return;
        const action = approve ? "approve" : "reject";
        await apiClient.post(`/api/v1/goals/${activeGoalId}/tasks/${taskId}/${action}`);
        await loadDashboard(activeGoalId);
    };

    const handleExport = () => {
        if (!activeGoalId) return;
        const token = localStorage.getItem("token");
        const url = `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/v1/goals/${activeGoalId}/export?token=${token}`;
        window.open(url, "_blank");
    };

    const goal = dashboard?.goal;
    const stats = dashboard?.lifecycle_stats;
    const failure = dashboard?.latest_failure;

    const progress = stats?.probability_to_goal || 0;

    return (
        <div className="min-h-screen bg-mesh pb-20">
            <Navbar />

            <main className="mx-auto max-w-7xl px-8 pt-32">
                {/* Failure Alert Banner */}
                <AnimatePresence>
                    {failure && (
                        <motion.div
                            initial={{ height: 0, opacity: 0 }}
                            animate={{ height: "auto", opacity: 1 }}
                            className="mb-8 overflow-hidden"
                        >
                            <div className="bg-red-500/10 border border-red-500/20 p-6 rounded-3xl flex items-center gap-6">
                                <div className="h-12 w-12 rounded-2xl bg-red-500/20 flex items-center justify-center text-red-500">
                                    <AlertTriangle className="h-6 w-6" />
                                </div>
                                <div className="flex-1">
                                    <h4 className="text-red-400 font-black uppercase tracking-widest text-xs mb-1">Critical Failure Detected: {failure.type}</h4>
                                    <p className="text-slate-400 text-sm font-bold">{failure.root_cause}</p>
                                </div>
                                <div className="text-right">
                                    <p className="text-slate-500 text-[10px] font-black uppercase tracking-widest mb-1">Recommended Fix</p>
                                    <p className="text-white text-xs font-black uppercase italic">{failure.recommended_fix}</p>
                                </div>
                            </div>
                        </motion.div>
                    )}
                </AnimatePresence>
                {/* System Diagnostics Header */}
                <div className="mb-12 flex flex-col gap-8 lg:flex-row lg:items-end lg:justify-between">
                    <motion.div initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }}>
                        <div className="flex items-center gap-4 mb-3">
                            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-600/20 border border-brand-500/20 text-brand-400">
                                <Binary className="h-5 w-5" />
                            </div>
                            <span className="text-[10px] font-black uppercase tracking-[0.4em] text-brand-400">Neural Command Center v0.6.0</span>
                        </div>
                        <h1 className="text-4xl font-black text-white uppercase tracking-tight md:text-5xl">Autonomous <span className="gradient-brand">Growth Engine</span></h1>
                        <p className="mt-4 text-slate-500 font-bold text-xs uppercase tracking-widest leading-loose">Real-time agentic execution & strategic oversight</p>
                    </motion.div>

                    <div className="flex flex-wrap items-center gap-4">
                        {goal && (
                            <div className="flex items-center gap-2 bg-white/[0.03] p-1.5 rounded-2xl border border-white/5">
                                <div className="px-4 py-2 border-r border-white/5 mr-2">
                                    <p className="text-[9px] font-bold text-slate-600 uppercase tracking-widest mb-0.5">Engine Stage</p>
                                    <p className="text-[11px] font-black text-brand-400 uppercase tracking-tighter">{stats?.stage || "INITIALIZING"}</p>
                                </div>
                                <button
                                    onClick={handleTick}
                                    disabled={ticking || loading || goal.status !== "active"}
                                    className="flex h-11 items-center gap-3 rounded-xl bg-brand-600 px-6 text-sm font-black text-white transition-all hover:bg-brand-500 disabled:opacity-30 active:scale-95 shadow-lg shadow-brand-600/20"
                                >
                                    {ticking ? <RefreshCw className="h-4 w-4 animate-spin" /> : <RefreshCw className="h-4 w-4" />}
                                    RUN AGENT CYCLE
                                </button>
                                <button
                                    onClick={handleExport}
                                    disabled={loading}
                                    className="flex h-11 items-center gap-3 rounded-xl bg-indigo-600/10 border border-indigo-500/20 px-6 text-sm font-black text-indigo-400 transition-all hover:bg-indigo-600/20 active:scale-95"
                                >
                                    <FileText className="h-4 w-4" />
                                    EXPORT STRATEGY
                                </button>
                                <button
                                    onClick={handlePause}
                                    className={`flex h-11 w-11 items-center justify-center rounded-xl transition-all active:scale-95 ${goal.status === "active" ? "bg-amber-500/10 text-amber-500 border border-amber-500/20 hover:bg-amber-500/20" : "bg-emerald-500/10 text-emerald-500 border border-emerald-500/20 hover:bg-emerald-500/20"}`}
                                >
                                    {goal.status === "active" ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}
                                </button>
                                <div className="h-11 flex bg-white/[0.03] p-1 rounded-xl border border-white/5 ml-2">
                                    <button
                                        onClick={() => setViewMode("executive")}
                                        className={`px-4 text-[10px] font-black uppercase rounded-lg transition-all ${viewMode === 'executive' ? 'bg-brand-600 text-white shadow-lg' : 'text-slate-500 hover:text-white'}`}
                                    >
                                        Executive
                                    </button>
                                    <button
                                        onClick={() => setViewMode("operational")}
                                        className={`px-4 text-[10px] font-black uppercase rounded-lg transition-all ${viewMode === 'operational' ? 'bg-brand-600 text-white shadow-lg' : 'text-slate-500 hover:text-white'}`}
                                    >
                                        Operational
                                    </button>
                                </div>
                            </div>
                        )}
                        <CreateGoalModal onCreated={(id) => { loadGoals(); setActiveGoalId(id); }} />
                    </div>
                </div>

                {/* No Data State */}
                {!loading && goals.length === 0 ? (
                    <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} className="glass-card py-32 text-center border-dashed">
                        <div className="mx-auto mb-8 flex h-24 w-24 items-center justify-center rounded-[2.5rem] bg-gradient-to-br from-brand-600/20 to-indigo-600/20 border border-brand-500/20 shadow-2xl">
                            <Target className="h-10 w-10 text-brand-400" />
                        </div>
                        <h2 className="text-3xl font-black text-white mb-4 uppercase tracking-tight">System Idle</h2>
                        <p className="text-slate-500 mb-10 max-w-sm mx-auto font-bold text-xs uppercase tracking-widest leading-loose">
                            Initialize a growth context to activate the autonomous strategic agents.
                        </p>
                        <CreateGoalModal onCreated={(id) => { loadGoals(); setActiveGoalId(id); }} />
                    </motion.div>
                ) : goal && (
                    <div className="space-y-12">
                        {viewMode === "executive" && stats ? (
                            <GrowthIntelligenceDashboard data={{
                                revenue_distribution: stats.revenue_distribution,
                                bottleneck_probabilities: stats.bottleneck_probabilities,
                                leverage_impact: {
                                    traffic: stats.elasticity?.Traffic || 0,
                                    conversion: stats.elasticity?.['Conversion Rate'] || 0,
                                    price: stats.elasticity?.['Average Price'] || 0,
                                    labels: {
                                        traffic: stats.highest_leverage_variable === 'Traffic' ? "PRIMARY LEVER" : "Secondary",
                                        conversion: stats.highest_leverage_variable === 'Conversion Rate' ? "PRIMARY LEVER" : "Secondary",
                                        price: stats.highest_leverage_variable === 'Average Price' ? "PRIMARY LEVER" : "Secondary"
                                    }
                                },
                                growth_probability_30d: stats.probability_to_goal || 0,
                                confidence_level: stats.risk_score === 'HIGH' ? 'Low' : stats.risk_score === 'LOW' ? 'High' : 'Medium',
                                funnel_deviation: [
                                    { stage: 'Acquisition', z_score: stats.z_scores?.z_leads || 0, elasticity: 0.8, constraint_score: 0.4, status: (stats.z_scores?.z_leads || 0) < -1 ? 'warning' : 'optimal' },
                                    { stage: 'Activation', z_score: stats.z_scores?.z_conversion || 0, elasticity: 0.9, constraint_score: 0.7, status: (stats.z_scores?.z_conversion || 0) < -1 ? 'critical' : 'optimal' },
                                    { stage: 'Monetization', z_score: (stats.z_scores?.z_monetization || 0.5), elasticity: 0.4, constraint_score: 0.2, status: 'optimal' },
                                    { stage: 'Positioning', z_score: (stats.z_scores?.z_positioning || -0.2), elasticity: 0.6, constraint_score: 0.5, status: 'optimal' }
                                ],
                                reasoning_trace: stats.reasoning || "Analyzing historical patterns to identify conversion bottlenecks.",
                                integrations: stats.integrations
                            }} />
                        ) : (
                            <div className="grid gap-8 lg:grid-cols-12">

                                {/* LEFT COLUMN: Main Dashboard */}
                                <div className="lg:col-span-8 space-y-8">

                                    {/* GOAL HEADER CARD */}
                                    <motion.div layout initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="glass-card p-10 overflow-hidden relative">
                                        <div className="absolute top-0 right-0 p-8 opacity-5">
                                            <Target className="h-32 w-32 text-white" />
                                        </div>
                                        <div className="relative z-10">
                                            <div className="flex items-center gap-4 mb-6">
                                                <div className={`h-2.5 w-2.5 rounded-full ${goal.status === 'active' ? 'bg-emerald-500 animate-pulse ring-4 ring-emerald-500/20' : 'bg-amber-500'}`} />
                                                <span className={`text-[10px] font-black uppercase tracking-[0.3em] ${statusColor(goal.status)}`}>Context {goal.status}</span>
                                                <span className="text-[10px] font-bold text-slate-600 uppercase tracking-widest">· {goal.cycles_today} execution cycles today</span>
                                            </div>
                                            <h2 className="text-3xl font-black text-white uppercase tracking-tight mb-8 leading-tight">{goal.idea}</h2>

                                            <div className="grid gap-12 sm:grid-cols-2">
                                                <div>
                                                    <p className="text-[10px] font-black uppercase tracking-[0.2em] text-slate-600 mb-2">Revenue Objective</p>
                                                    <p className="text-4xl font-black text-white tracking-tighter">{fmt(goal.target_revenue)}<span className="text-xl text-slate-600 ml-1">/mo</span></p>
                                                </div>
                                                {stats?.revenue_forecast !== null && (
                                                    <div>
                                                        <div className="flex justify-between items-end mb-3">
                                                            <div>
                                                                <p className="text-[10px] font-black uppercase tracking-[0.2em] text-slate-600 mb-1">Agent Forecast</p>
                                                                <div className="flex items-baseline gap-2">
                                                                    <p className="text-3xl font-black text-brand-400 tracking-tighter">{fmt(stats.revenue_forecast)}</p>
                                                                    <span className={`text-[10px] font-black px-2 py-0.5 rounded-md ${stats.risk_score === 'HIGH' ? 'bg-red-500/20 text-red-400' : 'bg-emerald-500/20 text-emerald-400'}`}>
                                                                        {stats.risk_score} RISK
                                                                    </span>
                                                                </div>
                                                            </div>
                                                            <span className="text-xs font-black text-white">{progress.toFixed(1)}% Probe</span>
                                                        </div>
                                                        <div className="h-2 rounded-full bg-white/[0.05] overflow-hidden">
                                                            <motion.div
                                                                initial={{ width: 0 }}
                                                                animate={{ width: `${progress}%` }}
                                                                className={`h-2 rounded-full shadow-[0_0_15px_-2px_rgba(139,92,246,0.3)] ${stats.risk_score === 'HIGH' ? 'bg-gradient-to-r from-red-600 to-amber-400' : 'bg-gradient-to-r from-brand-600 to-indigo-400'}`}
                                                            />
                                                        </div>
                                                    </div>
                                                )}
                                            </div>
                                        </div>
                                    </motion.div>

                                    {/* AGENT MEMORY (GRID) */}
                                    <div className="grid gap-6 sm:grid-cols-2">
                                        <div className="glass-card p-8">
                                            <div className="flex items-center justify-between mb-6">
                                                <h3 className="text-sm font-black text-white uppercase tracking-[0.2em] flex items-center gap-3">
                                                    <Cpu className="h-4 w-4 text-brand-400" />
                                                    Active Directives
                                                </h3>
                                                <span className="text-[10px] font-bold text-slate-600">{dashboard?.pending_tasks?.length} QUEUED</span>
                                            </div>
                                            <div className="space-y-3">
                                                {dashboard?.pending_tasks?.slice(0, 5).map((task, i) => (
                                                    <div key={task.id} className="group flex items-center gap-4 p-4 rounded-2xl bg-white/[0.02] border border-white/5 hover:bg-brand-600/10 hover:border-brand-500/20 transition-all">
                                                        <div className="h-6 w-6 flex items-center justify-center rounded-lg bg-white/5 text-[10px] font-black text-slate-600 group-hover:bg-brand-600 group-hover:text-white transition-all">
                                                            {task.priority}
                                                        </div>
                                                        <p className="text-xs font-bold text-slate-400 flex-1 uppercase tracking-wider">{TASK_LABELS[task.task_type] || task.task_type}</p>
                                                        {i === 0 && <span className="flex h-2 w-2 rounded-full bg-brand-500 animate-ping" />}
                                                    </div>
                                                ))}
                                                {dashboard?.pending_tasks?.length === 0 && <p className="text-center py-6 text-[10px] font-bold text-slate-700 uppercase tracking-widest">Awaiting new tasks...</p>}
                                            </div>
                                        </div>

                                        <div className="glass-card p-8">
                                            <div className="flex items-center justify-between mb-6">
                                                <h3 className="text-sm font-black text-white uppercase tracking-[0.2em] flex items-center gap-3">
                                                    <Activity className="h-4 w-4 text-emerald-400" />
                                                    SaaS Telemetry
                                                </h3>
                                                <ShieldCheck className="h-3 w-3 text-emerald-500" />
                                            </div>
                                            <div className="grid grid-cols-2 gap-4">
                                                <div className="p-4 rounded-2xl bg-white/[0.02] border border-white/5">
                                                    <p className="text-[10px] font-bold text-slate-600 uppercase tracking-widest mb-1">Leads Captured</p>
                                                    <p className="text-xl font-black text-white">{stats?.lead_count || 0}</p>
                                                </div>
                                                <div className="p-4 rounded-2xl bg-white/[0.02] border border-white/5">
                                                    <p className="text-[10px] font-bold text-slate-600 uppercase tracking-widest mb-1">Conv. Rate</p>
                                                    <p className="text-xl font-black text-emerald-400">{stats?.conversion_rate || 0}%</p>
                                                </div>
                                                <div className="p-4 rounded-2xl bg-white/[0.02] border border-white/5">
                                                    <p className="text-[10px] font-bold text-slate-600 uppercase tracking-widest mb-1">Active Ads</p>
                                                    <p className="text-xl font-black text-indigo-400">{stats?.active_campaigns || 0}</p>
                                                </div>
                                                <div className="p-4 rounded-2xl bg-white/[0.02] border border-white/5">
                                                    <p className="text-[10px] font-bold text-slate-600 uppercase tracking-widest mb-1">Cycle Limit</p>
                                                    <p className="text-xl font-black text-slate-400">{goal.cycles_today}/20</p>
                                                </div>
                                            </div>
                                        </div>
                                    </div>

                                    <GrowthFunnel data={stats?.funnel} />

                                    {/* TIMELINE */}
                                    <div className="glass-card p-10">
                                        <h3 className="text-sm font-black text-white uppercase tracking-[0.2em] flex items-center gap-3 mb-10">
                                            <TrendingUp className="h-4 w-4 text-indigo-400" />
                                            Strategic Telemetry
                                        </h3>
                                        <div className="space-y-8 relative">
                                            <div className="absolute left-[9px] top-2 bottom-2 w-px bg-white/[0.05]" />
                                            {dashboard!.recent_events.map((ev, i) => (
                                                <div key={ev.id} className="relative flex gap-8 pl-10 group">
                                                    <div className="absolute left-0 top-1 h-5 w-5 rounded-full bg-surface-main border border-white/10 flex items-center justify-center text-[10px] z-10 group-hover:border-brand-500 group-hover:shadow-[0_0_10px_rgba(139,92,246,0.3)] transition-all">
                                                        {EVENT_ICONS[ev.event_type] || "📡"}
                                                    </div>
                                                    <div className="flex-1 min-w-0">
                                                        <div className="flex items-center justify-between mb-1.5">
                                                            <h4 className="text-xs font-black text-white uppercase tracking-wider">{ev.event_type.replace(/_/g, " ")}</h4>
                                                            <span className="text-[10px] font-bold text-slate-700 uppercase tracking-tighter">{relTime(ev.created_at)}</span>
                                                        </div>
                                                        <p className="text-[11px] text-slate-500 font-medium leading-relaxed">
                                                            Initialised by <span className="text-brand-400">{ev.agent_name.replace("_", " ")}</span>
                                                        </p>
                                                    </div>
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                </div>

                                {/* RIGHT COLUMN: Review & Intel */}
                                <div className="lg:col-span-4 space-y-8">

                                    {/* APPROVALS SECTION */}
                                    <AnimatePresence>
                                        {(dashboard?.awaiting_review?.length ?? 0) > 0 && (
                                            <motion.div initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 20 }} className="glass-card p-8 border-brand-500/20 bg-brand-500/[0.03]">
                                                <h3 className="text-sm font-black text-brand-400 uppercase tracking-[0.2em] flex items-center gap-3 mb-6">
                                                    <AlertTriangle className="h-4 w-4 animate-pulse" />
                                                    Human Review Required
                                                </h3>
                                                <div className="space-y-4">
                                                    {dashboard!.awaiting_review.map(task => (
                                                        <div key={task.id} className="p-6 rounded-[1.5rem] bg-white/[0.03] border border-white/10">
                                                            <p className="font-black text-white text-xs uppercase tracking-widest mb-4">
                                                                {TASK_LABELS[task.task_type] || task.task_type}
                                                            </p>
                                                            <div className="flex flex-col gap-2">
                                                                <button
                                                                    onClick={() => handleAction(task.id, true)}
                                                                    className="w-full py-3 rounded-xl bg-brand-600 text-white text-[10px] font-black uppercase tracking-widest transition-all hover:bg-brand-500 active:scale-95 shadow-lg shadow-brand-600/20"
                                                                >
                                                                    Authorize Execution
                                                                </button>
                                                                <button
                                                                    onClick={() => handleAction(task.id, false)}
                                                                    className="w-full py-3 rounded-xl bg-white/5 text-slate-500 text-[10px] font-black uppercase tracking-widest transition-all hover:bg-red-500/10 hover:text-red-400 active:scale-95"
                                                                >
                                                                    Reject Proposal
                                                                </button>
                                                            </div>
                                                        </div>
                                                    ))}
                                                </div>
                                            </motion.div>
                                        )}
                                    </AnimatePresence>

                                    {/* ANALYTICS SNAPSHOT */}
                                    <div className="glass-card p-8">
                                        <h3 className="text-sm font-black text-white uppercase tracking-[0.2em] mb-8">Intelligence Feed</h3>
                                        <div className="space-y-8">
                                            <div className="flex items-start gap-4">
                                                <div className="h-10 w-10 shrink-0 bg-white/5 rounded-xl flex items-center justify-center text-lg">🔍</div>
                                                <div>
                                                    <p className="text-[10px] font-black uppercase tracking-widest text-slate-600 mb-1">Market Sentiment</p>
                                                    <p className={`text-xl font-black ${stats?.demand_score && stats.demand_score >= 70 ? 'text-emerald-400' : 'text-amber-400'}`}>
                                                        {stats?.demand_score ? stats.demand_score.toFixed(1) : '—'} <span className="text-xs text-slate-700">/ 100</span>
                                                    </p>
                                                </div>
                                            </div>
                                            <div className="flex items-start gap-4">
                                                <div className="h-10 w-10 shrink-0 bg-white/5 rounded-xl flex items-center justify-center text-lg">📊</div>
                                                <div className="flex-1">
                                                    <p className="text-[10px] font-black uppercase tracking-widest text-slate-600 mb-1">Bottleneck Analysis</p>
                                                    <p className="text-[13px] font-black text-white uppercase tracking-tighter">{stats?.bottleneck_type || 'NONE'}</p>
                                                    <p className="text-[10px] text-slate-500 font-bold uppercase mt-1">{stats?.bottleneck_type !== 'none' ? 'Barriers Detected' : 'Optimal Velocity'}</p>
                                                </div>
                                            </div>
                                        </div>
                                    </div>

                                    {/* ENGINE SPECS */}
                                    <div className="p-8 border border-dashed border-white/5 rounded-[2rem] bg-white/[0.01]">
                                        <h4 className="text-[9px] font-black uppercase tracking-[0.3em] text-slate-700 mb-6">Engine Specifications</h4>
                                        <div className="space-y-4">
                                            <div className="flex justify-between">
                                                <span className="text-[10px] font-bold text-slate-600 uppercase">Automation Mode</span>
                                                <span className="text-[10px] font-black text-brand-400 uppercase">{stats?.automation_status || 'SEMI-AUTO'}</span>
                                            </div>
                                            <div className="flex justify-between">
                                                <span className="text-[10px] font-bold text-slate-600 uppercase">Preservation</span>
                                                <span className="text-[10px] font-black text-emerald-500">Persistent</span>
                                            </div>
                                            <div className="flex justify-between">
                                                <span className="text-[10px] font-bold text-slate-600 uppercase">Compliance</span>
                                                <span className="text-[10px] font-black text-white">SaaS v0.6.0</span>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        )}
                    </div>
                )}
            </main>
        </div>
    );
}
