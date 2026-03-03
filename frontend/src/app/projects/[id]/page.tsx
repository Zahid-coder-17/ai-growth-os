"use client";

import { useState, useEffect, useRef, useCallback } from "react";
import { useParams } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import {
    Send, Bot, User, MessageSquare, Trash2, RefreshCw,
    Sparkles, Activity, X, ChevronDown, ChevronUp, Copy,
    Check, Zap, Target, TrendingUp, AlertTriangle, ListTodo,
    History, Clock, CheckCircle2, AlertCircle, BarChart3,
    Users, Layout, Rocket, FileText, PieChart, Command,
    Cpu, ShieldCheck, Binary, Orbit, Pencil
} from "lucide-react";
import ReactMarkdown from "react-markdown";
import * as api from "@/lib/api";
import AppSidebar from "@/components/AppSidebar";

// ─── Types ────────────────────────────────────────────────────────────────────

interface Project {
    id: string; name: string; emoji: string; business_idea: string;
    target_audience?: string; niche?: string; pricing?: string;
    revenue_goal?: number; cached_demand_score?: number; cached_revenue_forecast?: number;
    automation_level: string; goal_id?: string;
}

interface SessionSummary { id: string; title: string; created_at: string; }

interface Message {
    id: string; role: "user" | "assistant" | "tool" | "system"; content: string;
    tool_calls?: { tool: string; params: any; result: any }[];
    created_at: string; isStreaming?: boolean;
}

interface EventLog {
    id: string; agent_name: string; event_type: string; payload: any; created_at: string;
}

interface GrowthTask {
    id: string; task_type: string; status: string; priority: number; result: any; created_at: string;
}

// ─── Components ───────────────────────────────────────────────────────────────

function StatusBadge({ status }: { status: string }) {
    const config: any = {
        pending: { color: "bg-amber-500/10 text-amber-500", icon: Clock },
        running: { color: "bg-brand-500/10 text-brand-500", icon: RefreshCw },
        done: { color: "bg-emerald-500/10 text-emerald-500", icon: CheckCircle2 },
        failed: { color: "bg-red-500/10 text-red-500", icon: AlertCircle },
    };
    const { color, icon: Icon } = config[status] || config.pending;
    return (
        <span className={`flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[9px] font-black uppercase tracking-widest ${color}`}>
            <Icon className={`h-3 w-3 ${status === "running" ? "animate-spin" : ""}`} />
            {status}
        </span>
    );
}

// ─── Chat Logic & UI ──────────────────────────────────────────────────────────

export default function ProjectChatPage() {
    const { id: projectId } = useParams<{ id: string }>();
    const [project, setProject] = useState<Project | null>(null);
    const [sessions, setSessions] = useState<SessionSummary[]>([]);
    const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
    const [messages, setMessages] = useState<Message[]>([]);
    const [events, setEvents] = useState<EventLog[]>([]);
    const [tasks, setTasks] = useState<GrowthTask[]>([]);

    const [input, setInput] = useState("");
    const [sending, setSending] = useState(false);
    const [showSessions, setShowSessions] = useState(false);
    const [panelOpen, setPanelOpen] = useState(true);
    const [activeTab, setActiveTab] = useState<"kpis" | "timeline" | "tasks" | "assets">("kpis");

    const [icps, setIcps] = useState<api.ICP[]>([]);
    const [landingPage, setLandingPage] = useState<api.LandingPage | null>(null);
    const [forecast, setForecast] = useState<api.Forecast | null>(null);
    const [integrations, setIntegrations] = useState<Record<string, string>>({});

    const messagesEndRef = useRef<HTMLDivElement>(null);
    const inputRef = useRef<HTMLTextAreaElement>(null);

    useEffect(() => {
        if (inputRef.current) {
            inputRef.current.style.height = "auto";
            inputRef.current.style.height = `${Math.min(inputRef.current.scrollHeight, 250)}px`;
        }
    }, [input]);

    const loadData = useCallback(async () => {
        if (!projectId) return;
        try {
            const [pRes, sRes, eRes, tRes, icpRes, lpRes, fRes, intRes] = await Promise.all([
                api.getProject(projectId),
                api.listChatSessions(projectId),
                api.getProjectEvents(projectId),
                api.getProjectTasks(projectId),
                api.getICPs(projectId).catch(() => ({ data: [] })),
                api.getLandingPage(projectId).catch(() => ({ data: null })),
                api.getForecast(projectId).catch(() => ({ data: null })),
                api.getProjectIntegrations(projectId).catch(() => ({ data: {} })),
            ]);
            setProject(pRes.data);
            setSessions(sRes.data);
            setActiveSessionId(prev => (!prev && sRes.data.length > 0) ? sRes.data[0].id : prev);
            setEvents(eRes.data);
            setTasks(tRes.data);
            setIcps(icpRes.data);
            setLandingPage(lpRes.data);
            setForecast(fRes.data);
            setIntegrations(intRes.data);
        } catch (err) { console.error("Poll failed", err); }
    }, [projectId]);

    useEffect(() => {
        loadData();
        const interval = setInterval(loadData, 10000); // Poll every 10s
        return () => clearInterval(interval);
    }, [loadData]);

    useEffect(() => {
        // Only wipe messages if we specifically transitioned to a null session (starting fresh)
        // or if we are switching to a DIFFERENT valid session.
        if (!projectId) return;

        if (!activeSessionId) {
            setMessages([]);
            return;
        }

        console.log("Loading history for session:", activeSessionId);
        api.getChatHistory(activeSessionId)
            .then(r => setMessages(r.data || []))
            .catch(err => {
                console.error("Failed to load history:", err);
                setMessages([]);
            });
    }, [activeSessionId, projectId]);

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }, [messages]);

    const handleDownloadSchema = () => {
        if (!landingPage) return;
        const blob = new Blob([JSON.stringify(landingPage, null, 2)], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `landing-manifest-v${landingPage.version}.json`;
        a.click();
        URL.revokeObjectURL(url);
    };

    const handleQuickDeploy = () => {
        sendMessage("Deploy my landing page to Vercel.");
    };

    const sendMessage = async (text?: string) => {
        const msg = (text || input).trim();
        if (!msg || !projectId) return;

        console.log("Sending message:", msg, "Session:", activeSessionId);
        setInput(""); setSending(true);

        const nonce = Math.random().toString(36).substring(7);
        const tempId = `temp-${Date.now()}-${nonce}`;
        const now = new Date().toISOString();
        setMessages(prev => [...prev, { id: tempId, role: "user", content: msg, created_at: now }]);

        const thinkingId = `thinking-${Date.now()}-${nonce}`;
        setMessages(prev => [...prev, { id: thinkingId, role: "assistant", content: "", created_at: now, isStreaming: true }]);

        try {
            const sessId = (activeSessionId && activeSessionId !== "") ? activeSessionId : undefined;
            console.log("Calling api.sendChatMessage with project:", projectId, "session:", sessId);
            const { data } = await api.sendChatMessage(projectId, sessId || "", msg);

            setMessages(prev => prev
                .map(m => m.id === tempId ? { ...m, id: data.user_message_id } : m)
                .filter(m => m.id !== thinkingId)
                .concat({
                    id: data.message_id,
                    role: "assistant",
                    content: data.content,
                    tool_calls: data.tool_calls,
                    created_at: data.created_at,
                })
            );

            if (!activeSessionId) {
                console.log("New session created:", data.session_id);
                setActiveSessionId(data.session_id);
                loadData();
            }
        } catch (err) {
            console.error("Chat failed:", err);
            setMessages(prev => prev.filter(m => m.id !== thinkingId).concat({ id: `e-${Date.now()}`, role: "assistant", content: "Signal lost. Re-synchronize.", created_at: now }));
        } finally {
            setSending(false);
            setTimeout(() => inputRef.current?.focus(), 100);
        }
    };

    const handleEditMessage = async (msgId: string, newText: string) => {
        if (!newText.trim()) return;
        try {
            await api.editChatMessage(msgId, newText);
            setMessages(prev => prev.map(m => m.id === msgId ? { ...m, content: newText } : m));
        } catch (err) {
            console.error("Failed to edit message:", err);
        }
    };

    const handleDeleteMessage = async (msgId: string) => {
        try {
            await api.deleteChatMessage(msgId);
            setMessages(prev => prev.filter(m => m.id !== msgId));
        } catch (err) {
            console.error("Failed to delete message:", err);
        }
    };

    if (!project) return null;

    return (
        <AppSidebar>
            <div className="flex h-full overflow-hidden bg-surface-main">
                {/* ── Sessions ── */}
                <AnimatePresence>
                    {showSessions && (
                        <motion.div initial={{ width: 0, opacity: 0 }} animate={{ width: 280, opacity: 1 }} exit={{ width: 0, opacity: 0 }}
                            className="border-r border-white/[0.05] bg-white/[0.01] backdrop-blur-3xl flex flex-col overflow-hidden shrink-0">
                            <div className="p-6 border-b border-white/[0.05] flex items-center justify-between">
                                <h3 className="text-[10px] font-black uppercase tracking-[0.3em] text-slate-600">Context Streams</h3>
                                <button onClick={() => { setActiveSessionId(null); setMessages([]); }} className="p-1.5 hover:bg-white/5 rounded-lg text-brand-400">
                                    <PlusIcon className="h-4 w-4" />
                                </button>
                            </div>
                            <div className="flex-1 overflow-y-auto p-4 space-y-2">
                                {sessions.map(s => (
                                    <button key={s.id} onClick={() => setActiveSessionId(s.id)}
                                        className={`w-full group text-left px-4 py-3 rounded-2xl text-[11px] font-bold flex items-center gap-3 transition-all ${activeSessionId === s.id ? "bg-brand-600/10 text-white border border-brand-500/20 shadow-lg shadow-brand-600/5" : "text-slate-500 hover:bg-white/5 hover:text-slate-300"}`}>
                                        <MessageSquare className={`h-3.5 w-3.5 ${activeSessionId === s.id ? "text-brand-400" : "text-slate-700"}`} />
                                        <span className="truncate">{s.title}</span>
                                    </button>
                                ))}
                                {sessions.length === 0 && <p className="text-center py-20 text-[10px] font-bold text-slate-700 uppercase tracking-widest">No active sessions</p>}
                            </div>
                        </motion.div>
                    )}
                </AnimatePresence>

                {/* ── Main Chat ── */}
                <div className="flex-1 flex flex-col min-w-0 relative">
                    <header className="h-20 border-b border-white/[0.05] flex items-center justify-between px-8 bg-white/[0.01] backdrop-blur-3xl z-20">
                        <div className="flex items-center gap-6">
                            <button onClick={() => setShowSessions(!showSessions)} className={`p-2 rounded-xl transition-all ${showSessions ? "bg-brand-600/10 text-brand-400" : "text-slate-600 hover:text-white"}`}>
                                <History className="h-5 w-5" />
                            </button>
                            <div className="flex items-center gap-4">
                                <span className="text-2xl drop-shadow-[0_0_10px_rgba(255,255,255,0.2)]">{project.emoji}</span>
                                <div>
                                    <h1 className="text-sm font-black text-white uppercase tracking-tight truncate max-w-[240px]">{project.name}</h1>
                                    <div className="flex items-center gap-2 mt-0.5">
                                        <div className="h-1.5 w-1.5 rounded-full bg-emerald-500 animate-pulse" />
                                        <span className="text-[9px] font-bold text-slate-500 uppercase tracking-widest">
                                            Loop Status: {project.automation_level}
                                        </span>
                                    </div>
                                </div>
                            </div>
                        </div>
                        <div className="flex items-center gap-6">
                            <div className="flex items-center gap-2 bg-white/[0.03] p-1.5 rounded-2xl border border-white/5 mr-4 overflow-hidden">
                                {['whatsapp', 'instagram', 'twitter', 'email', 'youtube'].map((key) => (
                                    <div key={key} className={`h-8 w-8 flex items-center justify-center rounded-xl transition-all ${integrations[key] === 'connected' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' : 'bg-white/[0.02] text-slate-700 border border-white/5 opacity-50'}`} title={`${key}: ${integrations[key] || 'pending'}`}>
                                        <Orbit className="h-4 w-4" />
                                    </div>
                                ))}
                            </div>
                            <div className="flex -space-x-3">
                                {[1, 2].map(i => (
                                    <div key={i} className="h-8 w-8 rounded-full border-2 border-surface-main bg-slate-900 flex items-center justify-center">
                                        {i === 1 ? <Bot className="h-4 w-4 text-brand-400" /> : <User className="h-4 w-4 text-slate-500" />}
                                    </div>
                                ))}
                            </div>
                            <button onClick={() => setPanelOpen(!panelOpen)} className={`h-10 w-10 flex items-center justify-center rounded-xl transition-all ${panelOpen ? "bg-brand-600/10 text-brand-400 border border-brand-500/20" : "text-slate-600 hover:bg-white/5"}`}>
                                <Orbit className="h-5 w-5" />
                            </button>
                        </div>
                    </header>

                    <div className="flex-1 overflow-y-auto px-10 py-12 space-y-10 scrollbar-none">
                        {messages.length === 0 && (
                            <div className="h-full flex flex-col items-center justify-center text-center py-20">
                                <motion.div animate={{ rotate: 360 }} transition={{ duration: 20, repeat: Infinity, ease: "linear" }} className="mb-10 opacity-20">
                                    <div className="h-32 w-32 rounded-full border border-dashed border-brand-500 flex items-center justify-center p-8">
                                        <Sparkles className="h-full w-full text-brand-500" />
                                    </div>
                                </motion.div>
                                <h2 className="text-3xl font-black text-white uppercase tracking-tighter mb-4">Initialize Growth Context</h2>
                                <p className="text-xs font-bold text-slate-500 uppercase tracking-[0.2em] max-w-sm leading-loose">
                                    Command the agents to analyze markets, synthesize assets, or execute strategic outreach.
                                </p>
                            </div>
                        )}
                        {messages.map((m) => (
                            <ChatBubble key={m.id} msg={m} onEdit={handleEditMessage} onDelete={handleDeleteMessage} />
                        ))}
                        <div ref={messagesEndRef} />
                    </div>

                    <div className="p-8 border-t border-white/[0.05] bg-white/[0.01] backdrop-blur-3xl">
                        <div className="max-w-5xl mx-auto relative group">
                            <div className="pointer-events-none absolute -inset-1 bg-gradient-to-r from-brand-600 to-indigo-600 rounded-[2rem] blur opacity-0 group-focus-within:opacity-20 transition-all" />
                            <textarea
                                ref={inputRef}
                                rows={1} value={input} onChange={e => setInput(e.target.value)}
                                onKeyDown={e => e.key === "Enter" && !e.shiftKey && (e.preventDefault(), sendMessage())}
                                placeholder="Message Growth Agent... (Shift+Enter for new line)"
                                className="relative z-10 w-full bg-white/[0.02] border border-white/10 rounded-3xl py-4 pl-6 pr-16 text-sm text-white focus:outline-none focus:border-brand-500/50 transition-all resize-none shadow-3xl min-h-[56px] max-h-[250px] overflow-y-auto"
                            />
                            <button onClick={() => sendMessage()} disabled={!input.trim()}
                                className="absolute right-2 bottom-2 z-20 h-10 w-10 flex items-center justify-center rounded-xl bg-brand-600 text-white hover:bg-brand-500 disabled:opacity-20 transition-all shadow-xl shadow-brand-600/20 active:scale-90"
                            >
                                {sending ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
                            </button>
                        </div>
                        <div className="mt-4 flex items-center justify-center gap-6 opacity-30">
                            <span className="text-[9px] font-black uppercase tracking-[0.3em] text-slate-600 flex items-center gap-2">
                                <Command className="h-3 w-3" /> ENTER TO EXECUTE
                            </span>
                            <span className="text-[9px] font-black uppercase tracking-[0.3em] text-slate-600 flex items-center gap-2">
                                <Cpu className="h-3 w-3" /> AGENTIC ENGINE ACTIVE
                            </span>
                        </div>
                    </div>
                </div>

                {/* ── Executive Dashboard Panel ── */}
                <AnimatePresence>
                    {panelOpen && (
                        <motion.div initial={{ width: 0, opacity: 0 }} animate={{ width: 380, opacity: 1 }} exit={{ width: 0, opacity: 0 }}
                            className="border-l border-white/[0.05] bg-white/[0.01] backdrop-blur-3xl flex flex-col shrink-0 overflow-hidden relative">

                            {/* Tabs */}
                            <div className="flex border-b border-white/[0.05] pt-4 px-4 bg-white/[0.02]">
                                {[
                                    { id: "kpis", icon: Binary, label: "Stat" },
                                    { id: "assets", icon: Layout, label: "Asset" },
                                    { id: "timeline", icon: History, label: "Log" },
                                    { id: "tasks", icon: ListTodo, label: "Task" }
                                ].map(t => (
                                    <button key={t.id} onClick={() => setActiveTab(t.id as any)}
                                        className={`flex-1 py-4 flex flex-col items-center gap-2 transition-all relative group ${activeTab === t.id ? "text-brand-400" : "text-slate-600 hover:text-slate-300"}`}>
                                        <t.icon className={`h-4 w-4 ${activeTab === t.id ? "drop-shadow-[0_0_8px_var(--brand-glow)]" : ""}`} />
                                        <span className="text-[9px] font-black uppercase tracking-widest">{t.label}</span>
                                        {activeTab === t.id && (
                                            <motion.div layoutId="tab-active" className="absolute bottom-0 left-0 right-0 h-0.5 bg-brand-600" />
                                        )}
                                    </button>
                                ))}
                            </div>

                            <div className="flex-1 overflow-y-auto p-8 space-y-10 scrollbar-none">
                                {activeTab === "kpis" && (
                                    <div className="space-y-10">
                                        {/* Market Stats */}
                                        <div className="space-y-6">
                                            <h4 className="text-[10px] font-black text-slate-600 uppercase tracking-[0.3em] flex items-center gap-3">
                                                <Target className="h-4 w-4" /> Market Signals
                                            </h4>
                                            <div className="grid gap-4">
                                                <div className="glass-card p-6 border-brand-500/20 bg-brand-600/[0.03]">
                                                    <p className="text-[10px] font-bold text-slate-500 uppercase tracking-widest mb-1">Estimated Demand</p>
                                                    <p className="text-4xl font-black text-white tracking-tighter">
                                                        {project.cached_demand_score ? project.cached_demand_score.toFixed(1) : "--"}
                                                        <span className="text-sm text-slate-600 ml-2 font-black tabular-nums">/100.0</span>
                                                    </p>
                                                </div>
                                                <div className="glass-card p-6 bg-white/[0.02]">
                                                    <p className="text-[10px] font-bold text-slate-500 uppercase tracking-widest mb-1">Market Sentiment</p>
                                                    <p className="text-xl font-black text-white uppercase tracking-tight">Evolving Opportunity</p>
                                                </div>
                                            </div>
                                        </div>

                                        {/* Growth Progress */}
                                        <div className="space-y-6">
                                            <h4 className="text-[10px] font-black text-slate-600 uppercase tracking-[0.3em] flex items-center gap-3">
                                                <TrendingUp className="h-4 w-4" /> Expansion Vector
                                            </h4>
                                            <div className="glass-card p-8 bg-gradient-to-br from-brand-600/10 to-transparent relative overflow-hidden group">
                                                <div className="absolute -top-10 -right-10 opacity-5 group-hover:scale-110 transition-transform duration-1000">
                                                    <Orbit className="h-40 w-40 text-white" />
                                                </div>
                                                <p className="text-[10px] text-brand-400 font-black mb-1 uppercase tracking-[0.2em]">Projected Run-rate</p>
                                                <p className="text-4xl font-black text-white tracking-tighter mb-6">
                                                    ${forecast ? forecast.projected_monthly_revenue.toLocaleString() : "0"}
                                                    <span className="text-sm text-slate-600 ml-2">/MO</span>
                                                </p>
                                                <div className="h-1.5 w-full bg-white/5 rounded-full overflow-hidden mb-2">
                                                    {forecast && project.revenue_goal && (
                                                        <motion.div
                                                            initial={{ width: 0 }}
                                                            animate={{ width: `${Math.min((forecast.projected_monthly_revenue / project.revenue_goal) * 100, 100)}%` }}
                                                            className="h-full bg-brand-600 shadow-[0_0_15px_rgba(139,92,246,0.5)]"
                                                        />
                                                    )}
                                                </div>
                                                <div className="flex justify-between text-[9px] font-bold text-slate-600 uppercase tracking-widest">
                                                    <span>Target: ${project.revenue_goal?.toLocaleString() || "0"}</span>
                                                    <span>{forecast && project.revenue_goal ? ((forecast.projected_monthly_revenue / project.revenue_goal) * 100).toFixed(1) : "0"}%</span>
                                                </div>
                                            </div>
                                        </div>

                                        {/* Status Alerts */}
                                        <div className="space-y-4">
                                            <button
                                                onClick={() => window.location.href = `/growth`}
                                                className="w-full py-4 rounded-2xl bg-brand-600 text-white text-[11px] font-black uppercase tracking-[0.2em] shadow-lg shadow-brand-600/20 hover:bg-brand-500 transition-all flex items-center justify-center gap-3 group"
                                            >
                                                <Binary className="h-4 w-4 group-hover:rotate-12 transition-transform" />
                                                Open Intelligence Dashboard
                                            </button>

                                            {project.cached_demand_score && project.cached_demand_score < 40 && (
                                                <div className="flex gap-4 glass-card p-5 bg-red-500/[0.03] border-red-500/20">
                                                    <div className="h-8 w-8 rounded-xl bg-red-500/10 flex items-center justify-center shrink-0">
                                                        <AlertTriangle className="h-4 w-4 text-red-500" />
                                                    </div>
                                                    <p className="text-[11px] font-bold text-slate-300 leading-relaxed uppercase tracking-wide">Significant Friction Detected in Primary Market Segment.</p>
                                                </div>
                                            )}
                                        </div>
                                    </div>
                                )}

                                {activeTab === "assets" && (
                                    <div className="space-y-8">
                                        <div className="space-y-6">
                                            <h4 className="text-[10px] font-black text-slate-600 uppercase tracking-[0.3em] flex items-center gap-3"><Users className="h-4 w-4" /> Tactical Segments</h4>
                                            {icps.length === 0 ? (
                                                <div className="p-8 rounded-3xl border border-dashed border-white/5 text-center">
                                                    <p className="text-[11px] font-bold text-slate-700 uppercase tracking-widest">No Intelligence Data</p>
                                                </div>
                                            ) : (
                                                <div className="space-y-3">
                                                    {icps.map(icp => (
                                                        <div key={icp.id} className="glass-card p-5 bg-white/[0.02] hover:bg-white/5 hover:border-brand-500/30 transition-all cursor-pointer group">
                                                            <div className="flex justify-between items-center mb-3">
                                                                <p className="text-[11px] font-black text-white uppercase group-hover:text-brand-400">{icp.segment_name}</p>
                                                                {icp.is_primary && <Sparkles className="h-3 w-3 text-amber-500 drop-shadow-[0_0_5px_rgba(245,158,11,0.5)]" />}
                                                            </div>
                                                            <p className="text-[10px] font-medium text-slate-500 line-clamp-2 leading-relaxed">{icp.primary_pain_points.join(" · ")}</p>
                                                        </div>
                                                    ))}
                                                </div>
                                            )}
                                        </div>

                                        <div className="space-y-6">
                                            <h4 className="text-[10px] font-black text-slate-600 uppercase tracking-[0.3em] flex items-center gap-3"><Layout className="h-4 w-4" /> System Core Assets</h4>
                                            {landingPage ? (
                                                <div className="glass-card p-6 border-emerald-500/20 bg-emerald-500/[0.03] group cursor-pointer relative overflow-hidden">
                                                    <div className="absolute top-0 right-0 p-4 opacity-5 group-hover:scale-125 transition-transform duration-700">
                                                        <Rocket className="h-16 w-16 text-emerald-500" />
                                                    </div>
                                                    <div className="flex items-center gap-3 mb-4">
                                                        <div className="h-8 w-8 rounded-xl bg-emerald-500/10 flex items-center justify-center"><Binary className="h-4 w-4 text-emerald-400" /></div>
                                                        <p className="text-xs font-black text-white uppercase">Landing Manifest v{landingPage.version}</p>
                                                    </div>
                                                    <p className="text-[10px] font-bold text-slate-500 mb-6 line-clamp-2 uppercase leading-relaxed tracking-wider">{landingPage.hero_section?.headline}</p>
                                                    <div className="grid grid-cols-2 gap-3">
                                                        <button
                                                            onClick={handleDownloadSchema}
                                                            className="py-3 rounded-xl bg-emerald-600/20 text-emerald-400 text-[10px] font-black uppercase tracking-[0.2em] hover:bg-emerald-600/30 transition-all border border-emerald-500/10"
                                                        >
                                                            DOWNLOAD
                                                        </button>
                                                        <button
                                                            onClick={handleQuickDeploy}
                                                            className="py-3 rounded-xl bg-brand-600/20 text-brand-400 text-[10px] font-black uppercase tracking-[0.2em] hover:bg-brand-600/30 transition-all border border-brand-500/10 flex items-center justify-center gap-2"
                                                        >
                                                            <Rocket className="h-3 w-3" /> DEPLOY
                                                        </button>
                                                    </div>
                                                </div>
                                            ) : (
                                                <div className="p-8 rounded-3xl border border-dashed border-white/5 text-center">
                                                    <p className="text-[11px] font-bold text-slate-700 uppercase tracking-widest">Assets Not Initialized</p>
                                                </div>
                                            )}
                                        </div>
                                    </div>
                                )}

                                {activeTab === "timeline" && (
                                    <div className="relative space-y-6">
                                        <div className="absolute left-[13px] top-2 bottom-2 w-px bg-white/[0.05]" />
                                        {events.map((ev, i) => (
                                            <div key={ev.id} className="relative pl-10 group">
                                                <div className="absolute left-0 top-1.5 h-7 w-7 rounded-full bg-surface-main border border-white/10 flex items-center justify-center z-10 group-hover:border-brand-500 transition-all">
                                                    <div className="h-2 w-2 rounded-full bg-brand-600" />
                                                </div>
                                                <p className="text-[11px] font-black text-white uppercase tracking-wider group-hover:text-brand-400 transition-colors mb-1">
                                                    {ev.event_type.replace(/_/g, " ")}
                                                </p>
                                                <div className="flex items-center gap-2 mb-2">
                                                    <p className="text-[9px] font-bold text-slate-500 uppercase tracking-widest">{ev.agent_name}</p>
                                                    <span className="text-[8px] font-black text-slate-700 tabular-nums">{new Date(ev.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                )}

                                {activeTab === "tasks" && (
                                    <div className="space-y-4">
                                        {tasks.map(t => (
                                            <div key={t.id} className="glass-card p-5 bg-white/[0.02] border border-white/5 hover:border-brand-500/20 transition-all">
                                                <div className="flex items-center justify-between mb-4">
                                                    <span className="text-[10px] font-black text-brand-400 uppercase tracking-[0.2em]">
                                                        {t.task_type.replace(/_/g, " ")}
                                                    </span>
                                                    <div className="flex items-center gap-2">
                                                        {t.status === "awaiting_review" && (
                                                            <div className="flex gap-1 mr-2">
                                                                <button
                                                                    onClick={() => project.goal_id && api.approveTask(project.goal_id, t.id).then(loadData)}
                                                                    className="p-1 px-2 bg-emerald-500/10 text-emerald-500 rounded text-[8px] font-black hover:bg-emerald-500/20"
                                                                >
                                                                    APPROVE
                                                                </button>
                                                                <button
                                                                    onClick={() => project.goal_id && api.rejectTask(project.goal_id, t.id).then(loadData)}
                                                                    className="p-1 px-2 bg-red-500/10 text-red-500 rounded text-[8px] font-black hover:bg-red-500/20"
                                                                >
                                                                    REJECT
                                                                </button>
                                                            </div>
                                                        )}
                                                        <StatusBadge status={t.status} />
                                                    </div>
                                                </div>
                                                <div className="flex items-center justify-between text-[10px] font-black text-slate-700 uppercase tracking-widest">
                                                    <span>Priority: {String(t.priority).padStart(2, '0')}</span>
                                                    <span>{new Date(t.created_at).toLocaleDateString()}</span>
                                                </div>
                                            </div>
                                        ))}
                                        {tasks.length === 0 && <p className="text-center py-20 text-[11px] font-bold text-slate-700 uppercase tracking-widest">Task Buffer Empty</p>}
                                    </div>
                                )}
                            </div>

                            {/* Panel Footer Meta */}
                            <div className="p-6 border-t border-white/[0.05] bg-white/[0.01]">
                                <div className="flex items-center gap-4 text-emerald-400/50">
                                    <ShieldCheck className="h-4 w-4" />
                                    <span className="text-[9px] font-black uppercase tracking-[0.2em]">Security Protocol Active</span>
                                </div>
                            </div>
                        </motion.div>
                    )}
                </AnimatePresence>
            </div>
        </AppSidebar>
    );
}

function PlusIcon(props: any) {
    return (
        <svg {...props} xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M5 12h14" /><path d="M12 5v14" /></svg>
    );
}

function ChatBubble({ msg, onEdit, onDelete }: { msg: Message, onEdit?: (id: string, text: string) => void, onDelete?: (id: string) => void }) {
    const isUser = msg.role === "user";
    const [editing, setEditing] = useState(false);
    const [editVal, setEditVal] = useState(msg.content);

    return (
        <motion.div
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            className={`flex gap-6 group ${isUser ? "flex-row-reverse" : "flex-row"}`}
        >
            <div className={`h-12 w-12 flex items-center justify-center rounded-2xl shrink-0 transition-all shadow-2xl ${isUser ? "bg-brand-600 shadow-brand-600/40" : "bg-white/[0.04] border border-white/10"}`}>
                {isUser ? <User className="h-6 w-6 text-white" /> : <Bot className="h-6 w-6 text-brand-400" />}
            </div>
            <div className={`flex flex-col relative gap-3 max-w-[80%] ${isUser ? "items-end text-right" : "items-start text-left"}`}>

                <div className={`relative px-8 py-6 rounded-[2rem] text-sm leading-relaxed shadow-3xl ${isUser ? "bg-brand-600 text-white rounded-tr-none" : "bg-white/[0.03] border border-white/[0.05] text-slate-200 rounded-tl-none backdrop-blur-3xl"}`}>
                    {editing ? (
                        <div className="flex flex-col gap-3 min-w-[300px]">
                            <textarea
                                className="bg-white/10 border border-white/20 rounded p-3 text-white w-full resize-none outline-none focus:border-brand-400/50"
                                rows={4}
                                value={editVal}
                                onChange={e => setEditVal(e.target.value)}
                            />
                            <div className="flex justify-end gap-2 text-xs">
                                <button className="bg-white/10 hover:bg-white/20 px-4 py-2 rounded-lg transition-colors" onClick={() => { setEditing(false); setEditVal(msg.content); }}>Cancel</button>
                                <button className="bg-brand-500 hover:bg-brand-400 text-white px-4 py-2 rounded-lg font-bold shadow-lg shadow-brand-500/20 transition-all font-bold" onClick={() => { onEdit?.(msg.id, editVal); setEditing(false); }}>Save</button>
                            </div>
                        </div>
                    ) : (
                        msg.isStreaming ? (
                            <div className="flex gap-2.5 h-5 items-center">
                                {[0, 1, 2].map(i => (
                                    <motion.div key={i} animate={{ opacity: [0.2, 1, 0.2] }} transition={{ repeat: Infinity, duration: 1.5, delay: i * 0.3 }} className="h-1.5 w-1.5 rounded-full bg-brand-400" />
                                ))}
                            </div>
                        ) : (
                            <ReactMarkdown className="prose prose-invert prose-sm max-w-none prose-p:mb-0 prose-headings:font-black prose-headings:uppercase prose-headings:tracking-tight prose-strong:text-brand-400 prose-code:text-brand-400 prose-code:bg-brand-600/10 prose-code:px-1.5 prose-code:rounded prose-pre:bg-black/40 prose-pre:border prose-pre:border-white/5">
                                {msg.content}
                            </ReactMarkdown>
                        )
                    )}
                </div>

                {!msg.isStreaming && !editing && (
                    <div className={`absolute top-1/2 -translate-y-1/2 flex items-center gap-2 opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap ${isUser ? "right-[calc(100%+16px)] flex-row-reverse" : "left-[calc(100%+16px)]"}`}>
                        {isUser && onEdit && (
                            <button onClick={() => { setEditing(true); setEditVal(msg.content); }} className="p-2 bg-white/5 hover:bg-white/10 rounded-xl text-slate-400 hover:text-white transition-colors" title="Edit message">
                                <Pencil className="h-4 w-4" />
                            </button>
                        )}
                        {onDelete && !msg.id.startsWith("temp-") && (
                            <button onClick={() => onDelete(msg.id)} className="p-2 bg-white/5 hover:bg-red-500/20 rounded-xl text-slate-400 hover:text-red-400 transition-colors" title="Delete message">
                                <Trash2 className="h-4 w-4" />
                            </button>
                        )}
                    </div>
                )}

                {msg.tool_calls && (
                    <div className="grid gap-2 w-full max-w-md">
                        {msg.tool_calls.map((tc, idx) => (
                            <div key={idx} className="bg-brand-600/5 border border-brand-500/20 rounded-2xl p-4 flex items-center justify-between group cursor-help hover:bg-brand-600/10 transition-all">
                                <div className="flex items-center gap-3">
                                    <div className="h-8 w-8 rounded-lg bg-brand-600 shadow-md shadow-brand-600/20 flex items-center justify-center">
                                        <Zap className="h-4 w-4 text-white" />
                                    </div>
                                    <span className="text-[10px] font-black text-white uppercase tracking-[0.2em]">
                                        EXEC: {tc.tool.replace(/_/g, " ")}
                                    </span>
                                </div>
                                <CheckCircle2 className="h-4 w-4 text-emerald-500 drop-shadow-[0_0_5px_rgba(16,185,129,0.5)]" />
                            </div>
                        ))}
                    </div>
                )}
                <span className="text-[9px] font-black text-slate-700 uppercase tracking-widest px-4 tabular-nums">SENT AT {new Date(msg.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}</span>
            </div>
        </motion.div>
    );
}
