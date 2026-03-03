"use client";

import React, { useMemo } from 'react';
import {
    BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
    ReferenceLine, Cell, AreaChart, Area, ComposedChart, Line
} from 'recharts';
import {
    TrendingUp, AlertTriangle, Zap, Target, ArrowUpRight,
    Info, BarChart2, Activity, ShieldCheck, ChevronRight
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

// --- UTILS ---
function cn(...inputs: ClassValue[]) {
    return twMerge(clsx(inputs));
}

const formatCurrency = (val: number) =>
    new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 }).format(val);

// --- TYPES ---
export interface GrowthIntelligenceData {
    revenue_distribution: {
        samples: { bin: string; count: number; value: number }[];
        p25: number;
        p50: number;
        p75: number;
        p95: number;
    };
    bottleneck_probabilities: {
        acquisition: number;
        activation: number;
        monetization: number;
        positioning: number;
    };
    leverage_impact: {
        traffic: number;
        conversion: number;
        price: number;
        labels: { traffic: string; conversion: string; price: string };
    };
    growth_probability_30d: number;
    confidence_level: 'Low' | 'Medium' | 'High';
    funnel_deviation: {
        stage: string;
        z_score: number;
        elasticity: number;
        constraint_score: number;
        status: 'optimal' | 'warning' | 'critical';
    }[];
    reasoning_trace: string;
    integrations?: Record<string, string>;
}

// --- ENHANCED VISUALS: Particle Field ---
const ParticleField = () => {
    return (
        <div className="absolute inset-0 overflow-hidden pointer-events-none opacity-20">
            {[...Array(20)].map((_, i) => (
                <motion.div
                    key={i}
                    initial={{
                        x: Math.random() * 100 + "%",
                        y: Math.random() * 100 + "%",
                        scale: Math.random() * 0.5 + 0.5,
                        opacity: Math.random() * 0.5
                    }}
                    animate={{
                        x: [null, Math.random() * 100 + "%", Math.random() * 100 + "%"],
                        y: [null, Math.random() * 100 + "%", Math.random() * 100 + "%"],
                        opacity: [0.2, 0.5, 0.2]
                    }}
                    transition={{
                        duration: Math.random() * 40 + 20,
                        repeat: Infinity,
                        ease: "linear"
                    }}
                    className="absolute h-64 w-64 rounded-full bg-brand-500/20 blur-[120px]"
                />
            ))}
        </div>
    );
};

const Card = ({ children, className, title, icon: Icon, subtitle, status }: any) => (
    <motion.div
        whileHover={{ y: -5, scale: 1.01 }}
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className={cn(
            "bg-[#0B0F1A]/80 backdrop-blur-3xl border border-white/5 rounded-[2.5rem] p-8 shadow-2xl relative overflow-hidden group transition-all hover:border-brand-500/30",
            className
        )}
    >
        {/* Glow effect on hover */}
        <div className="absolute inset-0 bg-gradient-to-br from-brand-500/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none" />

        <div className="absolute top-0 right-0 p-8 opacity-[0.02] pointer-events-none transition-opacity group-hover:opacity-[0.05]">
            {Icon && <Icon size={120} />}
        </div>

        <div className="relative z-10">
            <div className="flex items-center justify-between mb-8">
                <div className="flex items-center gap-4">
                    {Icon && (
                        <div className="h-12 w-12 flex items-center justify-center rounded-2xl bg-brand-500/10 border border-brand-500/20 text-brand-400 group-hover:bg-brand-500/20 transition-colors">
                            <Icon size={20} />
                        </div>
                    )}
                    <div>
                        <div className="flex items-center gap-2">
                            <h3 className="text-[12px] font-black text-white/90 uppercase tracking-[0.25em]">{title}</h3>
                            {status && <span className="h-1.5 w-1.5 rounded-full bg-emerald-500 animate-pulse" />}
                        </div>
                        {subtitle && <p className="text-[10px] font-bold text-slate-500 mt-1 uppercase tracking-wider">{subtitle}</p>}
                    </div>
                </div>
            </div>
            {children}
        </div>
    </motion.div>
);

const IntegrationStatus = ({ integrations }: { integrations?: Record<string, string> }) => {
    const items = [
        { id: 'whatsapp', name: 'WhatsApp', icon: Activity, color: '#25D366' },
        { id: 'instagram', name: 'Instagram', icon: Activity, color: '#E4405F' },
        { id: 'twitter', name: 'X / Twitter', icon: Activity, color: '#1DA1F2' },
        { id: 'youtube', name: 'YouTube', icon: Activity, color: '#FF0000' },
        { id: 'email', name: 'SendGrid/Email', icon: Activity, color: '#00B2E2' },
    ];

    return (
        <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
            {items.map((item) => {
                const status = integrations?.[item.id] || 'awaiting_keys';
                const isConnected = status === 'connected';
                return (
                    <div key={item.id} className={cn(
                        "p-6 rounded-[1.5rem] bg-white/[0.02] border transition-all duration-500 flex flex-col items-center gap-3 group relative overflow-hidden",
                        isConnected
                            ? "border-emerald-500/30 bg-emerald-500/[0.03] shadow-[0_0_30px_rgba(16,185,129,0.05)]"
                            : "border-white/5 hover:border-white/10"
                    )}>
                        {isConnected && (
                            <motion.div
                                initial={{ opacity: 0 }}
                                animate={{ opacity: 1 }}
                                className="absolute inset-x-0 bottom-0 h-1 bg-gradient-to-r from-transparent via-emerald-500 to-transparent"
                            />
                        )}
                        <div className={cn(
                            "h-10 w-10 flex items-center justify-center rounded-xl bg-white/5 transition-all duration-500",
                            isConnected
                                ? "text-emerald-400 bg-emerald-500/20 shadow-[0_0_20px_rgba(16,185,129,0.4)]"
                                : "text-slate-500 group-hover:text-white"
                        )} style={!isConnected ? { color: item.color + '44' } : {}}>
                            <item.icon size={20} />
                        </div>
                        <div className="text-center">
                            <p className="text-[10px] font-black uppercase tracking-widest text-white/80">{item.name}</p>
                            <div className="flex items-center gap-1.5 justify-center mt-1">
                                {isConnected && <div className="h-1 w-1 rounded-full bg-emerald-400 animate-pulse" />}
                                <p className={cn(
                                    "text-[8px] font-black uppercase tracking-tighter",
                                    isConnected ? "text-emerald-400" : "text-slate-600"
                                )}>
                                    {isConnected ? 'LIVE & ACTIVE' : 'PENDING CONFIG'}
                                </p>
                            </div>
                        </div>
                    </div>
                );
            })}
        </div>
    );
};

const RevenueDistribution = ({ data }: { data: GrowthIntelligenceData['revenue_distribution'] }) => {
    return (
        <div className="h-[280px] w-full">
            <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={data.samples} margin={{ top: 20, right: 30, left: 0, bottom: 0 }}>
                    <defs>
                        <linearGradient id="colorValue" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.4} />
                            <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0} />
                        </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="rgba(255,255,255,0.03)" />
                    <XAxis
                        dataKey="value"
                        tickFormatter={(val) => `$${val / 1000}k`}
                        tick={{ fill: '#475569', fontSize: 10, fontWeight: 700 }}
                        axisLine={false}
                        tickLine={false}
                    />
                    <YAxis hide />
                    <Tooltip
                        content={({ active, payload }) => {
                            if (active && payload && payload.length) {
                                return (
                                    <div className="bg-[#0B0F1A]/90 backdrop-blur-xl border border-white/10 p-4 rounded-2xl shadow-2xl">
                                        <p className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-1">PROBABLE REVENUE</p>
                                        <p className="text-xl font-black text-white tracking-tighter">{formatCurrency(payload[0].payload.value)}</p>
                                        <p className="text-[9px] font-bold text-brand-400 mt-1 uppercase">Freq: {payload[0].payload.count.toFixed(0)} Cycles</p>
                                    </div>
                                );
                            }
                            return null;
                        }}
                    />
                    <Area
                        type="monotone"
                        dataKey="count"
                        stroke="#8b5cf6"
                        strokeWidth={4}
                        fillOpacity={1}
                        fill="url(#colorValue)"
                    />
                    <ReferenceLine x={data.p50} stroke="#f59e0b" strokeDasharray="5 5" label={{ position: 'top', value: 'MEDIAN', fill: '#f59e0b', fontSize: 9, fontWeight: 900 }} />
                    <ReferenceLine x={data.p95} stroke="#ef4444" strokeDasharray="3 3" label={{ position: 'top', value: 'OPTIMAL P95', fill: '#ef4444', fontSize: 9, fontWeight: 900 }} />
                </AreaChart>
            </ResponsiveContainer>
        </div>
    );
};

const BottleneckProbabilities = ({ data }: { data: GrowthIntelligenceData['bottleneck_probabilities'] }) => {
    const bars = [
        { name: 'Acquisition', value: data.acquisition, color: '#3b82f6' },
        { name: 'Activation', value: data.activation, color: '#8b5cf6' },
        { name: 'Monetization', value: data.monetization, color: '#ec4899' },
        { name: 'Positioning', value: data.positioning, color: '#f59e0b' },
    ].sort((a, b) => b.value - a.value);

    return (
        <div className="space-y-8">
            {bars.map((bar, i) => (
                <div key={bar.name} className="space-y-3">
                    <div className="flex justify-between items-end">
                        <span className={cn("text-[11px] font-black uppercase tracking-[0.2em]", i === 0 ? "text-brand-400" : "text-slate-500")}>
                            {bar.name} {i === 0 && "— PRIORITY"}
                        </span>
                        <span className="text-sm font-black text-white">{(bar.value * 100).toFixed(0)}%</span>
                    </div>
                    <div className="h-2.5 w-full bg-white/[0.03] rounded-full overflow-hidden border border-white/5">
                        <motion.div
                            initial={{ width: 0 }}
                            animate={{ width: `${bar.value * 100}%` }}
                            transition={{ duration: 1.5, delay: i * 0.1, ease: "easeOut" }}
                            className="h-full rounded-full relative"
                            style={{ backgroundColor: bar.color, opacity: i === 0 ? 1 : 0.3 }}
                        >
                            {i === 0 && (
                                <motion.div
                                    animate={{ x: ['0%', '100%'], opacity: [0, 1, 0] }}
                                    transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
                                    className="absolute inset-y-0 w-20 bg-gradient-to-r from-transparent via-white/40 to-transparent"
                                />
                            )}
                        </motion.div>
                    </div>
                </div>
            ))}
        </div>
    );
};

const ElasticityImpact = ({ data }: { data: GrowthIntelligenceData['leverage_impact'] }) => {
    const chartData = [
        { name: 'Traffic', impact: data.traffic, label: data.labels.traffic, color: '#3b82f6' },
        { name: 'Conversion', impact: data.conversion, label: data.labels.conversion, color: '#8b5cf6' },
        { name: 'Price', impact: data.price, label: data.labels.price, color: '#ec4899' },
    ];

    return (
        <div className="h-[280px] w-full">
            <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 10, right: 10, left: 0, bottom: 20 }}>
                    <XAxis
                        dataKey="name"
                        tick={{ fill: '#475569', fontSize: 10, fontWeight: 900 }}
                        axisLine={false}
                        tickLine={false}
                        dy={10}
                    />
                    <YAxis hide />
                    <Tooltip
                        cursor={{ fill: 'rgba(255,255,255,0.02)' }}
                        content={({ active, payload }) => {
                            if (active && payload && payload.length) {
                                return (
                                    <div className="bg-[#0B0F1A]/90 backdrop-blur-xl border border-white/10 p-5 rounded-2xl shadow-2xl">
                                        <p className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-1">{payload[0].payload.name} IMPACT</p>
                                        <p className="text-2xl font-black text-white tracking-tighter">+{payload[0].value}% Lift</p>
                                        <p className="text-[10px] font-bold text-brand-400 mt-2 uppercase tracking-wide leading-tight">{payload[0].payload.label}</p>
                                    </div>
                                );
                            }
                            return null;
                        }}
                    />
                    <Bar dataKey="impact" radius={[8, 8, 0, 0]} barSize={48}>
                        {chartData.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={entry.color} fillOpacity={0.8} />
                        ))}
                    </Bar>
                </BarChart>
            </ResponsiveContainer>
        </div>
    );
};

const FunnelHeatmap = ({ data }: { data: GrowthIntelligenceData['funnel_deviation'] }) => {
    return (
        <div className="w-full overflow-hidden rounded-[2rem] border border-white/5 bg-white/[0.01]">
            <table className="w-full border-collapse">
                <thead>
                    <tr className="border-b border-white/5 bg-white/[0.02]">
                        <th className="px-8 py-5 text-left text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Funnel Stage</th>
                        <th className="px-8 py-5 text-left text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Health (Score)</th>
                        <th className="px-8 py-5 text-left text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Leverage</th>
                        <th className="px-8 py-5 text-left text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Severity</th>
                        <th className="px-8 py-5 text-right text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Status</th>
                    </tr>
                </thead>
                <tbody>
                    {data.map((row, i) => (
                        <tr key={row.stage} className="border-b border-white/5 hover:bg-white/[0.02] transition-colors group">
                            <td className="px-8 py-5">
                                <span className="text-[12px] font-black text-white/90 uppercase tracking-wider group-hover:text-brand-400 transition-colors">{row.stage}</span>
                            </td>
                            <td className="px-8 py-5">
                                <span className={cn(
                                    "text-[12px] font-black tabular-nums font-mono px-2 py-1 rounded-md bg-white/[0.03]",
                                    row.z_score < -1 ? "text-orange-400" : row.z_score < -2 ? "text-red-400" : "text-emerald-400"
                                )}>
                                    {row.z_score > 0 ? '+' : ''}{row.z_score.toFixed(2)}
                                </span>
                            </td>
                            <td className="px-8 py-5">
                                <span className="text-[12px] font-black text-slate-400 tabular-nums">{(row.elasticity * 10).toFixed(1)}x</span>
                            </td>
                            <td className="px-8 py-5">
                                <div className="flex items-center gap-4">
                                    <div className="h-2 w-32 bg-white/[0.03] rounded-full overflow-hidden border border-white/5">
                                        <motion.div
                                            initial={{ width: 0 }}
                                            animate={{ width: `${row.constraint_score * 100}%` }}
                                            className="h-full bg-brand-500"
                                            style={{ backgroundColor: row.status === 'critical' ? '#ef4444' : row.status === 'warning' ? '#f59e0b' : '#3b82f6' }}
                                        />
                                    </div>
                                    <span className="text-[11px] font-black text-slate-500">{(row.constraint_score * 10).toFixed(1)}</span>
                                </div>
                            </td>
                            <td className="px-8 py-5 text-right">
                                <span className={cn(
                                    "text-[9px] font-black uppercase px-3 py-1.5 rounded-lg",
                                    row.status === 'critical' ? "bg-red-500/10 text-red-500 border border-red-500/20" :
                                        row.status === 'warning' ? "bg-orange-500/10 text-orange-500 border border-orange-500/20" :
                                            "bg-emerald-500/10 text-emerald-500 border border-emerald-500/20"
                                )}>
                                    {row.status}
                                </span>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

const ScenarioSimulator = () => {
    const [params, setParams] = React.useState({ traffic: 1.0, conversion: 1.0, price: 1.0 });
    const baseRevenue = 24500;
    const simulatedRevenue = baseRevenue * params.traffic * params.conversion * params.price;
    const lift = ((simulatedRevenue - baseRevenue) / baseRevenue) * 100;

    return (
        <Card title="Causal Sensitivity Simulator" icon={Activity} subtitle="Dynamic sensitivity analysis for strategic parameters">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-16 items-center">
                <div className="space-y-10">
                    {[
                        { id: 'traffic', label: 'Inbound Volume', val: params.traffic, step: 0.1, min: 0.5, max: 3.0, color: 'text-blue-400' },
                        { id: 'conversion', label: 'Liquidity Efficiency', val: params.conversion, step: 0.05, min: 0.5, max: 2.0, color: 'text-violet-400' },
                        { id: 'price', label: 'Unit ARPU', val: params.price, step: 0.1, min: 0.8, max: 2.5, color: 'text-pink-400' },
                    ].map((slider) => (
                        <div key={slider.id} className="space-y-5">
                            <div className="flex justify-between items-center">
                                <span className="text-[11px] font-black text-slate-400 uppercase tracking-[0.2em]">{slider.label}</span>
                                <span className={cn("text-sm font-black", slider.color)}>{slider.val.toFixed(2)}x Baseline</span>
                            </div>
                            <input
                                type="range"
                                min={slider.min}
                                max={slider.max}
                                step={slider.step}
                                value={slider.val}
                                onChange={(e) => setParams(p => ({ ...p, [slider.id]: parseFloat(e.target.value) }))}
                                className="w-full h-2 bg-white/[0.05] rounded-lg appearance-none cursor-pointer accent-brand-500"
                            />
                        </div>
                    ))}
                </div>

                <div className="bg-brand-500/[0.02] border-2 border-brand-500/10 p-12 rounded-[3rem] relative overflow-hidden flex flex-col items-center text-center shadow-inner group">
                    <div className="absolute inset-0 bg-gradient-to-br from-brand-500/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
                    <div className="absolute top-0 right-0 p-6 opacity-5">
                        <TrendingUp size={120} />
                    </div>
                    <span className="text-[11px] font-black text-brand-400 uppercase tracking-[0.4em] mb-6">Projected Revenue Impact</span>
                    <motion.h4
                        key={simulatedRevenue}
                        initial={{ scale: 0.8, opacity: 0 }}
                        animate={{ scale: 1, opacity: 1 }}
                        className="text-6xl font-black text-white tracking-tighter mb-6 font-mono"
                    >
                        {formatCurrency(simulatedRevenue)}
                    </motion.h4>
                    <motion.div
                        initial={{ x: -20, opacity: 0 }}
                        animate={{ x: 0, opacity: 1 }}
                        className={cn(
                            "px-6 py-3 rounded-2xl flex items-center gap-3 border",
                            lift >= 0 ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20" : "bg-red-500/10 text-red-500 border-red-500/20"
                        )}
                    >
                        {lift >= 0 ? <TrendingUp size={18} /> : <AlertTriangle size={18} />}
                        <span className="text-sm font-black uppercase tracking-[0.1em]">{lift >= 0 ? '+' : ''}{lift.toFixed(1)}% REVENUE LIFT</span>
                    </motion.div>
                </div>
            </div>
        </Card>
    );
};

// --- MAIN DASHBOARD PAGE ---
export default function GrowthIntelligenceDashboard({ data }: { data: GrowthIntelligenceData }) {
    return (
        <div className="min-h-screen bg-[#06080F] text-slate-200 p-8 lg:p-20 relative font-sans overflow-x-hidden">
            <ParticleField />

            <header className="flex flex-col lg:flex-row lg:items-center justify-between gap-12 mb-20 relative z-10">
                <div className="max-w-4xl">
                    <div className="flex items-center gap-4 mb-6">
                        <div className="h-4 w-4 rounded-full bg-brand-500 animate-pulse shadow-[0_0_20px_rgba(139,92,246,0.8)]" />
                        <span className="text-[11px] font-black text-brand-400 uppercase tracking-[0.5em] border-l border-white/10 pl-4 ml-2">Engine v0.6.5 Cinematic Mode</span>
                    </div>
                    <h1 className="text-6xl lg:text-8xl font-black text-white tracking-tighter uppercase leading-[0.9]">Growth Intelligence Dashboard</h1>
                    <p className="text-lg text-slate-500 font-medium mt-6 max-w-2xl leading-relaxed">
                        Omni-channel growth auditing powered by **Advanced Statistical Models**.
                        Visualizing probable business outcomes and highlighting critical leverage points.
                    </p>
                </div>

                <div className="flex items-center gap-10 bg-white/[0.02] backdrop-blur-3xl border border-white/5 p-10 rounded-[3rem] shadow-2xl">
                    <div className="text-right">
                        <span className="text-[10px] font-black text-slate-500 uppercase tracking-[0.2em] block mb-3">System Confidence</span>
                        <div className="flex items-center gap-3 justify-end">
                            <span className={cn(
                                "text-2xl font-black uppercase tracking-tighter",
                                data.confidence_level === 'High' ? "text-emerald-400" : data.confidence_level === 'Medium' ? "text-brand-400" : "text-orange-400"
                            )}>
                                {data.confidence_level}
                            </span>
                            <ShieldCheck size={24} className="text-slate-700" />
                        </div>
                    </div>
                    <div className="h-16 w-px bg-white/10" />
                    <div className="text-right">
                        <span className="text-[10px] font-black text-slate-500 uppercase tracking-[0.2em] block mb-3">30d Growth Prob</span>
                        <span className="text-3xl font-black text-white tabular-nums">{(data.growth_probability_30d * 100).toFixed(0)}%</span>
                    </div>
                </div>
            </header>

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 relative z-10">
                {/* OMNI CHANNEL STATUS */}
                <div className="lg:col-span-12">
                    <Card title="Omni-Channel Integration Status" icon={Zap} subtitle="Real-time connectivity monitoring for execution platforms">
                        <IntegrationStatus integrations={data.integrations} />
                    </Card>
                </div>

                {/* ROW 1 */}
                <div className="lg:col-span-8">
                    <Card title="Revenue Predictions & Scale" icon={BarChart2} subtitle="Probable Financial Outcomes (10k Simulation Cycles)">
                        <RevenueDistribution data={data.revenue_distribution} />
                        <div className="grid grid-cols-2 lg:grid-cols-4 gap-8 mt-12 border-t border-white/5 pt-12">
                            {[
                                { label: 'Worst Case (P25)', val: data.revenue_distribution.p25, color: 'text-slate-400' },
                                { label: 'Likely Outcome (P50)', val: data.revenue_distribution.p50, color: 'text-white' },
                                { label: 'High Growth (P75)', val: data.revenue_distribution.p75, color: 'text-brand-400' },
                                { label: 'Max Potential (P95)', val: data.revenue_distribution.p95, color: 'text-emerald-400' },
                            ].map(stat => (
                                <div key={stat.label} className="group cursor-default">
                                    <span className="text-[10px] font-black text-slate-600 uppercase tracking-widest block mb-1 group-hover:text-slate-400 transition-colors">{stat.label}</span>
                                    <span className={cn("text-xl font-black tabular-nums transition-transform group-hover:scale-110 block origin-left", stat.color)}>{formatCurrency(stat.val)}</span>
                                </div>
                            ))}
                        </div>
                    </Card>
                </div>

                <div className="lg:col-span-4">
                    <Card title="What's Blocking Growth?" icon={AlertTriangle} subtitle="Bayesian Risk Factor Attribution">
                        <BottleneckProbabilities data={data.bottleneck_probabilities} />
                        <div className="mt-10 p-6 bg-brand-500/5 border border-brand-500/10 rounded-3xl relative overflow-hidden group">
                            <motion.div
                                animate={{ opacity: [0.1, 0.3, 0.1] }}
                                transition={{ duration: 4, repeat: Infinity }}
                                className="absolute inset-0 bg-brand-500/10"
                            />
                            <div className="flex gap-4 relative z-10">
                                <Info size={18} className="text-brand-400 shrink-0 mt-1" />
                                <div>
                                    <p className="text-[11px] font-black text-brand-400 uppercase tracking-widest mb-2">Audit Insight</p>
                                    <p className="text-xs font-bold text-white/70 leading-relaxed tracking-wide">
                                        Primary bottleneck detected in **{Object.entries(data.bottleneck_probabilities).sort((a, b) => b[1] - a[1])[0][0]}**.
                                        Causal analysis suggests a lack of channel liquidity. Launching re-targeting agent is recommended.
                                    </p>
                                </div>
                            </div>
                        </div>
                    </Card>
                </div>

                {/* ROW 2 */}
                <div className="lg:col-span-4">
                    <Card title="Highest Impact Fixes" icon={Zap} subtitle="Projected Revenue Lift per 10% Optimization">
                        <ElasticityImpact data={data.leverage_impact} />
                        <div className="mt-6 flex items-center justify-center gap-3 py-3 px-4 bg-white/[0.03] rounded-2xl border border-white/5">
                            <div className="h-2 w-2 rounded-full bg-brand-500 animate-ping" />
                            <span className="text-[10px] font-black text-slate-400 uppercase tracking-[0.2em]">Primary Focus: {data.leverage_impact.traffic > data.leverage_impact.conversion ? 'Acquisition' : 'Conversion'}</span>
                        </div>
                    </Card>
                </div>

                <div className="lg:col-span-8">
                    <Card title="Funnel Health & Performance" icon={Target} subtitle="Quantitative Audit of Sequential Deviations">
                        <FunnelHeatmap data={data.funnel_deviation} />
                    </Card>
                </div>

                {/* SIMULATOR ROW */}
                <div className="lg:col-span-12">
                    <ScenarioSimulator />
                </div>

                {/* REASONING TRACE */}
                <div className="lg:col-span-12 mb-20">
                    <motion.div
                        whileHover={{ scale: 1.005 }}
                        className="p-12 border border-brand-500/20 bg-brand-500/[0.02] rounded-[3rem] relative overflow-hidden group shadow-2xl"
                    >
                        <div className="absolute top-0 left-0 w-2 h-full bg-brand-500" />
                        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-12 relative z-10">
                            <div className="flex items-start gap-8">
                                <div className="h-16 w-16 flex items-center justify-center rounded-[1.5rem] bg-brand-500/20 text-brand-400 shrink-0 shadow-lg border border-brand-500/20">
                                    <Activity size={32} />
                                </div>
                                <div className="space-y-3">
                                    <h3 className="text-2xl font-black text-white uppercase tracking-tight">Probabilistic Decision Trace</h3>
                                    <p className="text-lg text-slate-400 font-medium max-w-5xl leading-relaxed italic border-l-2 border-white/5 pl-6">
                                        "{data.reasoning_trace}"
                                    </p>
                                </div>
                            </div>
                            <button className="flex items-center gap-3 px-8 py-4 bg-brand-500 hover:bg-brand-600 text-white rounded-2xl transition-all group/btn shadow-[0_0_30px_rgba(139,92,246,0.4)] hover:shadow-brand-500/60 font-black uppercase text-sm tracking-widest">
                                <span>Execute Agent Sequence</span>
                                <ChevronRight size={18} className="group-hover/btn:translate-x-1 transition-transform" />
                            </button>
                        </div>
                    </motion.div>
                </div>
            </div>
        </div>
    );
}
