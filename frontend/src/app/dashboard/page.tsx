"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import Link from "next/link";
import { Zap, Clock, TrendingUp, Plus, Search, Filter, ArrowRight, BarChart3, Target } from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import { getReports, DashboardData } from "@/lib/api";
import Navbar from "@/components/Navbar";

function DashboardInner() {
    const { user, isLoading } = useAuth();
    const router = useRouter();
    const [data, setData] = useState<DashboardData | null>(null);
    const [fetching, setFetching] = useState(true);

    useEffect(() => {
        if (!isLoading && !user) router.push("/login");
    }, [user, isLoading, router]);

    useEffect(() => {
        if (user) {
            getReports()
                .then(r => setData(r.data))
                .catch(console.error)
                .finally(() => setFetching(false));
        }
    }, [user]);

    if (isLoading || fetching) {
        return (
            <div className="flex h-screen items-center justify-center bg-mesh">
                <div className="flex flex-col items-center gap-6">
                    <div className="relative h-16 w-16">
                        <div className="absolute inset-0 rounded-full border-4 border-brand-600/20" />
                        <div className="absolute inset-0 rounded-full border-4 border-brand-600 border-t-transparent animate-spin" />
                    </div>
                    <span className="text-xs font-black uppercase tracking-[0.3em] text-brand-400 animate-pulse">Synchronizing</span>
                </div>
            </div>
        );
    }

    const getTimeOfDay = () => {
        const hour = new Date().getHours();
        if (hour < 12) return "Morning";
        if (hour < 17) return "Afternoon";
        return "Evening";
    };

    return (
        <div className="min-h-screen bg-mesh">
            <Navbar />

            <main className="mx-auto max-w-5xl px-6 pt-32 pb-20">
                {/* Hero Section */}
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="mb-12"
                >
                    <div className="flex flex-col gap-6 md:flex-row md:items-end md:justify-between">
                        <div>
                            <span className="mb-2 inline-block rounded-full border border-brand-500/20 bg-brand-500/10 px-3 py-1 text-[10px] font-bold uppercase tracking-widest text-brand-400">
                                Growth Intelligence
                            </span>
                            <h1 className="text-4xl font-extrabold tracking-tight text-white md:text-5xl">
                                Good {getTimeOfDay()}, <span className="gradient-brand">{user?.email?.split("@")[0]}</span>
                            </h1>
                            <p className="mt-4 text-lg text-slate-400 max-w-lg">
                                All signals are clear. Your AI agents have processed <span className="text-white font-bold">{data?.usage_this_month ?? 0}</span> market validations this month.
                            </p>
                        </div>
                        <Link href="/validate" className="btn-primary">
                            <Plus className="h-5 w-5" /> Start New Validation
                        </Link>
                    </div>
                </motion.div>

                {/* Quick Stats Grid */}
                <div className="mb-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
                    {[
                        { label: "Total Reports", value: data?.reports.length ?? 0, icon: BarChart3, color: "text-blue-400" },
                        { label: "Validations (30d)", value: data?.usage_this_month ?? 0, icon: Target, color: "text-brand-400" },
                        { label: "System Health", value: "Optimal", icon: Zap, color: "text-emerald-400" },
                    ].map((stat, i) => (
                        <motion.div
                            key={stat.label}
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ delay: i * 0.1 }}
                            className="glass-card-interactive p-6"
                        >
                            <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-xl bg-white/[0.03] border border-white/[0.06]">
                                <stat.icon className={`h-5 w-5 ${stat.color}`} />
                            </div>
                            <p className="text-sm font-bold text-slate-500 uppercase tracking-widest">{stat.label}</p>
                            <p className="mt-2 text-3xl font-black text-white">{stat.value}</p>
                        </motion.div>
                    ))}
                </div>

                {/* Reports Content Area */}
                <div className="grid gap-8 lg:grid-cols-1">
                    <motion.div
                        initial={{ opacity: 0, scale: 0.98 }}
                        animate={{ opacity: 1, scale: 1 }}
                        transition={{ delay: 0.3 }}
                        className="glass-card overflow-hidden"
                    >
                        <div className="flex items-center justify-between border-b border-white/[0.06] bg-white/[0.01] px-8 py-6">
                            <h2 className="text-lg font-bold text-white flex items-center gap-3">
                                <Clock className="h-5 w-5 text-brand-400" />
                                Recent Insights
                            </h2>
                            <div className="flex items-center gap-4">
                                <div className="relative hidden md:block">
                                    <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-600" />
                                    <input placeholder="Search reports..." className="w-64 rounded-xl border border-white/5 bg-white/5 pl-9 pr-4 py-2 text-xs text-white outline-none focus:border-brand-500/50" />
                                </div>
                                <button className="rounded-xl border border-white/5 bg-white/5 p-2 text-slate-500 hover:text-white transition-colors">
                                    <Filter className="h-4 w-4" />
                                </button>
                            </div>
                        </div>

                        <div className="p-2">
                            {data?.reports.length === 0 ? (
                                <div className="flex flex-col items-center gap-6 py-20 text-center">
                                    <div className="flex h-20 w-20 items-center justify-center rounded-full bg-brand-600/10 border border-brand-600/20">
                                        <TrendingUp className="h-10 w-10 text-brand-500" />
                                    </div>
                                    <div>
                                        <p className="text-xl font-bold text-white">The board is clear</p>
                                        <p className="mt-2 text-slate-500 max-w-sm">No validation reports found. Let's put the Growth Engine to work on your first business idea.</p>
                                    </div>
                                    <Link href="/validate" className="btn-secondary group">
                                        Validate an Idea <ArrowRight className="ml-2 h-4 w-4 transition-transform group-hover:translate-x-1" />
                                    </Link>
                                </div>
                            ) : (
                                <div className="space-y-1">
                                    <AnimatePresence mode="popLayout">
                                        {data?.reports.map((r, i) => (
                                            <motion.div
                                                key={r.id}
                                                layout
                                                initial={{ opacity: 0, x: -10 }}
                                                animate={{ opacity: 1, x: 0 }}
                                                transition={{ delay: 0.4 + (i * 0.05) }}
                                                className="group relative flex items-center gap-6 rounded-2xl p-6 transition-all hover:bg-white/[0.03]"
                                            >
                                                <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-600/20 to-indigo-600/20 border border-brand-600/20 group-hover:scale-110 transition-transform">
                                                    <TrendingUp className="h-6 w-6 text-brand-400" />
                                                </div>
                                                <div className="flex-1 min-w-0">
                                                    <h3 className="truncate text-base font-bold text-white group-hover:text-brand-400 transition-colors">{r.idea}</h3>
                                                    <div className="mt-2 flex items-center gap-4 text-xs font-medium text-slate-500">
                                                        {r.target_market && (
                                                            <span className="flex items-center gap-1.5 rounded-full bg-white/5 px-2.5 py-1 border border-white/5">
                                                                <Target className="h-3 w-3" /> {r.target_market}
                                                            </span>
                                                        )}
                                                        <span className="flex items-center gap-1.5">
                                                            <Clock className="h-3 w-3" />
                                                            {new Date(r.created_at).toLocaleDateString()}
                                                        </span>
                                                    </div>
                                                </div>
                                                <div className="flex items-center gap-8">
                                                    <div className="hidden text-right md:block">
                                                        <p className="text-[10px] font-bold uppercase tracking-widest text-slate-600 mb-1">DemandScore</p>
                                                        {r.demand_score !== null ? (
                                                            <span className={`text-lg font-black ${r.demand_score >= 70 ? "text-emerald-400" : r.demand_score >= 40 ? "text-amber-400" : "text-red-400"}`}>
                                                                {Math.round(r.demand_score)}<span className="text-[10px] text-slate-600">/100</span>
                                                            </span>
                                                        ) : <span className="text-slate-700">—</span>}
                                                    </div>
                                                    <Link
                                                        href={`/validate?report=${r.id}`}
                                                        className="flex h-10 w-10 items-center justify-center rounded-xl bg-white/5 text-slate-500 hover:bg-brand-600 hover:text-white transition-all shadow-lg active:scale-90"
                                                    >
                                                        <ArrowRight className="h-4 w-4" />
                                                    </Link>
                                                </div>
                                            </motion.div>
                                        ))}
                                    </AnimatePresence>
                                </div>
                            )}
                        </div>

                        {data && data.reports.length > 0 && (
                            <div className="border-t border-white/[0.06] bg-white/[0.01] px-8 py-4">
                                <button className="text-[10px] font-black uppercase tracking-[0.2em] text-slate-600 hover:text-brand-400 transition-colors w-full text-center">
                                    Load Strategic Archive
                                </button>
                            </div>
                        )}
                    </motion.div>
                </div>
            </main>
        </div>
    );
}

export default function DashboardPage() {
    return <DashboardInner />;
}
