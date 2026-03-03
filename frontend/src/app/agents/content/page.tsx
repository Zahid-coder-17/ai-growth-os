"use client";

import { useState, FormEvent } from "react";
import { FileText, Zap, BookOpen, Linkedin, Twitter, Search, Calendar, ChevronDown, ChevronUp } from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import Navbar from "@/components/Navbar";
import apiClient from "@/lib/api";

interface BlogTopic { title: string; keyword: string; outline: string[]; }
interface TwitterThread { title: string; hook: string; points: string[]; }
interface ContentResult {
    blog_topics?: BlogTopic[];
    linkedin_posts?: string[];
    twitter_threads?: TwitterThread[];
    seo_keywords?: string[];
    weekly_calendar?: string;
    raw_response?: string;
    job_id?: string;
}

const GOAL_OPTIONS = [
    { id: "awareness", label: "🌍 Brand Awareness" },
    { id: "leads", label: "🎯 Lead Generation" },
    { id: "sales", label: "💰 Direct Sales" },
    { id: "retention", label: "🔄 User Retention" },
];

function BlogCard({ topic, i }: { topic: BlogTopic; i: number }) {
    const [open, setOpen] = useState(false);
    return (
        <div className="rounded-xl border border-surface-border bg-surface-hover overflow-hidden">
            <button className="w-full flex items-start justify-between p-4 text-left" onClick={() => setOpen(o => !o)}>
                <div className="flex-1 min-w-0">
                    <p className="font-semibold text-white text-sm">{i + 1}. {topic.title}</p>
                    <p className="text-xs text-brand-400 mt-0.5">🔑 {topic.keyword}</p>
                </div>
                {open ? <ChevronUp className="h-4 w-4 text-slate-500 shrink-0 mt-0.5" /> : <ChevronDown className="h-4 w-4 text-slate-500 shrink-0 mt-0.5" />}
            </button>
            {open && (
                <div className="px-4 pb-4 border-t border-surface-border pt-3">
                    <p className="text-xs text-slate-500 font-semibold mb-2 uppercase">Outline</p>
                    <ol className="space-y-1">{(topic.outline || []).map((point: string, j: number) => (
                        <li key={j} className="text-xs text-slate-400 flex gap-2">
                            <span className="text-brand-400 shrink-0">{j + 1}.</span>{point}
                        </li>
                    ))}</ol>
                </div>
            )}
        </div>
    );
}

function ThreadCard({ thread }: { thread: TwitterThread }) {
    const [open, setOpen] = useState(false);
    return (
        <div className="rounded-xl border border-surface-border bg-surface-hover overflow-hidden">
            <button className="w-full flex items-start justify-between p-4 text-left" onClick={() => setOpen(o => !o)}>
                <div>
                    <p className="font-semibold text-white text-sm">🧵 {thread.title}</p>
                    <p className="text-xs text-slate-400 mt-1 line-clamp-1">{thread.hook}</p>
                </div>
                {open ? <ChevronUp className="h-4 w-4 text-slate-500 shrink-0 mt-0.5" /> : <ChevronDown className="h-4 w-4 text-slate-500 shrink-0 mt-0.5" />}
            </button>
            {open && (
                <div className="px-4 pb-4 border-t border-surface-border pt-3 space-y-2">
                    <div className="rounded-lg bg-brand-600/10 border border-brand-600/20 p-3">
                        <p className="text-xs text-brand-400 font-bold mb-1">Tweet 1 (Hook)</p>
                        <p className="text-sm text-white">"{thread.hook}"</p>
                    </div>
                    {(thread.points || []).map((point: string, i: number) => (
                        <div key={i} className="rounded-lg bg-surface-card border border-surface-border p-3">
                            <p className="text-xs text-slate-500 mb-1">Tweet {i + 2}</p>
                            <p className="text-sm text-slate-300">{point}</p>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}

export default function ContentPage() {
    const { user } = useAuth();
    const [idea, setIdea] = useState("");
    const [market, setMarket] = useState("");
    const [goals, setGoals] = useState<string[]>(["awareness", "leads"]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const [result, setResult] = useState<ContentResult | null>(null);

    const toggleGoal = (id: string) => setGoals((g: string[]) =>
        g.includes(id) ? g.filter((x: string) => x !== id) : [...g, id]
    );

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault();
        setError(""); setResult(null); setLoading(true);
        try {
            const { data } = await apiClient.post<ContentResult>("/api/v1/agents/content", {
                idea: idea.trim(), target_market: market.trim(), goals,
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
                    <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-orange-600 to-amber-600 shadow-lg">
                        <FileText className="h-6 w-6 text-white" />
                    </div>
                    <div>
                        <h1 className="text-2xl font-bold text-white">Content Strategy <span className="gradient-text">Agent</span></h1>
                        <p className="text-sm text-slate-400">Blog · LinkedIn · Twitter Threads · SEO Keywords · Weekly Calendar</p>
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
                            rows={2} placeholder="e.g. AI Quran memorization app for Islamic school students"
                            className="input-field resize-none" />
                    </div>
                    <div>
                        <label className="label">Target Market *</label>
                        <input required type="text" value={market} onChange={e => setMarket(e.target.value)}
                            placeholder="e.g. Muslim parents, Islamic schools globally" className="input-field" />
                    </div>
                    <div>
                        <label className="label">Marketing Goals (select all that apply)</label>
                        <div className="flex flex-wrap gap-2 mt-1">
                            {GOAL_OPTIONS.map(({ id, label }) => (
                                <button key={id} type="button" onClick={() => toggleGoal(id)}
                                    className={`rounded-xl border px-3 py-2 text-sm font-medium transition-all ${goals.includes(id)
                                            ? "border-orange-500/50 bg-orange-500/20 text-orange-300"
                                            : "border-surface-border bg-surface-hover text-slate-400 hover:border-slate-500 hover:text-white"
                                        }`}>
                                    {label}
                                </button>
                            ))}
                        </div>
                    </div>
                    {error && <div className="rounded-lg border border-red-700/40 bg-red-900/20 px-4 py-3 text-sm text-red-400">{error}</div>}
                    <button type="submit" disabled={loading || !idea.trim() || !market.trim() || goals.length === 0}
                        className="btn-primary w-full justify-center py-3">
                        {loading ? <><span className="spinner" /> Building content plan… ~45s</> : <><Zap className="h-4 w-4" /> Generate Content Strategy</>}
                    </button>
                </form>

                {/* Results */}
                {result && (
                    <div id="results" className="space-y-6 animate-fade-in">
                        <div className="flex items-center gap-3">
                            <div className="h-px flex-1 bg-surface-border" />
                            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">30-Day Content Strategy</span>
                            <div className="h-px flex-1 bg-surface-border" />
                        </div>

                        {/* SEO Keywords */}
                        {result.seo_keywords && result.seo_keywords.length > 0 && (
                            <div className="glass-card p-6">
                                <h2 className="mb-4 flex items-center gap-2 font-bold text-white"><Search className="h-5 w-5 text-emerald-400" /> SEO Keywords ({result.seo_keywords.length})</h2>
                                <div className="flex flex-wrap gap-2">
                                    {result.seo_keywords.map((kw: string, i: number) => (
                                        <span key={i} className="rounded-full border border-emerald-600/30 bg-emerald-600/10 px-3 py-1 text-xs font-medium text-emerald-300">
                                            {kw}
                                        </span>
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* Blog Topics */}
                        {result.blog_topics && result.blog_topics.length > 0 && (
                            <div className="glass-card p-6">
                                <h2 className="mb-4 flex items-center gap-2 font-bold text-white"><BookOpen className="h-5 w-5 text-orange-400" /> Blog Topics (click to expand outline)</h2>
                                <div className="space-y-2">
                                    {(result.blog_topics as BlogTopic[]).map((topic: BlogTopic, i: number) => (
                                        <BlogCard key={i} topic={topic} i={i} />
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* LinkedIn + Twitter Grid */}
                        <div className="grid gap-6 sm:grid-cols-2">
                            {result.linkedin_posts && result.linkedin_posts.length > 0 && (
                                <div className="glass-card p-6">
                                    <h2 className="mb-4 flex items-center gap-2 font-bold text-white"><Linkedin className="h-5 w-5 text-blue-400" /> LinkedIn Post Hooks</h2>
                                    <div className="space-y-3">
                                        {result.linkedin_posts.map((post: string, i: number) => (
                                            <div key={i} className="rounded-xl border border-surface-border bg-surface-hover p-3">
                                                <p className="text-xs text-slate-500 mb-1">Post {i + 1}</p>
                                                <p className="text-sm text-slate-300 leading-relaxed">{post}</p>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}
                            {result.twitter_threads && result.twitter_threads.length > 0 && (
                                <div className="glass-card p-6">
                                    <h2 className="mb-4 flex items-center gap-2 font-bold text-white"><Twitter className="h-5 w-5 text-sky-400" /> Twitter Threads</h2>
                                    <div className="space-y-2">
                                        {(result.twitter_threads as TwitterThread[]).map((t: TwitterThread, i: number) => (
                                            <ThreadCard key={i} thread={t} />
                                        ))}
                                    </div>
                                </div>
                            )}
                        </div>

                        {/* Weekly Calendar */}
                        {result.weekly_calendar && (
                            <div className="glass-card p-6">
                                <h2 className="mb-3 flex items-center gap-2 font-bold text-white"><Calendar className="h-5 w-5 text-amber-400" /> Weekly Content Calendar</h2>
                                <p className="text-sm text-slate-300 leading-relaxed">{result.weekly_calendar}</p>
                            </div>
                        )}

                        {result.raw_response && (
                            <div className="glass-card p-5">
                                <p className="text-xs text-slate-500 mb-2 font-mono">Raw LLM Output</p>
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
