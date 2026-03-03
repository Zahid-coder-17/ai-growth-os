"use client";

import { useState, FormEvent, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Plus, Trash2, Zap, Globe, Search, ArrowRight, Sparkles, Filter, Database, Cpu, Binary, Target, RefreshCw, AlertTriangle } from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import { validateIdea, ValidationResult } from "@/lib/api";
import Navbar from "@/components/Navbar";
import MetricsCard from "@/components/MetricsCard";
import CompetitorTable from "@/components/CompetitorTable";
import StrategyReport from "@/components/StrategyReport";

function InsightsSection({ insights }: { insights: string[] }) {
    const [expanded, setExpanded] = useState(false);
    if (!insights.length) return null;
    const shown = expanded ? insights : insights.slice(0, 3);

    return (
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="glass-card p-10 mt-8">
            <div className="flex items-center justify-between mb-8">
                <h2 className="text-xl font-black text-white uppercase tracking-tight flex items-center gap-3">
                    <Database className="h-5 w-5 text-brand-400" />
                    Neural Knowledge Archive
                </h2>
                <span className="text-[10px] font-black text-slate-700 uppercase tracking-widest">{insights.length} DATA CHUNKS SYNTHESIZED</span>
            </div>
            <div className="grid gap-4">
                {shown.map((chunk, i) => (
                    <motion.div
                        initial={{ opacity: 0, x: -10 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: i * 0.1 }}
                        key={i}
                        className="rounded-2xl border border-white/[0.05] bg-white/[0.01] p-5 text-xs text-slate-400 font-medium leading-loose italic"
                    >
                        "{chunk.substring(0, 300)}..."
                    </motion.div>
                ))}
            </div>
            {insights.length > 3 && (
                <button onClick={() => setExpanded(!expanded)}
                    className="mt-8 w-full py-3 rounded-xl border border-white/5 bg-white/5 text-[10px] font-black uppercase tracking-[0.2em] text-slate-500 hover:text-brand-400 hover:bg-white/10 transition-all">
                    {expanded ? "Collapse Archive" : `Expand ${insights.length - 3} Chunks`}
                </button>
            )}
        </motion.div>
    );
}

function ValidateInner() {
    const { user } = useAuth();

    const [idea, setIdea] = useState("");
    const [market, setMarket] = useState("");
    const [urls, setUrls] = useState<string[]>([""]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const [result, setResult] = useState<ValidationResult | null>(null);

    const addUrl = () => setUrls(u => [...u, ""]);
    const removeUrl = (i: number) => setUrls(u => u.filter((_, idx) => idx !== i));
    const setUrl = (i: number, v: string) => setUrls(u => u.map((u2, idx) => idx === i ? v : u2));
    const validUrls = () => urls.filter(u => u.trim().startsWith("http"));

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault();
        setError(""); setResult(null); setLoading(true);
        try {
            const { data } = await validateIdea({
                idea: idea.trim(),
                target_market: market.trim() || undefined,
                competitor_urls: validUrls(),
            });
            setResult(data);
            setTimeout(() => {
                document.getElementById("results")?.scrollIntoView({ behavior: "smooth" });
            }, 100);
        } catch (err: any) {
            setError(err?.response?.data?.detail || "Signal lost during synthesis. Verify local Ollama node.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-mesh pb-40">
            <Navbar />

            <main className="mx-auto max-w-5xl px-8 pt-32">
                {/* Hero Header */}
                <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="mb-16">
                    <div className="flex items-center gap-4 mb-3">
                        <div className="h-10 w-10 flex items-center justify-center rounded-xl bg-brand-600/20 border border-brand-500/20 text-brand-400 shadow-lg shadow-brand-600/5">
                            <Binary className="h-5 w-5" />
                        </div>
                        <span className="text-[10px] font-black uppercase tracking-[0.4em] text-brand-400">Intelligence Synthesis Engine</span>
                    </div>
                    <h1 className="text-4xl md:text-5xl font-black text-white uppercase tracking-tight mb-4">Market <span className="gradient-brand">Validation Suite</span></h1>
                    <p className="text-slate-500 font-bold text-xs uppercase tracking-widest leading-loose max-w-2xl">
                        Deploy neural probes into global market signals to validate strategic hypotheses.
                    </p>
                </motion.div>

                {/* ── Control Center Form ── */}
                <motion.form
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.2 }}
                    onSubmit={handleSubmit}
                    className="glass-card p-10 space-y-10 relative overflow-hidden"
                >
                    <div className="absolute top-0 right-0 p-10 opacity-5">
                        <Cpu className="h-32 w-32 text-white" />
                    </div>

                    <div className="relative z-10 grid gap-10">
                        {/* Idea */}
                        <div>
                            <label className="label">Primary Objective (Business Thesis)</label>
                            <textarea required value={idea} onChange={e => setIdea(e.target.value)}
                                rows={4} placeholder="Decipher your vision here..."
                                className="input-field resize-none py-5 leading-relaxed" />
                        </div>

                        {/* Two column layout for secondary inputs */}
                        <div className="grid md:grid-cols-2 gap-10">
                            {/* Target market */}
                            <div>
                                <label className="label">Operational Environment (Target Market)</label>
                                <input type="text" value={market} onChange={e => setMarket(e.target.value)}
                                    placeholder="e.g. Fintech / EU Context"
                                    className="input-field h-14" />
                            </div>

                            {/* Competitor URLs */}
                            <div>
                                <div className="mb-4 flex items-center justify-between">
                                    <label className="label mb-0">Competitor Signal Vectors</label>
                                    <button type="button" onClick={addUrl}
                                        className="btn-secondary px-3 py-1.5 text-[10px] group">
                                        <Plus className="h-3 w-3 transition-transform group-hover:rotate-90" /> Vector
                                    </button>
                                </div>
                                <div className="space-y-3">
                                    {urls.map((url, i) => (
                                        <div key={i} className="flex gap-3">
                                            <input type="text" value={url} onChange={e => setUrl(i, e.target.value)}
                                                placeholder="https://..." className="input-field h-12" />
                                            {urls.length > 1 && (
                                                <button type="button" onClick={() => removeUrl(i)}
                                                    className="h-12 w-12 shrink-0 glass-card-interactive flex items-center justify-center text-slate-700 hover:text-red-400 transition-all border-none">
                                                    <Trash2 className="h-4 w-4" />
                                                </button>
                                            )}
                                        </div>
                                    ))}
                                </div>
                            </div>
                        </div>
                    </div>

                    {error && (
                        <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} className="p-6 rounded-2xl bg-red-500/10 border border-red-500/20 text-xs font-bold text-red-100 uppercase tracking-widest leading-loose">
                            <div className="flex items-center gap-3 mb-2 text-red-500">
                                <AlertTriangle className="h-4 w-4" />
                                ERROR REPORTED
                            </div>
                            {error}
                        </motion.div>
                    )}

                    <div className="pt-6">
                        <button type="submit" disabled={loading || !idea.trim()} className="btn-primary w-full py-4 text-sm font-black uppercase tracking-[0.2em] shadow-2xl shadow-brand-600/20 group relative overflow-hidden">
                            {loading ? (
                                <div className="flex items-center gap-4">
                                    <RefreshCw className="h-5 w-5 animate-spin" />
                                    <span>SYNTHESIZING MARKET INTELLIGENCE...</span>
                                </div>
                            ) : (
                                <div className="flex items-center gap-4">
                                    <Zap className="h-5 w-5 transition-transform group-hover:scale-125 group-hover:drop-shadow-[0_0_8px_white]" />
                                    <span>INITIATE VALIDATION SEQUENCE</span>
                                </div>
                            )}
                        </button>
                        <p className="mt-4 text-center text-[10px] font-bold text-slate-700 uppercase tracking-[0.2em] animate-pulse">
                            Processing involves multi-agent RAG coordination · Estimated {loading ? '60s' : '90s'}
                        </p>
                    </div>
                </motion.form>

                {/* ── Results Container ── */}
                <div id="results" className="mt-32">
                    <AnimatePresence>
                        {result && (
                            <motion.div initial={{ opacity: 0, scale: 0.98 }} animate={{ opacity: 1, scale: 1 }} className="space-y-12">
                                <div className="flex items-center gap-8">
                                    <div className="h-px flex-1 bg-white/5" />
                                    <div className="flex items-center gap-4">
                                        <div className="h-2 w-2 rounded-full bg-brand-500 ring-4 ring-brand-500/20" />
                                        <span className="text-[10px] font-black text-white uppercase tracking-[0.4em]">Intelligence Report Generated</span>
                                    </div>
                                    <div className="h-px flex-1 bg-white/5" />
                                </div>

                                <div className="space-y-12 animate-slide-up">
                                    <MetricsCard metrics={result.metrics} />

                                    {result.competitor_analysis.length > 0 && (
                                        <div className="animate-slide-up delay-100">
                                            <CompetitorTable competitors={result.competitor_analysis} />
                                        </div>
                                    )}

                                    <div className="animate-slide-up delay-200">
                                        <InsightsSection insights={result.retrieved_insights} />
                                    </div>

                                    <div className="animate-slide-up delay-300">
                                        <StrategyReport report={result.strategy_report} />
                                    </div>
                                </div>

                                <div className="pt-20 text-center space-y-4">
                                    <div className="flex justify-center gap-8 text-[10px] font-bold text-slate-700 uppercase tracking-widest">
                                        <span>Job ID: {result.job_id}</span>
                                        {result.report_id && <span>Report ID: {result.report_id}</span>}
                                    </div>
                                    <p className="text-[10px] font-black text-brand-600/30 uppercase tracking-[0.5em]">End of Transmission</p>
                                </div>
                            </motion.div>
                        )}
                    </AnimatePresence>
                </div>
            </main>
        </div>
    );
}

export default function ValidatePage() {
    return <ValidateInner />;
}
