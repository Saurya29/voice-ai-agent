"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";
import {
  FileText,
  Search,
  Filter,
  Brain,
  Wrench,
  Clock,
  Globe,
  ChevronDown,
  ChevronUp,
} from "lucide-react";

const SAMPLE_LOGS = [
  {
    id: "1",
    sessionId: "sess_abc123",
    timestamp: "2026-03-12T12:45:00",
    direction: "inbound",
    language: "en",
    duration: "3m 24s",
    turns: 8,
    intents: ["book_appointment", "check_availability"],
    tools: ["CheckDoctorAvailability", "BookAppointment"],
    reasoning: [
      "User greeting detected",
      "Intent: book_appointment",
      "Entity extraction: doctor_name='Dr. Priya Sharma'",
      "Tool call: CheckDoctorAvailability",
      "3 slots available - presenting options",
      "User selected 10:00 AM",
      "Tool call: BookAppointment",
      "Appointment confirmed - generating response",
    ],
    transcript: "Patient: I want to book...\nAgent: Sure, Dr. Priya is available...",
    latency: 392,
  },
  {
    id: "2",
    sessionId: "sess_def456",
    timestamp: "2026-03-12T11:30:00",
    direction: "inbound",
    language: "hi",
    duration: "2m 10s",
    turns: 5,
    intents: ["reschedule_appointment"],
    tools: ["GetPatientHistory", "RescheduleAppointment"],
    reasoning: [
      "Language detected: Hindi (Devanagari script)",
      "Switching to Hindi system prompt",
      "Intent: reschedule_appointment",
      "Tool call: GetPatientHistory - found upcoming appointment",
      "Tool call: RescheduleAppointment - new time confirmed",
    ],
    transcript: "Patient: मुझे अपॉइंटमेंट बदलना है...\nAgent: ज़रूर...",
    latency: 410,
  },
  {
    id: "3",
    sessionId: "sess_ghi789",
    timestamp: "2026-03-12T10:15:00",
    direction: "outbound",
    language: "ta",
    duration: "1m 45s",
    turns: 4,
    intents: ["appointment_confirmation"],
    tools: ["GetPatientHistory"],
    reasoning: [
      "Outbound campaign call initiated",
      "Patient answered - language: Tamil",
      "Playing appointment reminder template",
      "Patient confirmed appointment",
      "Updating appointment status to confirmed",
    ],
    transcript: "Agent: வணக்கம்...\nPatient: ஆமா...",
    latency: 358,
  },
  {
    id: "4",
    sessionId: "sess_jkl012",
    timestamp: "2026-03-12T09:00:00",
    direction: "inbound",
    language: "en",
    duration: "4m 12s",
    turns: 10,
    intents: ["cancel_appointment", "book_appointment"],
    tools: ["CancelAppointment", "CheckDoctorAvailability", "BookAppointment"],
    reasoning: [
      "Intent: cancel_appointment",
      "Confirming cancellation with reason",
      "Appointment cancelled",
      "Patient requests new appointment with different doctor",
      "Intent shift: book_appointment",
      "Searching by specialization: Cardiology",
      "Found Dr. Rajesh Kumar available",
      "Booking confirmed for Friday",
    ],
    transcript: "Patient: Cancel my tomorrow appointment...",
    latency: 425,
  },
];

const DIRECTION_COLORS = {
  inbound: "bg-blue-100 text-blue-700",
  outbound: "bg-purple-100 text-purple-700",
};

const LANG_COLORS: Record<string, string> = {
  en: "bg-blue-50 text-blue-600",
  hi: "bg-orange-50 text-orange-600",
  ta: "bg-green-50 text-green-600",
};

export default function LogsPage() {
  const [expandedLog, setExpandedLog] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState("");

  return (
    <div>
      {/* Header */}
      <div className="mb-6">
        <motion.h1
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          className="text-2xl font-bold tracking-tight"
        >
          System Logs
        </motion.h1>
        <p className="text-sm text-muted-foreground mt-1">
          Agent reasoning traces and conversation logs
        </p>
      </div>

      {/* Search */}
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex gap-3 mb-6"
      >
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <input
            type="text"
            placeholder="Search session ID, intent, or tool..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full rounded-xl border border-border bg-white pl-10 pr-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary"
          />
        </div>
      </motion.div>

      {/* Log Entries */}
      <div className="space-y-3">
        {SAMPLE_LOGS.map((log, i) => (
          <motion.div
            key={log.id}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
            className="rounded-2xl bg-white border border-border/50 shadow-sm overflow-hidden"
          >
            {/* Header Row */}
            <div
              className="p-5 cursor-pointer hover:bg-muted/30 transition-colors"
              onClick={() =>
                setExpandedLog(expandedLog === log.id ? null : log.id)
              }
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <code className="text-xs font-mono bg-muted px-2 py-1 rounded">
                    {log.sessionId}
                  </code>
                  <span
                    className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ${
                      DIRECTION_COLORS[log.direction as keyof typeof DIRECTION_COLORS]
                    }`}
                  >
                    {log.direction}
                  </span>
                  <span
                    className={`rounded-full px-2 py-0.5 text-[10px] font-semibold uppercase ${
                      LANG_COLORS[log.language] || "bg-gray-100 text-gray-600"
                    }`}
                  >
                    {log.language}
                  </span>
                </div>
                <div className="flex items-center gap-4">
                  <span className="text-xs text-muted-foreground">
                    {log.turns} turns · {log.duration}
                  </span>
                  <span className="text-xs font-semibold text-orange-600">
                    {log.latency}ms
                  </span>
                  <span className="text-xs text-muted-foreground">
                    {new Date(log.timestamp).toLocaleTimeString("en-US", {
                      hour: "numeric",
                      minute: "2-digit",
                    })}
                  </span>
                  {expandedLog === log.id ? (
                    <ChevronUp className="h-4 w-4 text-muted-foreground" />
                  ) : (
                    <ChevronDown className="h-4 w-4 text-muted-foreground" />
                  )}
                </div>
              </div>

              {/* Quick info */}
              <div className="flex flex-wrap gap-2 mt-2">
                {log.intents.map((intent) => (
                  <span
                    key={intent}
                    className="rounded bg-primary/10 text-primary px-2 py-0.5 text-[10px] font-medium"
                  >
                    {intent}
                  </span>
                ))}
                {log.tools.map((tool) => (
                  <span
                    key={tool}
                    className="rounded bg-orange-50 text-orange-600 px-2 py-0.5 text-[10px] font-medium"
                  >
                    🔧 {tool}
                  </span>
                ))}
              </div>
            </div>

            {/* Expanded Detail */}
            {expandedLog === log.id && (
              <motion.div
                initial={{ height: 0, opacity: 0 }}
                animate={{ height: "auto", opacity: 1 }}
                className="border-t border-border/50 p-5 bg-muted/20"
              >
                <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                  {/* Reasoning Trace */}
                  <div>
                    <div className="flex items-center gap-2 mb-3">
                      <Brain className="h-4 w-4 text-purple-500" />
                      <h4 className="text-xs font-semibold">Reasoning Trace</h4>
                    </div>
                    <div className="space-y-1.5">
                      {log.reasoning.map((step, j) => (
                        <div key={j} className="flex items-start gap-2">
                          <span className="text-[10px] text-muted-foreground font-mono mt-0.5 w-4">
                            {j + 1}.
                          </span>
                          <span className="text-xs text-muted-foreground">
                            {step}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Tools & Metrics */}
                  <div>
                    <div className="flex items-center gap-2 mb-3">
                      <Wrench className="h-4 w-4 text-orange-500" />
                      <h4 className="text-xs font-semibold">Tools Executed</h4>
                    </div>
                    <div className="flex flex-wrap gap-2 mb-4">
                      {log.tools.map((tool) => (
                        <span
                          key={tool}
                          className="rounded-lg bg-orange-50 text-orange-700 px-3 py-1.5 text-xs font-medium"
                        >
                          {tool}
                        </span>
                      ))}
                    </div>

                    <div className="flex items-center gap-2 mb-3">
                      <Clock className="h-4 w-4 text-blue-500" />
                      <h4 className="text-xs font-semibold">Performance</h4>
                    </div>
                    <div className="grid grid-cols-2 gap-2">
                      <div className="rounded-lg bg-background p-3">
                        <p className="text-[10px] text-muted-foreground">Avg Latency</p>
                        <p className="text-sm font-bold text-foreground">{log.latency}ms</p>
                      </div>
                      <div className="rounded-lg bg-background p-3">
                        <p className="text-[10px] text-muted-foreground">Turns</p>
                        <p className="text-sm font-bold text-foreground">{log.turns}</p>
                      </div>
                    </div>
                  </div>
                </div>
              </motion.div>
            )}
          </motion.div>
        ))}
      </div>
    </div>
  );
}
