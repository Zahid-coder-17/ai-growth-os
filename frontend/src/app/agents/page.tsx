"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { Brain, Users, MessageSquare, FileText, ArrowRight, Zap, Target, Binary, Orbit, Cpu, Rocket } from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import Navbar from "@/components/Navbar";

const AGENTS = [
    {
        id: "validate",
        icon: Brain,
        color: "brand",
        accent: "text-brand-400",
        name: "Market Intelligence",
        tagline: "Neural validation with real market data",
        description:
            "Full RAG pipeline: Reddit scraping, competitor reverse engineering, ML scoring, and Qwen LLM strategic reasoning.",
        href: "/validate",
        badge: "Mission Core",
    },
    {
        id: "leads",
        icon: Users,
        color: "emerald",
        accent: "text-emerald-400",
        name: "Lead Generation",
        tagline: "Identify target entities and build pipeline",
        description:
            "Self-evolves ICP, channel scores, customer segments, lead magnets, and a first-100-customers acquisition strategy.",
        href: "/agents/leads",
        badge: "Vector Active",
    },
    {
        id: "communicate",
        icon: MessageSquare,
        color: "cyan",
        accent: "text-cyan-400",
        name: "Communication Agent",
        tagline: "Synchronize outreach across all channels",
        description:
            "Synthesizes personalized cold emails, LinkedIn messages, Twitter DMs, and follow-up sequences with hyper-targeted tone.",
        href: "/agents/communicate",
        badge: "Signal Pulse",
    },
    {
        id: "content",
        icon: FileText,
        color: "amber",
        accent: "text-amber-400",
        name: "Content Strategy",
        tagline: "Plan content calendars and SEO vectors",
        description:
            "30-day autonomous content architecture: blog outlines, LinkedIn hooks, Twitter threads, and global SEO keywords.",
        href: "/agents/content",
        badge: "Structure Ready",
    },
];

export default function AgentsPage() {
    const { user } = useAuth();

    return (
        <div className="min-h-screen bg-surface-main pb-40">
            <Navbar />

            <main className="mx-auto max-w-6xl px-8 pt-32">
                {/* Header Context */}
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="mb-20 text-center"
                >
                    <div className="mb-6 inline-flex items-center gap-3 rounded-full border border-brand-500/20 bg-brand-600/10 px-5 py-2 shadow-lg shadow-brand-600/5">
                        <Cpu className="h-4 w-4 text-brand-400" />
                        <span className="text-[10px] font-black uppercase tracking-[0.4em] text-brand-400">Agent Deployment Hub</span>
                    </div>
                    <h1 className="text-5xl md:text-6xl font-black text-white uppercase tracking-tighter mb-6">
                        Neural <span className="gradient-brand">Growth Stack</span>
                    </h1>
                    <p className="text-xs font-bold text-slate-500 uppercase tracking-widest leading-loose max-w-2xl mx-auto">
                        Coordinated multi-agent clusters designed for autonomous market penetration and rapid scaling.
                    </p>
                </motion.div>

                {/* Agent Deployment Grid */}
                <div className="grid gap-8 md:grid-cols-2">
                    {AGENTS.map((agent, i) => {
                        const Icon = agent.icon;
                        return (
                            <motion.div
                                key={agent.id}
                                initial={{ opacity: 0, scale: 0.98 }}
                                animate={{ opacity: 1, scale: 1 }}
                                transition={{ delay: i * 0.1 }}
                                className="glass-card-interactive group relative overflow-hidden p-10 flex flex-col items-start"
                            >
                                <div className="absolute top-0 right-0 p-8 opacity-5 group-hover:scale-125 transition-transform duration-700">
                                    <Icon className="h-32 w-32 text-white" />
                                </div>

                                {/* Status Badge */}
                                <div className="absolute right-6 top-6 flex items-center gap-2 px-3 py-1 rounded-full bg-white/[0.03] border border-white/10">
                                    <div className="h-1 w-1 rounded-full bg-emerald-500 shadow-[0_0_5px_var(--emerald-400)]" />
                                    <span className="text-[8px] font-black text-white uppercase tracking-widest">{agent.badge}</span>
                                </div>

                                {/* Icon Context */}
                                <div className="mb-8 h-16 w-16 flex items-center justify-center rounded-2xl bg-white/[0.03] border border-white/10 text-white shadow-2xl transition-all group-hover:bg-brand-600 group-hover:border-brand-500 group-hover:translate-x-1 group-hover:-translate-y-1">
                                    <Icon className="h-8 w-8 transition-transform group-hover:scale-110" />
                                </div>

                                {/* Content Architecture */}
                                <div className="relative z-10 space-y-4 mb-10 flex-1">
                                    <h2 className="text-2xl font-black text-white uppercase tracking-tight">{agent.name}</h2>
                                    <p className={`text-[10px] font-black uppercase tracking-widest ${agent.accent}`}>{agent.tagline}</p>
                                    <p className="text-xs font-medium text-slate-500 leading-loose max-w-sm line-clamp-3">{agent.description}</p>
                                </div>

                                {/* Launcher */}
                                <Link
                                    href={agent.href}
                                    className="relative z-10 flex items-center gap-4 text-[10px] font-black text-white uppercase tracking-[0.3em] group/btn"
                                >
                                    <div className="h-12 w-12 rounded-xl border border-white/10 flex items-center justify-center group-hover/btn:bg-brand-600 group-hover/btn:border-brand-500 transition-all">
                                        <ArrowRight className="h-4 w-4 transition-transform group-hover/btn:translate-x-1" />
                                    </div>
                                    <span className="group-hover/btn:text-brand-400 transition-colors">INITIALIZE DEPLOYMENT</span>
                                </Link>
                            </motion.div>
                        );
                    })}
                </div>

                {/* Meta Cluster Info */}
                <div className="mt-20 pt-10 border-t border-white/[0.05] flex flex-col md:flex-row items-center justify-between gap-10">
                    <div className="flex items-center gap-8 text-[10px] font-black text-slate-700 uppercase tracking-widest">
                        <div className="flex items-center gap-2 text-brand-400/50">
                            <Orbit className="h-4 w-4" />
                            SYNCHRONIZED CLUSTER
                        </div>
                        <div className="flex items-center gap-2">
                            <Binary className="h-4 w-4" />
                            LLM-DRIVEN REASONING
                        </div>
                    </div>
                    <Link href="/dashboard" className="text-[10px] font-black text-slate-500 hover:text-white uppercase tracking-[0.3em] flex items-center gap-3">
                        COMMAND DASHBOARD <Target className="h-3 w-3" />
                    </Link>
                </div>
            </main>
        </div>
    );
}
