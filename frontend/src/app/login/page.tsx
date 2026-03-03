"use client";

import { useState, FormEvent } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import { Brain, ArrowRight, Eye, EyeOff, ShieldCheck, Cpu, RefreshCw } from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import MovingBackground from "@/components/MovingBackground";

export default function LoginPage() {
    const { login } = useAuth();
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [showPw, setShowPw] = useState(false);
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault();
        setError(""); setLoading(true);
        try {
            await login(email, password);
        } catch (err: any) {
            const detail = err?.response?.data?.detail;
            if (Array.isArray(detail)) {
                setError(detail.map((d: any) => d.msg || String(d)).join(" | "));
            } else {
                setError(typeof detail === "string" ? detail : "Authentication Failed. Validate credentials.");
            }
        } finally { setLoading(false); }
    };

    return (
        <main className="relative flex min-h-screen items-center justify-center px-6 overflow-hidden">
            <MovingBackground />

            <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="w-full max-w-md"
            >
                {/* Header Context */}
                <div className="mb-12 flex flex-col items-center text-center">
                    <motion.div
                        whileHover={{ scale: 1.05, rotate: 5 }}
                        className="flex h-16 w-16 items-center justify-center rounded-[1.5rem] bg-brand-600 shadow-2xl shadow-brand-600/40 mb-6 group cursor-pointer"
                    >
                        <Brain className="h-8 w-8 text-white transition-transform group-hover:scale-110" />
                    </motion.div>
                    <h1 className="text-4xl font-black text-white uppercase tracking-tighter mb-2">Access Portal</h1>
                    <p className="text-[10px] font-black text-slate-500 uppercase tracking-[0.4em]">Connect to AI Growth OS</p>
                </div>

                {/* Main Auth Container */}
                <div className="glass-card p-10 shadow-3xl relative overflow-hidden">
                    <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-brand-600 via-indigo-500 to-brand-600" />

                    <form onSubmit={handleSubmit} className="space-y-8">
                        {error && (
                            <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} className="p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-[10px] font-black text-red-400 uppercase tracking-widest leading-loose text-center">
                                {error}
                            </motion.div>
                        )}

                        <div className="space-y-6">
                            <div>
                                <label className="label">Endpoint Identity</label>
                                <input
                                    type="email" required value={email}
                                    onChange={e => setEmail(e.target.value)}
                                    placeholder="user@neural-network.io"
                                    className="input-field h-14"
                                />
                            </div>

                            <div>
                                <label className="label">Secure Access Key</label>
                                <div className="relative">
                                    <input
                                        type={showPw ? "text" : "password"} required value={password}
                                        onChange={e => setPassword(e.target.value)}
                                        placeholder="••••••••" className="input-field h-14 pr-12"
                                    />
                                    <button type="button" onClick={() => setShowPw(p => !p)}
                                        className="absolute right-4 top-1/2 -translate-y-1/2 text-slate-600 hover:text-white transition-colors">
                                        {showPw ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                                    </button>
                                </div>
                            </div>
                        </div>

                        <button
                            type="submit"
                            disabled={loading}
                            className="btn-primary w-full h-14 text-sm font-black uppercase tracking-[0.2em] shadow-2xl shadow-brand-600/20 active:scale-95"
                        >
                            {loading ? (
                                <RefreshCw className="h-5 w-5 animate-spin" />
                            ) : (
                                <div className="flex items-center gap-3">
                                    INITIALIZE LINK <ArrowRight className="h-4 w-4" />
                                </div>
                            )}
                        </button>
                    </form>

                    <div className="mt-8 pt-8 border-t border-white/[0.05]">
                        <p className="text-center text-[10px] font-black text-slate-600 uppercase tracking-widest">
                            New Intelligence?{" "}
                            <Link href="/register" className="text-brand-400 hover:text-brand-300 transition-colors">
                                Register Context
                            </Link>
                        </p>
                    </div>
                </div>

                {/* Global Security Marker */}
                <div className="mt-12 flex items-center justify-center gap-8 opacity-20">
                    <div className="flex items-center gap-2">
                        <ShieldCheck className="h-3 w-3 text-emerald-500" />
                        <span className="text-[8px] font-black text-white uppercase tracking-[0.3em]">Encrypted</span>
                    </div>
                    <div className="flex items-center gap-2">
                        <Cpu className="h-3 w-3 text-brand-400" />
                        <span className="text-[8px] font-black text-white uppercase tracking-[0.3em]">Neural Verification</span>
                    </div>
                </div>
            </motion.div>
        </main>
    );
}
