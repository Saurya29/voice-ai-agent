"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";
import {
  Users,
  Search,
  Phone,
  Globe,
  Calendar,
  Heart,
  Clock,
  ChevronRight,
} from "lucide-react";
import { LANGUAGE_LABELS } from "@/lib/utils";

const SAMPLE_PATIENTS = [
  {
    id: "1",
    name: "Amit Singh",
    phone: "+91-9000000001",
    email: "amit.singh@email.com",
    language: "hi",
    preferredDoctor: "Dr. Priya Sharma",
    lastVisit: "2026-03-10",
    totalAppointments: 8,
    upcomingAppointments: 1,
  },
  {
    id: "2",
    name: "Kavitha Sundaram",
    phone: "+91-9000000002",
    email: "kavitha.s@email.com",
    language: "ta",
    preferredDoctor: "Dr. Lakshmi Venkatesh",
    lastVisit: "2026-03-08",
    totalAppointments: 12,
    upcomingAppointments: 1,
  },
  {
    id: "3",
    name: "John D'Souza",
    phone: "+91-9000000003",
    email: "john.dsouza@email.com",
    language: "en",
    preferredDoctor: "Dr. Rajesh Kumar",
    lastVisit: "2026-03-05",
    totalAppointments: 5,
    upcomingAppointments: 1,
  },
  {
    id: "4",
    name: "Meena Iyer",
    phone: "+91-9000000004",
    email: "meena.iyer@email.com",
    language: "ta",
    preferredDoctor: null,
    lastVisit: "2026-02-20",
    totalAppointments: 3,
    upcomingAppointments: 0,
  },
  {
    id: "5",
    name: "Rahul Verma",
    phone: "+91-9000000005",
    email: "rahul.verma@email.com",
    language: "hi",
    preferredDoctor: null,
    lastVisit: "2026-01-15",
    totalAppointments: 2,
    upcomingAppointments: 0,
  },
];

export default function PatientsContent() {
  const [searchQuery, setSearchQuery] = useState("");

  const filtered = SAMPLE_PATIENTS.filter(
    (p) =>
      p.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      p.phone.includes(searchQuery)
  );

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
            Patient History
          </motion.h1>
          <p className="text-sm text-muted-foreground mt-1">
            Patient records, preferences, and appointment timelines
          </p>
        </div>
      </div>

      {/* Search */}
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="mb-6"
      >
        <div className="relative max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <input
            type="text"
            placeholder="Search by name or phone..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full rounded-xl border border-border bg-white pl-10 pr-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary"
          />
        </div>
      </motion.div>

      {/* Patient List */}
      <div className="space-y-3">
        {filtered.map((patient, i) => (
          <motion.div
            key={patient.id}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
            className="rounded-2xl bg-white border border-border/50 p-5 shadow-sm hover:shadow-md transition-all cursor-pointer group"
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-4">
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br from-primary/20 to-primary/10 text-primary font-bold text-lg">
                  {patient.name.charAt(0)}
                </div>
                <div>
                  <h3 className="text-sm font-semibold">{patient.name}</h3>
                  <div className="flex items-center gap-3 mt-1 text-xs text-muted-foreground">
                    <span className="flex items-center gap-1">
                      <Phone className="h-3 w-3" />
                      {patient.phone}
                    </span>
                    <span className="flex items-center gap-1">
                      <Globe className="h-3 w-3" />
                      {LANGUAGE_LABELS[patient.language] || patient.language}
                    </span>
                  </div>
                </div>
              </div>

              <div className="flex items-center gap-6">
                <div className="text-center">
                  <p className="text-lg font-bold text-foreground">
                    {patient.totalAppointments}
                  </p>
                  <p className="text-[10px] text-muted-foreground">Total Visits</p>
                </div>
                <div className="text-center">
                  <p className="text-lg font-bold text-primary">
                    {patient.upcomingAppointments}
                  </p>
                  <p className="text-[10px] text-muted-foreground">Upcoming</p>
                </div>
                <div className="text-right">
                  <div className="flex items-center gap-1 text-xs text-muted-foreground">
                    <Clock className="h-3 w-3" />
                    Last: {new Date(patient.lastVisit).toLocaleDateString("en-US", {
                      month: "short",
                      day: "numeric",
                    })}
                  </div>
                  {patient.preferredDoctor && (
                    <div className="flex items-center gap-1 text-xs text-muted-foreground mt-0.5">
                      <Heart className="h-3 w-3 text-red-400" />
                      {patient.preferredDoctor}
                    </div>
                  )}
                </div>
                <ChevronRight className="h-4 w-4 text-muted-foreground opacity-0 group-hover:opacity-100 transition-opacity" />
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      {filtered.length === 0 && (
        <div className="text-center py-12 text-muted-foreground">
          <Users className="h-12 w-12 mx-auto mb-3 opacity-30" />
          <p className="text-sm">No patients found</p>
        </div>
      )}
    </div>
  );
}
