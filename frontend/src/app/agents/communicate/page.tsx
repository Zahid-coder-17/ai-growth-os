"use client";

import { useState, FormEvent } from "react";
import { MessageSquare, Zap, Mail, Linkedin, Twitter, MessageCircle, Rocket } from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import Navbar from "@/components/Navbar";
import apiClient from "@/lib/api";

interface CommunicationResult {
    subject?: string; hook?: string; body?: string;
    cta?: string; follow_up?: string; social_post?: string;
    raw_response?: string; job_id?: string;
}

const CHANNELS = [
    { id: "email", label: "Cold Email", icon: Mail },
    { id: "linkedin", label: "LinkedIn", icon: Linkedin },
    { id: "twitter", label: "Twitter DM", icon: Twitter },
    { id: "cold_dm", label: "Cold DM", icon: MessageCircle },
    { id: "product_hunt", label: "Product Hunt", icon: Rocket },
];
const TONES = [
    { id: "professional", label: "Professional" },
    { id: "casual", label: "Casual" },
    { id: "friendly", label: "Friendly" },
    { id: "urgent", label: "Urgent" },
];

function CopyButton({ text }: { text: string }) {
    const [copied, setCopied] = useState(false);
    const copy = () => { navigator.clipboard.writeText(text); setCopied(true); setTimeout(() => setCopied(false), 2000); };
    return (
        <button onClick={copy} className="text-xs text-brand-400 hover:text-brand-300 transition-colors">
            {copied ? "✓ Copied" : "Copy"}
        </button>
    );
}

export default function CommunicatePage() {
    const { user } = useAuth();
    const [idea, setIdea] = useState("");
    const [audience, setAudience] = useState("");
    const [channel, setChannel] = useState("email");
    const [tone, setTone] = useState("professional");
    const [painPoint, setPainPoint] = useState("");
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const [result, setResult] = useState<CommunicationResult | null>(null);

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault();
        setError(""); setResult(null); setLoading(true);
        try {
            const { data } = await apiClient.post<CommunicationResult>("/api/v1/agents/communicate", {
                idea: idea.trim(), target_audience: audience.trim(),
                channel, tone, pain_point: painPoint.trim(),
            });
            setResult(data);
            setTimeout(() => document.getElementById("results")?.scrollIntoView({ behavior: "smooth" }), 100);
        } catch (err: any) {
            const detail = err?.response?.data?.detail;
            setError(typeof detail === "string" ? detail : "Failed. Ensure Ollama is running.");
        } finally { setLoading(false); }
    };

    return (
        <>
            <Navbar />
            <main className="mx-auto max-w-5xl px-6 py-10">
                <div className="mb-8 flex items-center gap-4">
                    <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-blue-600 to-cyan-600 shadow-lg">
                        <MessageSquare className="h-6 w-6 text-white" />
                    </div>
                    <div>
                        <h1 className="text-2xl font-bold text-white">Communication <span className="gradient-text">Agent</span></h1>
                        <p className="text-sm text-slate-400">Cold Email · LinkedIn · Twitter DM · Follow-up · Social Post</p>
                    </div>
                    <div className="ml-auto">
                        <span className={`rounded-full px-3 py-1 text-xs font-bold ${user?.plan === "pro" ? "bg-amber-500/20 text-amber-300" : "bg-brand-600/20 text-brand-400"}`}>
                            {user?.plan === "pro" ? "⚡ Pro — 50/mo" : "Free — 5/mo"}
                        </span>
                    </div>
                </div>

                {/* Form */}
                <form onSubmit={handleSubmit} className="glass-card p-6 space-y-5 mb-8">
                    <div>
                        <label className="label">Business Idea *</label>
                        <textarea required value={idea} onChange={e => setIdea(e.target.value)}
                            rows={2} placeholder="e.g. AI Quran memorization app for Islamic schools"
                            className="input-field resize-none" />
                    </div>
                    <div>
                        <label className="label">Target Audience *</label>
                        <input required type="text" value={audience} onChange={e => setAudience(e.target.value)}
                            placeholder="e.g. School principals in the UK" className="input-field" />
                    </div>

                    {/* Channel selector */}
                    <div>
                        <label className="label">Channel</label>
                        <div className="flex flex-wrap gap-2">
                            {CHANNELS.map(({ id, label, icon: Icon }) => (
                                <button key={id} type="button" onClick={() => setChannel(id)}
                                    className={`flex items-center gap-1.5 rounded-xl border px-3 py-2 text-sm font-medium transition-all ${channel === id
                                            ? "border-blue-500/50 bg-blue-500/20 text-blue-300"
                                            : "border-surface-border bg-surface-hover text-slate-400 hover:border-slate-500 hover:text-white"
                                        }`}>
                                    <Icon className="h-3.5 w-3.5" />{label}
                                </button>
                            ))}
                        </div>
                    </div>

                    {/* Tone selector */}
                    <div>
                        <label className="label">Tone</label>
                        <div className="flex flex-wrap gap-2">
                            {TONES.map(({ id, label }) => (
                                <button key={id} type="button" onClick={() => setTone(id)}
                                    className={`rounded-xl border px-3 py-2 text-sm font-medium transition-all ${tone === id
                                            ? "border-brand-500/50 bg-brand-500/20 text-brand-300"
                                            : "border-surface-border bg-surface-hover text-slate-400 hover:border-slate-500 hover:text-white"
                                        }`}>
                                    {label}
                                </button>
                            ))}
                        </div>
                    </div>

                    <div>
                        <label className="label">Key Pain Point <span className="normal-case font-normal text-slate-600">(optional — improves personalization)</span></label>
                        <input type="text" value={painPoint} onChange={e => setPainPoint(e.target.value)}
                            placeholder="e.g. Students forget Quran verses within weeks" className="input-field" />
                    </div>

                    {error && <div className="rounded-lg border border-red-700/40 bg-red-900/20 px-4 py-3 text-sm text-red-400">{error}</div>}
                    <button type="submit" disabled={loading || !idea.trim() || !audience.trim()} className="btn-primary w-full justify-center py-3">
                        {loading ? <><span className="spinner" /> Drafting outreach copy… ~30s</> : <><Zap className="h-4 w-4" /> Generate Outreach Copy</>}
                    </button>
                </form>

                {/* Results */}
                {result && (
                    <div id="results" className="space-y-4 animate-fade-in">
                        <div className="flex items-center gap-3">
                            <div className="h-px flex-1 bg-surface-border" />
                            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Generated Copy</span>
                            <div className="h-px flex-1 bg-surface-border" />
                        </div>

                        {/* Main message */}
                        <div className="glass-card p-6">
                            {result.subject && (
                                <div className="mb-4 rounded-xl bg-surface-hover border border-surface-border p-4">
                                    <div className="flex items-center justify-between mb-1">
                                        <span className="text-xs font-bold text-slate-500 uppercase">Subject Line</span>
                                        <CopyButton text={result.subject} />
                                    </div>
                                    <p className="font-semibold text-white">{result.subject}</p>
                                </div>
                            )}
                            {result.hook && (
                                <div className="mb-4 rounded-xl bg-brand-600/10 border border-brand-600/20 p-4">
                                    <div className="flex items-center justify-between mb-1">
                                        <span className="text-xs font-bold text-brand-400 uppercase">Opening Hook</span>
                                        <CopyButton text={result.hook} />
                                    </div>
                                    <p className="text-slate-200 italic">"{result.hook}"</p>
                                </div>
                            )}
                            {result.body && (
                                <div className="mb-4">
                                    <div className="flex items-center justify-between mb-2">
                                        <span className="text-xs font-bold text-slate-500 uppercase">Message Body</span>
                                        <CopyButton text={result.body} />
                                    </div>
                                    <div className="rounded-xl border border-surface-border bg-surface-hover p-4 text-sm text-slate-300 leading-relaxed whitespace-pre-line">
                                        {result.body}
                                    </div>
                                </div>
                            )}
                            {result.cta && (
                                <div className="rounded-xl bg-emerald-500/10 border border-emerald-500/20 p-4">
                                    <div className="flex items-center justify-between mb-1">
                                        <span className="text-xs font-bold text-emerald-400 uppercase">Call to Action</span>
                                        <CopyButton text={result.cta} />
                                    </div>
                                    <p className="font-semibold text-white">{result.cta}</p>
                                </div>
                            )}
                        </div>

                        {/* Follow-up + Social post */}
                        <div className="grid gap-4 sm:grid-cols-2">
                            {result.follow_up && (
                                <div className="glass-card p-5">
                                    <div className="flex items-center justify-between mb-2">
                                        <h3 className="text-sm font-bold text-white">📅 Follow-up (Day 7)</h3>
                                        <CopyButton text={result.follow_up} />
                                    </div>
                                    <p className="text-sm text-slate-400 leading-relaxed">{result.follow_up}</p>
                                </div>
                            )}
                            {result.social_post && (
                                <div className="glass-card p-5">
                                    <div className="flex items-center justify-between mb-2">
                                        <h3 className="text-sm font-bold text-white">📣 Social Post</h3>
                                        <CopyButton text={result.social_post} />
                                    </div>
                                    <p className="text-sm text-slate-400 leading-relaxed">{result.social_post}</p>
                                </div>
                            )}
                        </div>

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
