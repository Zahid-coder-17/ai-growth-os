"use client";

import { useState, FormEvent } from "react";
import { Users, Zap, Target, TrendingUp, Link2, Star } from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import Navbar from "@/components/Navbar";
import apiClient from "@/lib/api";

interface LeadChannel { channel: string; reason: string; score: number; }
interface CustomerSegment { name: string; description: string; estimated_size: string; accessibility: number; }
interface ICP { demographics: string; company_size: string; pain_points: string[]; goals: string[]; willingness_to_pay: string; }
interface LeadGenResult {
    icp?: ICP;
    lead_channels?: LeadChannel[];
    customer_segments?: CustomerSegment[];
    lead_magnets?: string[];
    outreach_strategy?: string;
    raw_response?: string;
    job_id?: string;
}

function ScoreBar({ score }: { score: number }) {
    const color = score >= 8 ? "bg-emerald-500" : score >= 6 ? "bg-yellow-500" : "bg-red-500";
    return (
        <div className="flex items-center gap-2">
            <div className="h-1.5 flex-1 rounded-full bg-surface-border">
                <div className={`h-1.5 rounded-full ${color} transition-all`} style={{ width: `${score * 10}%` }} />
            </div>
            <span className="text-xs font-bold text-white">{score}/10</span>
        </div>
    );
}

export default function LeadsPage() {
    const { user } = useAuth();
    const [idea, setIdea] = useState("");
    const [market, setMarket] = useState("");
    const [geo, setGeo] = useState("");
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const [result, setResult] = useState<LeadGenResult | null>(null);

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault();
        setError(""); setResult(null); setLoading(true);
        try {
            const { data } = await apiClient.post<LeadGenResult>("/api/v1/agents/leads", {
                idea: idea.trim(), target_market: market.trim(), geography: geo.trim(),
            });
            setResult(data);
            setTimeout(() => document.getElementById("results")?.scrollIntoView({ behavior: "smooth" }), 100);
        } catch (err: any) {
            const detail = err?.response?.data?.detail;
            setError(typeof detail === "string" ? detail : "Lead gen failed. Ensure Ollama is running.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <>
            <Navbar />
            <main className="mx-auto max-w-5xl px-6 py-10">
                <div className="mb-8 flex items-center gap-4">
                    <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-emerald-600 to-teal-600 shadow-lg">
                        <Users className="h-6 w-6 text-white" />
                    </div>
                    <div>
                        <h1 className="text-2xl font-bold text-white">Lead Generation <span className="gradient-text">Agent</span></h1>
                        <p className="text-sm text-slate-400">ICP · Channels · Segments · Lead Magnets · Acquisition Strategy</p>
                    </div>
                    <div className="ml-auto">
                        <span className={`rounded-full px-3 py-1 text-xs font-bold ${user?.plan === "pro" ? "bg-amber-500/20 text-amber-300" : "bg-brand-600/20 text-brand-400"}`}>
                            {user?.plan === "pro" ? "⚡ Pro — 50/mo" : "Free — 5/mo"}
                        </span>
                    </div>
                </div>

                {/* Form */}
                <form onSubmit={handleSubmit} className="glass-card p-6 space-y-4 mb-8">
                    <div>
                        <label className="label">Business Idea *</label>
                        <textarea required value={idea} onChange={e => setIdea(e.target.value)}
                            rows={2} placeholder="e.g. AI Quran memorization tracking app for Islamic school students"
                            className="input-field resize-none" />
                    </div>
                    <div className="grid gap-4 sm:grid-cols-2">
                        <div>
                            <label className="label">Target Market *</label>
                            <input required type="text" value={market} onChange={e => setMarket(e.target.value)}
                                placeholder="e.g. Islamic schools, Muslim parents" className="input-field" />
                        </div>
                        <div>
                            <label className="label">Geography <span className="normal-case font-normal text-slate-600">(optional)</span></label>
                            <input type="text" value={geo} onChange={e => setGeo(e.target.value)}
                                placeholder="e.g. South Asia, UK, USA" className="input-field" />
                        </div>
                    </div>
                    {error && <div className="rounded-lg border border-red-700/40 bg-red-900/20 px-4 py-3 text-sm text-red-400">{error}</div>}
                    <button type="submit" disabled={loading || !idea.trim() || !market.trim()} className="btn-primary w-full justify-center py-3">
                        {loading ? <><span className="spinner" /> Generating leads… ~30s</> : <><Zap className="h-4 w-4" /> Generate Lead Intelligence</>}
                    </button>
                </form>

                {/* Results */}
                {result && (
                    <div id="results" className="space-y-6 animate-fade-in">
                        <div className="flex items-center gap-3">
                            <div className="h-px flex-1 bg-surface-border" />
                            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Lead Intelligence Report</span>
                            <div className="h-px flex-1 bg-surface-border" />
                        </div>

                        {/* ICP */}
                        {result.icp && (
                            <div className="glass-card p-6">
                                <h2 className="mb-4 flex items-center gap-2 font-bold text-white"><Target className="h-5 w-5 text-emerald-400" /> Ideal Customer Profile</h2>
                                <div className="grid gap-4 sm:grid-cols-2">
                                    <div className="rounded-xl bg-surface-hover p-4 border border-surface-border">
                                        <p className="text-xs text-slate-500 font-semibold mb-1">DEMOGRAPHICS</p>
                                        <p className="text-sm text-slate-300">{result.icp.demographics}</p>
                                    </div>
                                    <div className="rounded-xl bg-surface-hover p-4 border border-surface-border">
                                        <p className="text-xs text-slate-500 font-semibold mb-1">COMPANY/USER SIZE</p>
                                        <p className="text-sm text-slate-300">{result.icp.company_size}</p>
                                    </div>
                                    <div className="rounded-xl bg-surface-hover p-4 border border-surface-border">
                                        <p className="text-xs text-slate-500 font-semibold mb-2">PAIN POINTS</p>
                                        <ul className="space-y-1">{(result.icp.pain_points || []).map((p: string, i: number) => <li key={i} className="text-sm text-slate-300 flex gap-2"><span className="text-red-400">✗</span>{p}</li>)}</ul>
                                    </div>
                                    <div className="rounded-xl bg-surface-hover p-4 border border-surface-border">
                                        <p className="text-xs text-slate-500 font-semibold mb-2">GOALS</p>
                                        <ul className="space-y-1">{(result.icp.goals || []).map((g: string, i: number) => <li key={i} className="text-sm text-slate-300 flex gap-2"><span className="text-emerald-400">✓</span>{g}</li>)}</ul>
                                    </div>
                                </div>
                                <div className="mt-3 rounded-xl bg-amber-500/10 border border-amber-500/20 px-4 py-3">
                                    <span className="text-xs font-bold text-amber-400">WILLINGNESS TO PAY: </span>
                                    <span className="text-sm text-slate-300">{result.icp.willingness_to_pay}</span>
                                </div>
                            </div>
                        )}

                        {/* Lead Channels */}
                        {result.lead_channels && (
                            <div className="glass-card p-6">
                                <h2 className="mb-4 flex items-center gap-2 font-bold text-white"><Link2 className="h-5 w-5 text-blue-400" /> Lead Channels</h2>
                                <div className="space-y-3">
                                    {(result.lead_channels as LeadChannel[]).map((ch: LeadChannel, i: number) => (
                                        <div key={i} className="rounded-xl border border-surface-border bg-surface-hover p-4">
                                            <div className="flex items-center justify-between mb-2">
                                                <span className="font-semibold text-white">{ch.channel}</span>
                                                <ScoreBar score={ch.score || 0} />
                                            </div>
                                            <p className="text-sm text-slate-400">{ch.reason}</p>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* Segments */}
                        {result.customer_segments && (
                            <div className="glass-card p-6">
                                <h2 className="mb-4 flex items-center gap-2 font-bold text-white"><TrendingUp className="h-5 w-5 text-purple-400" /> Customer Segments</h2>
                                <div className="grid gap-3 sm:grid-cols-3">
                                    {(result.customer_segments as CustomerSegment[]).map((seg: CustomerSegment, i: number) => (
                                        <div key={i} className="rounded-xl border border-surface-border bg-surface-hover p-4">
                                            <p className="font-semibold text-white mb-1">{seg.name}</p>
                                            <p className="text-xs text-slate-400 mb-2">{seg.description}</p>
                                            <div className="flex justify-between text-xs">
                                                <span className="text-emerald-400">{seg.estimated_size}</span>
                                                <span className="text-slate-500">Access: {seg.accessibility}/10</span>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* Lead Magnets + Strategy */}
                        {(result.lead_magnets?.length || result.outreach_strategy) && (
                            <div className="grid gap-4 sm:grid-cols-2">
                                {result.lead_magnets && result.lead_magnets.length > 0 && (
                                    <div className="glass-card p-5">
                                        <h2 className="mb-3 flex items-center gap-2 font-bold text-white text-sm"><Star className="h-4 w-4 text-amber-400" /> Lead Magnets</h2>
                                        <ul className="space-y-2">{result.lead_magnets.map((lm: string, i: number) => <li key={i} className="text-sm text-slate-300 flex gap-2"><span className="text-amber-400 shrink-0">→</span>{lm}</li>)}</ul>
                                    </div>
                                )}
                                {result.outreach_strategy && (
                                    <div className="glass-card p-5">
                                        <h2 className="mb-3 font-bold text-white text-sm">🎯 Outreach Strategy</h2>
                                        <p className="text-sm text-slate-300 leading-relaxed">{result.outreach_strategy}</p>
                                    </div>
                                )}
                            </div>
                        )}

                        {result.raw_response && (
                            <div className="glass-card p-5">
                                <p className="text-xs text-slate-500 mb-2 font-mono">Raw LLM Output (JSON parse failed)</p>
                                <pre className="text-xs text-slate-400 whitespace-pre-wrap">{result.raw_response}</pre>
                            </div>
                        )}
                        <p className="text-center text-xs text-slate-600">Job ID: {result.job_id}</p>
                    </div>
                )}
            </main>
        </>
    );
}
