"use client";

import { TrendingUp, FileText, BarChart2, Hash, Zap, Target, Binary } from "lucide-react";
import type { MLMetrics } from "@/lib/api";
import { motion } from "framer-motion";
import {
    RadialBarChart,
    RadialBar,
    PolarAngleAxis,
    BarChart,
    Bar,
    XAxis,
    YAxis,
    Tooltip,
    Cell,
    ResponsiveContainer,
} from "recharts";

function StatItem({ label, value, icon: Icon }: { label: string; value: string | number; icon: any }) {
    return (
        <div className="flex items-center gap-4 group">
            <div className="h-10 w-10 flex items-center justify-center rounded-xl bg-white/[0.03] border border-white/5 text-slate-600 transition-colors group-hover:text-brand-400 group-hover:bg-brand-600/10">
                <Icon className="h-4 w-4" />
            </div>
            <div className="flex flex-col gap-1">
                <span className="text-[9px] font-black text-slate-600 uppercase tracking-widest leading-none">{label}</span>
                <span className="text-xl font-black text-white tracking-tighter tabular-nums leading-none mt-1">{value}</span>
            </div>
        </div>
    );
}

function DemandGauge({ score }: { score: number }) {
    const color =
        score >= 70 ? "#8b5cf6" : score >= 40 ? "#f59e0b" : "#ef4444";
    const data = [{ name: "demand", value: score }];

    return (
        <div className="flex flex-col items-center relative group">
            <div className="absolute inset-0 bg-brand-600/5 blur-3xl rounded-full scale-50" />
            <div className="relative h-40 w-40">
                <ResponsiveContainer width="100%" height="100%">
                    <RadialBarChart
                        cx="50%" cy="50%"
                        innerRadius="75%" outerRadius="95%"
                        startAngle={225} endAngle={-45}
                        data={data}
                    >
                        <PolarAngleAxis type="number" domain={[0, 100]} tick={false} />
                        <RadialBar dataKey="value" cornerRadius={10} background={{ fill: "rgba(255,255,255,0.03)" }}>
                            <Cell fill={color} />
                        </RadialBar>
                    </RadialBarChart>
                </ResponsiveContainer>
                <div className="absolute inset-0 flex flex-col items-center justify-center">
                    <motion.span
                        initial={{ scale: 0.5, opacity: 0 }}
                        animate={{ scale: 1, opacity: 1 }}
                        className="text-4xl font-black text-white tracking-tighter"
                    >
                        {score}
                    </motion.span>
                    <span className="text-[9px] font-black text-slate-600 uppercase tracking-[0.2em] mt-1">PERCENTILE</span>
                </div>
            </div>
            <div className="mt-2 px-3 py-1 rounded-full bg-white/[0.03] border border-white/10">
                <span className="text-[10px] font-black uppercase tracking-widest" style={{ color }}>
                    {score >= 70 ? "HIGH SIGNAL" : score >= 40 ? "MODERATE FLOW" : "LOW SIGNAL"}
                </span>
            </div>
        </div>
    );
}

function KeywordChart({ keywords }: { keywords: string[] }) {
    const data = keywords.slice(0, 6).map((kw, i) => ({
        name: kw.toUpperCase(),
        value: 10 - i,
    }));

    return (
        <ResponsiveContainer width="100%" height={200}>
            <BarChart data={data} layout="vertical" margin={{ left: 0, right: 20 }}>
                <XAxis type="number" hide />
                <YAxis
                    type="category" dataKey="name" width={100}
                    tick={{ fill: "#64748b", fontSize: 9, fontWeight: 900, textAnchor: 'start' }}
                    axisLine={false} tickLine={false}
                    dx={-10}
                />
                <Tooltip
                    cursor={{ fill: "rgba(255,255,255,0.02)" }}
                    content={({ active, payload }) => {
                        if (active && payload && payload.length) {
                            return (
                                <div className="bg-black/80 backdrop-blur-md border border-white/10 p-2 rounded-lg text-[9px] font-black text-white uppercase tracking-widest shadow-2xl">
                                    {payload[0].payload.name}
                                </div>
                            );
                        }
                        return null;
                    }}
                />
                <Bar dataKey="value" radius={[0, 10, 10, 0]} barSize={8}>
                    {data.map((_, i) => (
                        <Cell key={i} fill={`rgba(139, 92, 246, ${1 - i * 0.15})`} />
                    ))}
                </Bar>
            </BarChart>
        </ResponsiveContainer>
    );
}

export default function MetricsCard({ metrics }: { metrics: MLMetrics }) {
    return (
        <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="glass-card p-10 relative overflow-hidden group"
        >
            <div className="absolute top-0 right-0 p-10 opacity-5 pointer-events-none">
                <Target className="h-32 w-32" />
            </div>

            <div className="mb-10 flex items-center gap-4">
                <div className="h-10 w-10 flex items-center justify-center rounded-xl bg-brand-600/20 border border-brand-500/20 text-brand-400">
                    <TrendingUp className="h-5 w-5" />
                </div>
                <h2 className="text-xl font-black text-white uppercase tracking-tight">Intelligence Dashboard</h2>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-12">
                {/* Left Side: Gauge and Primary Stats */}
                <div className="lg:col-span-5 flex flex-col items-center justify-between py-4">
                    <div className="relative">
                        <DemandGauge score={Math.round(metrics.demand_score)} />
                    </div>

                    <div className="grid grid-cols-1 gap-6 w-full mt-10">
                        <StatItem label="Entities Synthesized" value={metrics.document_count} icon={Binary} />
                        <StatItem label="Mean Doc Density" value={`${metrics.avg_document_length.toFixed(0)} WDS`} icon={FileText} />
                    </div>
                </div>

                {/* Right Side: Charts */}
                <div className="lg:col-span-7 space-y-8">
                    {metrics.top_keywords.length > 0 ? (
                        <div className="bg-white/[0.01] border border-white/5 p-8 rounded-[2rem] h-full">
                            <div className="mb-8 flex items-center justify-between">
                                <div className="flex items-center gap-3">
                                    <Hash className="h-4 w-4 text-brand-400" />
                                    <span className="text-[10px] font-black text-white uppercase tracking-[0.3em]">Neural Vectors</span>
                                </div>
                                <span className="text-[9px] font-black text-slate-700 uppercase tracking-widest">TOP IDENTIFIED SIGNS</span>
                            </div>
                            <KeywordChart keywords={metrics.top_keywords} />
                        </div>
                    ) : (
                        <div className="h-full flex flex-col items-center justify-center text-center p-10 border border-dashed border-white/5 rounded-[2rem]">
                            <BarChart2 className="h-12 w-12 text-slate-800 mb-4" />
                            <p className="text-[10px] font-black text-slate-700 uppercase tracking-widest">Awaiting Signal Data</p>
                        </div>
                    )}
                </div>
            </div>
        </motion.div>
    );
}
