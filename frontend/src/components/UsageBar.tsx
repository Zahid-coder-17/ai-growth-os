"use client";

import Link from "next/link";
import { Zap } from "lucide-react";

interface UsageBarProps {
    used: number;
    limit: number;
    plan: string;
}

export default function UsageBar({ used, limit, plan }: UsageBarProps) {
    const pct = Math.min((used / limit) * 100, 100);
    const color =
        pct >= 90 ? "#ef4444" : pct >= 70 ? "#f59e0b" : "#8b5cf6";

    return (
        <div className="glass-card p-4">
            <div className="mb-2 flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-400">Validations This Month</span>
                <span className="text-xs font-bold text-white">
                    {used}
                </span>
            </div>
        </div>
    );
}
