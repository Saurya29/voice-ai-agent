"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";
import {
  Megaphone,
  Plus,
  Play,
  Pause,
  XCircle,
  BarChart3,
  Phone,
  CheckCircle2,
  Clock,
  Users,
} from "lucide-react";
import { STATUS_COLORS } from "@/lib/utils";

const SAMPLE_CAMPAIGNS = [
  {
    id: "1",
    name: "March Appointment Reminders",
    type: "appointment_reminder",
    status: "running",
    totalCalls: 156,
    completedCalls: 98,
    successfulCalls: 82,
    scheduledStart: "2026-03-12T09:00:00",
    language: "en",
  },
  {
    id: "2",
    name: "Follow-up: Cardiology Patients",
    type: "follow_up",
    status: "scheduled",
    totalCalls: 45,
    completedCalls: 0,
    successfulCalls: 0,
    scheduledStart: "2026-03-15T10:00:00",
    language: "hi",
  },
  {
    id: "3",
    name: "Health Checkup Campaign - Chennai",
    type: "health_checkup",
    status: "completed",
    totalCalls: 200,
    completedCalls: 200,
    successfulCalls: 168,
    scheduledStart: "2026-03-01T09:00:00",
    language: "ta",
  },
  {
    id: "4",
    name: "Vaccination Drive Reminder",
    type: "appointment_reminder",
    status: "draft",
    totalCalls: 75,
    completedCalls: 0,
    successfulCalls: 0,
    scheduledStart: "2026-03-20T08:00:00",
    language: "en",
  },
];

const TYPE_LABELS: Record<string, string> = {
  appointment_reminder: "Reminder",
  follow_up: "Follow-up",
  health_checkup: "Health Checkup",
  custom: "Custom",
};

export default function CampaignsContent() {
  const [campaigns] = useState(SAMPLE_CAMPAIGNS);

  return (
    <div>
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <motion.h1
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            className="text-2xl font-bold tracking-tight"
          >
            Campaign Manager
          </motion.h1>
          <p className="text-sm text-muted-foreground mt-1">
            Outbound appointment reminders and follow-up calls
          </p>
        </div>
        <motion.button
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          className="flex items-center gap-2 rounded-xl gradient-primary px-5 py-2.5 text-sm font-semibold text-white shadow-lg shadow-blue-500/25"
        >
          <Plus className="h-4 w-4" /> New Campaign
        </motion.button>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        {[
          { label: "Total Campaigns", value: campaigns.length, icon: Megaphone, color: "text-blue-600" },
          { label: "Running", value: campaigns.filter((c) => c.status === "running").length, icon: Play, color: "text-green-600" },
          { label: "Total Calls Made", value: campaigns.reduce((a, c) => a + c.completedCalls, 0), icon: Phone, color: "text-purple-600" },
          { label: "Success Rate", value: "84%", icon: CheckCircle2, color: "text-orange-600" },
        ].map((stat, i) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
            className="rounded-2xl bg-white border border-border/50 p-4 shadow-sm"
          >
            <div className="flex items-center gap-2">
              <stat.icon className={`h-4 w-4 ${stat.color}`} />
              <span className="text-xs text-muted-foreground">{stat.label}</span>
            </div>
            <p className="mt-2 text-2xl font-bold">{stat.value}</p>
          </motion.div>
        ))}
      </div>

      {/* Campaign Cards */}
      <div className="space-y-4">
        {campaigns.map((campaign, i) => {
          const completionRate =
            campaign.totalCalls > 0
              ? Math.round((campaign.completedCalls / campaign.totalCalls) * 100)
              : 0;
          const successRate =
            campaign.completedCalls > 0
              ? Math.round((campaign.successfulCalls / campaign.completedCalls) * 100)
              : 0;

          return (
            <motion.div
              key={campaign.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
              className="rounded-2xl bg-white border border-border/50 p-6 shadow-sm hover:shadow-md transition-all"
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <h3 className="text-sm font-semibold">{campaign.name}</h3>
                    <span
                      className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ${
                        STATUS_COLORS[campaign.status]
                      }`}
                    >
                      {campaign.status}
                    </span>
                    <span className="rounded-full bg-muted px-2 py-0.5 text-[10px] font-medium">
                      {TYPE_LABELS[campaign.type]}
                    </span>
                    <span className="rounded-full bg-muted px-2 py-0.5 text-[10px] font-medium uppercase">
                      {campaign.language}
                    </span>
                  </div>

                  <div className="flex items-center gap-6 text-xs text-muted-foreground mt-2">
                    <span className="flex items-center gap-1">
                      <Users className="h-3 w-3" />
                      {campaign.totalCalls} patients
                    </span>
                    <span className="flex items-center gap-1">
                      <Clock className="h-3 w-3" />
                      {new Date(campaign.scheduledStart).toLocaleDateString("en-US", {
                        month: "short",
                        day: "numeric",
                        hour: "numeric",
                        minute: "2-digit",
                      })}
                    </span>
                  </div>

                  {/* Progress */}
                  <div className="mt-4">
                    <div className="flex justify-between text-xs mb-1">
                      <span className="text-muted-foreground">
                        Completion: {campaign.completedCalls}/{campaign.totalCalls}
                      </span>
                      <span className="font-semibold">{completionRate}%</span>
                    </div>
                    <div className="h-2 rounded-full bg-muted overflow-hidden">
                      <motion.div
                        initial={{ width: 0 }}
                        animate={{ width: `${completionRate}%` }}
                        transition={{ duration: 1, delay: i * 0.1 }}
                        className="h-full rounded-full bg-primary"
                      />
                    </div>
                  </div>

                  {completionRate > 0 && (
                    <div className="mt-2 flex items-center gap-4 text-xs">
                      <span className="text-green-600 font-medium">
                        ✓ {campaign.successfulCalls} successful
                      </span>
                      <span className="text-muted-foreground">
                        Success rate: {successRate}%
                      </span>
                    </div>
                  )}
                </div>

                <div className="flex gap-2 ml-4">
                  {campaign.status === "draft" && (
                    <button className="rounded-lg bg-green-50 text-green-600 p-2 hover:bg-green-100">
                      <Play className="h-4 w-4" />
                    </button>
                  )}
                  {campaign.status === "running" && (
                    <button className="rounded-lg bg-yellow-50 text-yellow-600 p-2 hover:bg-yellow-100">
                      <Pause className="h-4 w-4" />
                    </button>
                  )}
                  {campaign.status !== "completed" && campaign.status !== "cancelled" && (
                    <button className="rounded-lg bg-red-50 text-red-600 p-2 hover:bg-red-100">
                      <XCircle className="h-4 w-4" />
                    </button>
                  )}
                  <button className="rounded-lg bg-muted p-2 hover:bg-muted/80">
                    <BarChart3 className="h-4 w-4 text-muted-foreground" />
                  </button>
                </div>
              </div>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}
