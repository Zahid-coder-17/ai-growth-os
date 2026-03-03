"use client";

import { useState, FormEvent } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import { Brain, ArrowRight, Eye, EyeOff, CheckCircle2, Binary, Sparkles, Orbit, RefreshCw } from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import MovingBackground from "@/components/MovingBackground";

const perks = [
    "Autonomous market intelligence",
    "Agentic growth loops",
    "Neural strategy synthesis",
    "Traceable execution chains",
];

export default function RegisterPage() {
    const { register } = useAuth();
    const [email, setEmail] = useState("");
    const [name, setName] = useState("");
    const [password, setPassword] = useState("");
    const [showPw, setShowPw] = useState(false);
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault();
        setError("");
        if (password.length < 8) { setError("Credential security threshold: 8 characters minimum."); return; }
        setLoading(true);
        try {
            await register(email, password, name);
        } catch (err: any) {
            const detail = err?.response?.data?.detail;
            if (Array.isArray(detail)) {
                setError(detail.map((d: any) => d.msg || String(d)).join(" | "));
            } else {
                setError(typeof detail === "string" ? detail : "Initialisation Failed. Try another endpoint.");
            }
        } finally { setLoading(false); }
    };

    return (
        <main className="relative flex min-h-screen items-center justify-center px-8 py-20 overflow-hidden">
            <MovingBackground />

            <div className="w-full max-w-5xl grid gap-16 lg:grid-cols-2 items-center">
                {/* Left — Brand Logic */}
                <motion.div
                    initial={{ opacity: 0, x: -30 }}
                    animate={{ opacity: 1, x: 0 }}
                    className="flex flex-col space-y-10"
                >
                    <div className="flex items-center gap-4">
                        <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-brand-600 shadow-2xl shadow-brand-600/40">
                            <Brain className="h-6 w-6 text-white" />
                        </div>
                        <span className="text-xl font-black text-white uppercase tracking-tighter">AI Growth OS</span>
                    </div>

                    <div className="space-y-6">
                        <h1 className="text-5xl md:text-6xl font-black text-white leading-[1.05] tracking-tighter">
                            Scale without <br />
                            <span className="gradient-brand">human friction.</span>
                        </h1>
                        <p className="max-w-md text-slate-400 font-medium text-lg leading-relaxed">
                            Deploy autonomous agents to navigate markets and engineer growth while you focus on the vision.
                        </p>
                    </div>

                    <div className="grid gap-4">
                        {perks.map((p, i) => (
                            <motion.div
                                key={p}
                                initial={{ opacity: 0, y: 10 }}
                                animate={{ opacity: 1, y: 0 }}
                                transition={{ delay: 0.2 + (i * 0.1) }}
                                className="flex items-center gap-4 group"
                            >
                                <div className="h-8 w-8 rounded-xl bg-brand-600/10 border border-brand-500/20 flex items-center justify-center text-brand-400 group-hover:bg-brand-600 group-hover:text-white transition-all">
                                    <CheckCircle2 className="h-4 w-4" />
                                </div>
                                <span className="text-xs font-black uppercase tracking-widest text-slate-300">{p}</span>
                            </motion.div>
                        ))}
                    </div>

                    <div className="pt-8 flex items-center gap-6 opacity-30">
                        <div className="flex items-center gap-2">
                            <Binary className="h-4 w-4" />
                            <span className="text-[10px] font-black uppercase tracking-widest">v0.5.0 Alpha</span>
                        </div>
                        <div className="flex items-center gap-2">
                            <Orbit className="h-4 w-4" />
                            <span className="text-[10px] font-black uppercase tracking-widest">Core Unlocked</span>
                        </div>
                    </div>
                </motion.div>

                {/* Right — Registration Interface */}
                <motion.div
                    initial={{ opacity: 0, x: 30 }}
                    animate={{ opacity: 1, x: 0 }}
                >
                    <div className="glass-card p-10 shadow-3xl relative overflow-hidden">
                        <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-brand-600 to-indigo-600" />
                        <div className="absolute top-0 right-0 p-8 opacity-5">
                            <Sparkles className="h-20 w-20 text-white" />
                        </div>

                        <div className="mb-10">
                            <h2 className="text-2xl font-black text-white uppercase tracking-tight">Initiate Context</h2>
                            <p className="text-[10px] font-black text-slate-500 uppercase tracking-[0.3em] mt-2">Create neural link credentials</p>
                        </div>

                        <form onSubmit={handleSubmit} className="space-y-6">
                            {error && (
                                <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-[10px] font-black text-red-400 uppercase tracking-widest text-center animate-shake">
                                    {error}
                                </div>
                            )}

                            <div>
                                <label className="label">Operator Name</label>
                                <input type="text" value={name} onChange={e => setName(e.target.value)}
                                    placeholder="e.g. Zahid" className="input-field h-12" />
                            </div>

                            <div>
                                <label className="label">Neural Endpoint (Email)</label>
                                <input type="email" required value={email} onChange={e => setEmail(e.target.value)}
                                    placeholder="you@nebula.io" className="input-field h-12" />
                            </div>

                            <div>
                                <label className="label">Access Key (Password)</label>
                                <div className="relative">
                                    <input type={showPw ? "text" : "password"} required value={password}
                                        onChange={e => setPassword(e.target.value)}
                                        placeholder="Min 8 segments" className="input-field h-12 pr-12" />
                                    <button type="button" onClick={() => setShowPw(p => !p)}
                                        className="absolute right-4 top-1/2 -translate-y-1/2 text-slate-600 hover:text-white transition-colors">
                                        {showPw ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                                    </button>
                                </div>
                            </div>

                            <button type="submit" disabled={loading} className="btn-primary w-full h-14 text-sm font-black uppercase tracking-[0.2em] shadow-2xl shadow-brand-600/20 active:scale-95">
                                {loading ? <RefreshCw className="h-5 w-5 animate-spin" /> : <div className="flex items-center gap-3">INITIALIZE CONTEXT <ArrowRight className="h-4 w-4" /></div>}
                            </button>

                            <p className="text-center text-[10px] font-black text-slate-600 uppercase tracking-[0.3em] pt-4">
                                Existing Context?{" "}
                                <Link href="/login" className="text-brand-400 hover:text-brand-300 transition-colors">SignIn</Link>
                            </p>
                        </form>
                    </div>
                </motion.div>
            </div>
        </main>
    );
}
