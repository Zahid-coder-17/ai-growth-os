"use client";

import { motion } from "framer-motion";
import { Building2, DollarSign, Tag, ExternalLink, ShieldCheck, Zap, Layers, Binary } from "lucide-react";
import type { CompetitorData } from "@/lib/api";

function Pill({ children, color = "border-white/5 bg-white/[0.03] text-slate-400" }: { children: React.ReactNode; color?: string }) {
    return (
        <span className={`inline-block rounded-xl border px-3 py-1 text-[10px] font-black uppercase tracking-widest leading-none ${color}`}>
            {children}
        </span>
    );
}

function CompetitorRow({ c, index }: { c: CompetitorData; index: number }) {
    const domain = (() => {
        try { return new URL(c.url).hostname.replace("www.", ""); }
        catch { return c.url; }
    })();

    return (
        <motion.div
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: index * 0.1 }}
            className="group glass-card-interactive p-8 flex flex-col h-full relative overflow-hidden"
        >
            <div className="absolute top-0 right-0 p-6 opacity-5 group-hover:scale-110 transition-transform">
                <Building2 className="h-16 w-16" />
            </div>

            <div className="mb-8 flex items-center justify-between">
                <div className="flex items-center gap-4">
                    <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-600/10 border border-brand-500/20 shadow-lg shadow-brand-600/5 group-hover:bg-brand-600 group-hover:text-white transition-all">
                        <Binary className="h-5 w-5" />
                    </div>
                    <div>
                        <span className="text-sm font-black text-white uppercase tracking-tight">{domain}</span>
                        <div className="flex items-center gap-2 mt-0.5">
                            <ShieldCheck className="h-3 w-3 text-emerald-500" />
                            <span className="text-[8px] font-black text-slate-600 uppercase tracking-widest">SIGNAL VERIFIED</span>
                        </div>
                    </div>
                </div>
                <a href={c.url} target="_blank" rel="noopener noreferrer"
                    className="h-10 w-10 flex items-center justify-center rounded-xl bg-white/[0.03] border border-white/5 text-slate-600 hover:text-brand-400 hover:border-brand-500/20 transition-all">
                    <ExternalLink className="h-4 w-4" />
                </a>
            </div>

            <div className="space-y-8 flex-1">
                {c.features.length > 0 && (
                    <div className="space-y-3">
                        <p className="flex items-center gap-2 text-[9px] font-black uppercase tracking-[0.2em] text-slate-700">
                            <Layers className="h-3 w-3" /> Core Capabilities
                        </p>
                        <div className="flex flex-wrap gap-2">
                            {c.features.slice(0, 5).map((f, i) => (
                                <Pill key={i}>{f.slice(0, 30)}</Pill>
                            ))}
                        </div>
                    </div>
                )}

                <div className="grid grid-cols-2 gap-6">
                    {c.pricing_mentions.length > 0 && (
                        <div className="space-y-3">
                            <p className="flex items-center gap-2 text-[9px] font-black uppercase tracking-[0.2em] text-slate-700">
                                <DollarSign className="h-3 w-3" /> Monetization
                            </p>
                            <div className="flex flex-wrap gap-2">
                                {c.pricing_mentions.map((p, i) => (
                                    <Pill key={i} color="border-emerald-500/20 bg-emerald-500/5 text-emerald-400">{p}</Pill>
                                ))}
                            </div>
                        </div>
                    )}

                    {c.positioning_keywords.length > 0 && (
                        <div className="space-y-3">
                            <p className="flex items-center gap-2 text-[9px] font-black uppercase tracking-[0.2em] text-slate-700">
                                <Zap className="h-3 w-3" /> Vectors
                            </p>
                            <div className="flex flex-wrap gap-2">
                                {c.positioning_keywords.map((kw, i) => (
                                    <Pill key={i} color="border-brand-500/20 bg-brand-600/5 text-brand-400">{kw}</Pill>
                                ))}
                            </div>
                        </div>
                    )}
                </div>
            </div>

            <div className="mt-8 pt-6 border-t border-white/[0.03] flex justify-between items-center opacity-30">
                <span className="text-[8px] font-black uppercase tracking-[0.3em] text-slate-500">Node ID: {index.toString().padStart(3, '0')}</span>
                <span className="text-[8px] font-black uppercase tracking-[0.3em] text-slate-500">RAG DEPTH: 100%</span>
            </div>
        </motion.div>
    );
}

export default function CompetitorTable({ competitors }: { competitors: CompetitorData[] }) {
    if (!competitors.length) return null;

    return (
        <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="glass-card p-10 relative overflow-hidden"
        >
            <div className="mb-10 flex items-center justify-between">
                <div className="flex items-center gap-4">
                    <div className="h-10 w-10 flex items-center justify-center rounded-xl bg-brand-600/20 border border-brand-500/20 text-brand-400">
                        <Building2 className="h-5 w-5" />
                    </div>
                    <h2 className="text-xl font-black text-white uppercase tracking-tight">Reverse-Engineered Competitors</h2>
                </div>
                <div className="flex flex-col items-end">
                    <span className="text-[10px] font-black text-emerald-400 uppercase tracking-widest">{competitors.length} NODES IDENTIFIED</span>
                    <span className="text-[8px] font-black text-slate-700 uppercase tracking-widest mt-1">REAL-TIME INDEXING ACTIVE</span>
                </div>
            </div>

            <div className="grid gap-6 lg:grid-cols-2">
                {competitors.map((c, i) => <CompetitorRow key={c.url} c={c} index={i} />)}
            </div>
        </motion.div>
    );
}
