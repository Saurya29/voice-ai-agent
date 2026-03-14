"use client";

import React from "react";
import { motion } from "framer-motion";
import {
  Activity,
  Clock,
  Zap,
  TrendingDown,
  TrendingUp,
  AlertTriangle,
  CheckCircle2,
  Target,
} from "lucide-react";

// Simulated latency data points
const LATENCY_HISTORY = [
  { time: "12:00", asr: 140, llm: 195, tts: 85, total: 380 },
  { time: "12:05", asr: 135, llm: 210, tts: 90, total: 395 },
  { time: "12:10", asr: 148, llm: 188, tts: 82, total: 378 },
  { time: "12:15", asr: 155, llm: 220, tts: 95, total: 430 },
  { time: "12:20", asr: 130, llm: 185, tts: 78, total: 353 },
  { time: "12:25", asr: 142, llm: 201, tts: 88, total: 391 },
  { time: "12:30", asr: 138, llm: 199, tts: 86, total: 383 },
  { time: "12:35", asr: 145, llm: 215, tts: 92, total: 412 },
  { time: "12:40", asr: 133, llm: 192, tts: 80, total: 365 },
  { time: "12:45", asr: 140, llm: 198, tts: 87, total: 385 },
  { time: "12:50", asr: 152, llm: 225, tts: 98, total: 435 },
  { time: "12:55", asr: 136, llm: 190, tts: 84, total: 370 },
];

const TARGET_LATENCY = 450;

function LatencyBar({
  value,
  max,
  color,
  label,
  delay,
}: {
  value: number;
  max: number;
  color: string;
  label: string;
  delay: number;
}) {
  const width = (value / max) * 100;
  const isWithinTarget = value <= (max * 0.9);

  return (
    <div className="flex items-center gap-3">
      <span className="text-xs text-muted-foreground w-24">{label}</span>
      <div className="flex-1 h-6 rounded-lg bg-muted/50 overflow-hidden relative">
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${width}%` }}
          transition={{ duration: 0.8, delay }}
          className={`h-full rounded-lg ${color} flex items-center justify-end pr-2`}
        >
          <span className="text-[10px] font-bold text-white">{value}ms</span>
        </motion.div>
      </div>
      {isWithinTarget ? (
        <CheckCircle2 className="h-4 w-4 text-green-500" />
      ) : (
        <AlertTriangle className="h-4 w-4 text-yellow-500" />
      )}
    </div>
  );
}

export default function LatencyPage() {
  const latestMetrics = LATENCY_HISTORY[LATENCY_HISTORY.length - 1];
  const avgTotal = Math.round(
    LATENCY_HISTORY.reduce((a, b) => a + b.total, 0) / LATENCY_HISTORY.length
  );
  const maxTotal = Math.max(...LATENCY_HISTORY.map((h) => h.total));
  const minTotal = Math.min(...LATENCY_HISTORY.map((h) => h.total));
  const breaches = LATENCY_HISTORY.filter((h) => h.total > TARGET_LATENCY).length;

  return (
    <div>
      {/* Header */}
      <div className="mb-6">
        <motion.h1
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          className="text-2xl font-bold tracking-tight"
        >
          Latency Monitor
        </motion.h1>
        <p className="text-sm text-muted-foreground mt-1">
          Real-time pipeline latency tracking · Target: &lt;{TARGET_LATENCY}ms
        </p>
      </div>

      {/* KPI Row */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        {[
          {
            label: "Current E2E",
            value: `${latestMetrics.total}ms`,
            icon: Zap,
            color: latestMetrics.total <= TARGET_LATENCY ? "text-green-600" : "text-red-600",
            bg: latestMetrics.total <= TARGET_LATENCY ? "bg-green-50" : "bg-red-50",
          },
          {
            label: "Average (1h)",
            value: `${avgTotal}ms`,
            icon: Activity,
            color: "text-blue-600",
            bg: "bg-blue-50",
          },
          {
            label: "Min / Max",
            value: `${minTotal} / ${maxTotal}ms`,
            icon: TrendingDown,
            color: "text-purple-600",
            bg: "bg-purple-50",
          },
          {
            label: "SLA Breaches",
            value: `${breaches}`,
            icon: breaches === 0 ? CheckCircle2 : AlertTriangle,
            color: breaches === 0 ? "text-green-600" : "text-yellow-600",
            bg: breaches === 0 ? "bg-green-50" : "bg-yellow-50",
          },
        ].map((stat, i) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
            className={`rounded-2xl ${stat.bg} border border-border/30 p-5`}
          >
            <div className="flex items-center gap-2 mb-2">
              <stat.icon className={`h-4 w-4 ${stat.color}`} />
              <span className="text-xs text-muted-foreground font-medium">{stat.label}</span>
            </div>
            <p className={`text-2xl font-bold ${stat.color}`}>{stat.value}</p>
          </motion.div>
        ))}
      </div>

      {/* Pipeline Breakdown */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 mb-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="rounded-2xl bg-white border border-border/50 p-6 shadow-sm"
        >
          <div className="flex items-center gap-2 mb-6">
            <Target className="h-4 w-4 text-primary" />
            <h3 className="text-sm font-semibold">Pipeline Breakdown (Latest)</h3>
          </div>
          <div className="space-y-4">
            <LatencyBar
              label="ASR"
              value={latestMetrics.asr}
              max={200}
              color="bg-gradient-to-r from-blue-400 to-blue-600"
              delay={0.3}
            />
            <LatencyBar
              label="LLM Inference"
              value={latestMetrics.llm}
              max={250}
              color="bg-gradient-to-r from-purple-400 to-purple-600"
              delay={0.4}
            />
            <LatencyBar
              label="TTS"
              value={latestMetrics.tts}
              max={150}
              color="bg-gradient-to-r from-green-400 to-green-600"
              delay={0.5}
            />
            <div className="pt-3 border-t border-border/50">
              <LatencyBar
                label="Total E2E"
                value={latestMetrics.total}
                max={TARGET_LATENCY}
                color={
                  latestMetrics.total <= TARGET_LATENCY
                    ? "bg-gradient-to-r from-emerald-400 to-emerald-600"
                    : "bg-gradient-to-r from-red-400 to-red-600"
                }
                delay={0.6}
              />
            </div>
          </div>
        </motion.div>

        {/* Timeline */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="rounded-2xl bg-white border border-border/50 p-6 shadow-sm"
        >
          <div className="flex items-center gap-2 mb-6">
            <Clock className="h-4 w-4 text-primary" />
            <h3 className="text-sm font-semibold">Latency Timeline</h3>
          </div>
          <div className="space-y-2">
            {/* Chart visualization */}
            <div className="flex items-end gap-1.5 h-40">
              {LATENCY_HISTORY.map((point, i) => {
                const height = (point.total / TARGET_LATENCY) * 100;
                const isBreaching = point.total > TARGET_LATENCY;
                return (
                  <motion.div
                    key={i}
                    initial={{ height: 0 }}
                    animate={{ height: `${Math.min(height, 100)}%` }}
                    transition={{ duration: 0.5, delay: i * 0.05 }}
                    className={`flex-1 rounded-t-md ${
                      isBreaching
                        ? "bg-red-400"
                        : "bg-gradient-to-t from-primary to-primary/60"
                    }`}
                    title={`${point.time}: ${point.total}ms`}
                  />
                );
              })}
            </div>
            {/* Target line label */}
            <div className="flex items-center gap-2 mt-2">
              <div className="h-0.5 flex-1 border-t-2 border-dashed border-red-300" />
              <span className="text-[10px] text-red-400 font-medium">
                Target: {TARGET_LATENCY}ms
              </span>
            </div>
            {/* Time labels */}
            <div className="flex justify-between mt-1 text-[10px] text-muted-foreground">
              {LATENCY_HISTORY.filter((_, i) => i % 3 === 0).map((point) => (
                <span key={point.time}>{point.time}</span>
              ))}
            </div>
          </div>
        </motion.div>
      </div>

      {/* Recent Measurements Table */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.5 }}
        className="rounded-2xl bg-white border border-border/50 shadow-sm overflow-hidden"
      >
        <div className="p-5 border-b border-border/50">
          <h3 className="text-sm font-semibold">Recent Measurements</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border/50 bg-muted/20">
                <th className="text-left py-3 px-5 text-xs font-semibold text-muted-foreground">Time</th>
                <th className="text-right py-3 px-5 text-xs font-semibold text-muted-foreground">ASR</th>
                <th className="text-right py-3 px-5 text-xs font-semibold text-muted-foreground">LLM</th>
                <th className="text-right py-3 px-5 text-xs font-semibold text-muted-foreground">TTS</th>
                <th className="text-right py-3 px-5 text-xs font-semibold text-muted-foreground">Total</th>
                <th className="text-center py-3 px-5 text-xs font-semibold text-muted-foreground">Status</th>
              </tr>
            </thead>
            <tbody>
              {LATENCY_HISTORY.slice()
                .reverse()
                .map((point, i) => (
                  <tr
                    key={i}
                    className="border-b border-border/30 hover:bg-muted/10 transition-colors"
                  >
                    <td className="py-3 px-5 text-xs text-muted-foreground">{point.time}</td>
                    <td className="py-3 px-5 text-xs text-right font-medium text-blue-600">{point.asr}ms</td>
                    <td className="py-3 px-5 text-xs text-right font-medium text-purple-600">{point.llm}ms</td>
                    <td className="py-3 px-5 text-xs text-right font-medium text-green-600">{point.tts}ms</td>
                    <td className="py-3 px-5 text-xs text-right font-bold">{point.total}ms</td>
                    <td className="py-3 px-5 text-center">
                      {point.total <= TARGET_LATENCY ? (
                        <span className="inline-flex items-center gap-1 rounded-full bg-green-100 px-2 py-0.5 text-[10px] font-semibold text-green-700">
                          <CheckCircle2 className="h-3 w-3" /> OK
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 rounded-full bg-red-100 px-2 py-0.5 text-[10px] font-semibold text-red-700">
                          <AlertTriangle className="h-3 w-3" /> BREACH
                        </span>
                      )}
                    </td>
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
      </motion.div>
    </div>
  );
}
