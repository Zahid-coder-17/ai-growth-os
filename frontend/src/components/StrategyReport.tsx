"use client";

import ReactMarkdown from "react-markdown";
import { FileText, Sparkles, Binary, Orbit, ShieldCheck } from "lucide-react";
import { motion } from "framer-motion";

export default function StrategyReport({ report }: { report: string }) {
    return (
        <motion.div
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            className="glass-card p-12 relative overflow-hidden"
        >
            <div className="absolute top-0 right-0 p-12 opacity-5 pointer-events-none">
                <Orbit className="h-40 w-40 animate-spin-slow" />
            </div>

            <div className="mb-12 flex flex-col md:flex-row md:items-center justify-between gap-6">
                <div className="flex items-center gap-5">
                    <div className="h-14 w-14 flex items-center justify-center rounded-[1.25rem] bg-brand-600 shadow-2xl shadow-brand-600/40 text-white">
                        <FileText className="h-7 w-7" />
                    </div>
                    <div>
                        <h2 className="text-2xl font-black text-white uppercase tracking-tight">Strategic Synthesis</h2>
                        <div className="flex items-center gap-3 mt-1">
                            <span className="text-[10px] font-black text-brand-400 uppercase tracking-[0.3em]">AI Intelligence Unit</span>
                            <div className="h-1 w-1 rounded-full bg-slate-800" />
                            <span className="text-[10px] font-black text-slate-600 uppercase tracking-widest">v2.1 QUANTUM REASONING</span>
                        </div>
                    </div>
                </div>

                <div className="flex items-center gap-4 bg-white/[0.03] border border-white/5 rounded-2xl px-5 py-3">
                    <div className="flex flex-col items-end">
                        <span className="text-[8px] font-black text-slate-700 uppercase tracking-widest">SOURCE RELIABILITY</span>
                        <span className="text-[10px] font-black text-emerald-400">98.4% CONFIDENCE</span>
                    </div>
                    <div className="h-8 w-px bg-white/10" />
                    <ShieldCheck className="h-5 w-5 text-emerald-500" />
                </div>
            </div>

            <div className="relative z-10">
                <div className="prose prose-invert prose-sm max-w-none 
                    prose-p:text-slate-400 prose-p:leading-loose prose-p:mb-6 
                    prose-headings:text-white prose-headings:font-black prose-headings:uppercase prose-headings:tracking-tighter prose-headings:mt-12 prose-headings:mb-6
                    prose-strong:text-brand-400 prose-strong:font-black
                    prose-ul:list-disc prose-ul:pl-6 prose-ul:mb-8
                    prose-li:text-slate-400 prose-li:mb-2
                    prose-blockquote:border-l-brand-600 prose-blockquote:bg-brand-600/5 prose-blockquote:p-6 prose-blockquote:rounded-r-2xl prose-blockquote:italic
                    prose-code:text-brand-400 prose-code:bg-brand-600/10 prose-code:px-1.5 prose-code:rounded
                    prose-hr:border-white/5
                ">
                    <ReactMarkdown>{report}</ReactMarkdown>
                </div>
            </div>

            <div className="mt-20 pt-10 border-t border-white/5 flex flex-col md:flex-row items-center justify-between gap-10">
                <div className="flex items-center gap-8">
                    <div className="flex items-center gap-2 text-[9px] font-black text-slate-700 uppercase tracking-widest">
                        <Binary className="h-4 w-4" />
                        SYNTHETIC LOGIC APPLIED
                    </div>
                    <div className="flex items-center gap-2 text-[9px] font-black text-slate-700 uppercase tracking-widest">
                        <Sparkles className="h-4 w-4" />
                        NOISY SIGNAL FILTERED
                    </div>
                </div>
                <div className="text-[8px] font-black text-slate-800 uppercase tracking-[0.4em]">
                    End of Report Transmission
                </div>
            </div>
        </motion.div>
    );
}
