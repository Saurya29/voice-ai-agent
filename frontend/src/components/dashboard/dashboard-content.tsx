"use client";

import React from "react";
import { motion } from "framer-motion";
import {
  Users,
  Calendar,
  Phone,
  Activity,
  Megaphone,
  TrendingUp,
  Globe,
  Clock,
} from "lucide-react";

// Animated KPI Card
function KpiCard({
  title,
  value,
  subtitle,
  icon: Icon,
  gradient,
  delay = 0,
}: {
  title: string;
  value: string | number;
  subtitle: string;
  icon: React.ElementType;
  gradient: string;
  delay?: number;
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay }}
      className="group relative overflow-hidden rounded-2xl bg-white border border-border/50 p-6 shadow-sm hover:shadow-lg transition-all duration-300"
    >
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-muted-foreground">{title}</p>
          <p className="mt-2 text-3xl font-bold tracking-tight text-foreground">
            {value}
          </p>
          <p className="mt-1 text-xs text-muted-foreground">{subtitle}</p>
        </div>
        <div
          className={`flex h-12 w-12 items-center justify-center rounded-xl ${gradient} shadow-lg`}
        >
          <Icon className="h-6 w-6 text-white" />
        </div>
      </div>
      <div className="absolute bottom-0 left-0 right-0 h-1 bg-gradient-to-r from-transparent via-primary/20 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
    </motion.div>
  );
}

// Mini Chart Bar
function MiniBar({ height, delay }: { height: number; delay: number }) {
  return (
    <motion.div
      initial={{ height: 0 }}
      animate={{ height: `${height}%` }}
      transition={{ duration: 0.8, delay }}
      className="w-2 rounded-full bg-gradient-to-t from-primary to-primary/60"
    />
  );
}

// Language Distribution
function LanguageBadge({
  lang,
  label,
  count,
  color,
}: {
  lang: string;
  label: string;
  count: number;
  color: string;
}) {
  return (
    <div className="flex items-center justify-between rounded-xl bg-muted/50 p-3">
      <div className="flex items-center gap-3">
        <div className={`h-3 w-3 rounded-full ${color}`} />
        <div>
          <p className="text-sm font-medium">{label}</p>
          <p className="text-xs text-muted-foreground">{lang}</p>
        </div>
      </div>
      <span className="text-sm font-semibold">{count}</span>
    </div>
  );
}

export default function DashboardContent() {
  // Sample data (in production, these would come from API)
  const callVolume = [30, 45, 60, 55, 70, 85, 65, 90, 75, 80, 95, 88];
  const appointmentStats = {
    scheduled: 24,
    confirmed: 18,
    completed: 156,
    cancelled: 5,
  };

  return (
    <div>
      {/* Header */}
      <div className="mb-8">
        <motion.h1
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          className="text-2xl font-bold tracking-tight"
        >
          Dashboard
        </motion.h1>
        <motion.p
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.1 }}
          className="text-sm text-muted-foreground mt-1"
        >
          Real-time overview of your clinical voice AI system
        </motion.p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5 mb-8">
        <KpiCard
          title="Total Patients"
          value="1,247"
          subtitle="+12 this week"
          icon={Users}
          gradient="gradient-primary"
          delay={0.1}
        />
        <KpiCard
          title="Today's Appointments"
          value="42"
          subtitle="8 confirmed, 4 pending"
          icon={Calendar}
          gradient="gradient-success"
          delay={0.2}
        />
        <KpiCard
          title="Active Calls"
          value="3"
          subtitle="Avg response: 380ms"
          icon={Phone}
          gradient="gradient-info"
          delay={0.3}
        />
        <KpiCard
          title="Active Campaigns"
          value="2"
          subtitle="156 calls completed"
          icon={Megaphone}
          gradient="gradient-warning"
          delay={0.4}
        />
      </div>

      {/* Charts row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 mb-8">
        {/* Call Volume Chart */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
          className="lg:col-span-2 rounded-2xl bg-white border border-border/50 p-6 shadow-sm"
        >
          <div className="flex items-center justify-between mb-6">
            <div>
              <h3 className="text-sm font-semibold">Call Volume</h3>
              <p className="text-xs text-muted-foreground">Last 12 hours</p>
            </div>
            <div className="flex items-center gap-2 text-xs">
              <TrendingUp className="h-4 w-4 text-green-500" />
              <span className="font-semibold text-green-600">+23%</span>
            </div>
          </div>
          <div className="flex items-end gap-2 h-40">
            {callVolume.map((val, i) => (
              <MiniBar key={i} height={val} delay={0.5 + i * 0.05} />
            ))}
          </div>
          <div className="flex justify-between mt-3 text-[10px] text-muted-foreground">
            {["12AM", "", "3AM", "", "6AM", "", "9AM", "", "12PM", "", "3PM", "Now"].map(
              (t, i) => (
                <span key={i}>{t}</span>
              )
            )}
          </div>
        </motion.div>

        {/* Language Distribution */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
          className="rounded-2xl bg-white border border-border/50 p-6 shadow-sm"
        >
          <div className="flex items-center gap-2 mb-6">
            <Globe className="h-4 w-4 text-primary" />
            <h3 className="text-sm font-semibold">Language Distribution</h3>
          </div>
          <div className="space-y-3">
            <LanguageBadge
              lang="EN"
              label="English"
              count={645}
              color="bg-blue-500"
            />
            <LanguageBadge
              lang="HI"
              label="हिन्दी (Hindi)"
              count={389}
              color="bg-orange-500"
            />
            <LanguageBadge
              lang="TA"
              label="தமிழ் (Tamil)"
              count={213}
              color="bg-green-500"
            />
          </div>
        </motion.div>
      </div>

      {/* Bottom row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {/* Appointment Status */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.7 }}
          className="rounded-2xl bg-white border border-border/50 p-6 shadow-sm"
        >
          <h3 className="text-sm font-semibold mb-4">Appointment Overview</h3>
          <div className="grid grid-cols-2 gap-4">
            {Object.entries(appointmentStats).map(([status, count]) => (
              <div
                key={status}
                className="rounded-xl bg-muted/40 p-4 text-center"
              >
                <p className="text-2xl font-bold">{count}</p>
                <p className="text-xs text-muted-foreground capitalize mt-1">
                  {status}
                </p>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Latency Overview */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.8 }}
          className="rounded-2xl bg-white border border-border/50 p-6 shadow-sm"
        >
          <div className="flex items-center gap-2 mb-4">
            <Clock className="h-4 w-4 text-primary" />
            <h3 className="text-sm font-semibold">Response Latency</h3>
          </div>
          <div className="space-y-4">
            {[
              { label: "ASR (Speech-to-Text)", value: 142, max: 200, color: "bg-blue-500" },
              { label: "LLM Inference", value: 198, max: 250, color: "bg-purple-500" },
              { label: "TTS (Text-to-Speech)", value: 89, max: 150, color: "bg-green-500" },
              { label: "End-to-End", value: 389, max: 450, color: "bg-orange-500" },
            ].map((item) => (
              <div key={item.label}>
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-muted-foreground">{item.label}</span>
                  <span className="font-semibold">{item.value}ms</span>
                </div>
                <div className="h-2 rounded-full bg-muted overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${(item.value / item.max) * 100}%` }}
                    transition={{ duration: 1, delay: 0.8 }}
                    className={`h-full rounded-full ${item.color}`}
                  />
                </div>
              </div>
            ))}
          </div>
          <div className="mt-4 flex items-center justify-center gap-2 rounded-xl bg-green-50 p-2">
            <Activity className="h-4 w-4 text-green-600" />
            <span className="text-xs font-semibold text-green-700">
              Under 450ms target ✓
            </span>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
