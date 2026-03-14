"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";
import {
  Calendar,
  Plus,
  Search,
  Clock,
  MapPin,
  Stethoscope,
} from "lucide-react";
import { STATUS_COLORS } from "@/lib/utils";

const SAMPLE_APPOINTMENTS = [
  {
    id: "1",
    patient: "Amit Singh",
    doctor: "Dr. Priya Sharma",
    specialization: "General Medicine",
    time: "2026-03-13T10:00:00",
    status: "confirmed",
    type: "in_person",
    location: "Apollo Clinic, Connaught Place",
    reason: "Regular checkup",
  },
  {
    id: "2",
    patient: "Kavitha Sundaram",
    doctor: "Dr. Lakshmi Venkatesh",
    specialization: "Pediatrics",
    time: "2026-03-13T11:30:00",
    status: "scheduled",
    type: "in_person",
    location: "MIOT Hospital, Chennai",
    reason: "Child vaccination",
  },
  {
    id: "3",
    patient: "John D'Souza",
    doctor: "Dr. Rajesh Kumar",
    specialization: "Cardiology",
    time: "2026-03-14T14:00:00",
    status: "scheduled",
    type: "teleconsult",
    location: "Fortis Hospital, Delhi",
    reason: "Heart palpitations follow-up",
  },
  {
    id: "4",
    patient: "Meena Iyer",
    doctor: "Dr. Anitha Ramachandran",
    specialization: "Dermatology",
    time: "2026-03-14T11:00:00",
    status: "confirmed",
    type: "in_person",
    location: "Apollo Hospital, Chennai",
    reason: "Skin rash",
  },
  {
    id: "5",
    patient: "Rahul Verma",
    doctor: "Dr. Suresh Patel",
    specialization: "Orthopedics",
    time: "2026-03-12T10:00:00",
    status: "completed",
    type: "in_person",
    location: "Max Hospital, Saket",
    reason: "Knee pain",
  },
  {
    id: "6",
    patient: "Amit Singh",
    doctor: "Dr. Priya Sharma",
    specialization: "General Medicine",
    time: "2026-03-10T09:30:00",
    status: "cancelled",
    type: "in_person",
    location: "Apollo Clinic, Connaught Place",
    reason: "Fever",
  },
];

export default function AppointmentsContent() {
  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [viewMode, setViewMode] = useState<"list" | "calendar">("list");

  const filteredAppointments = SAMPLE_APPOINTMENTS.filter((appt) => {
    const matchesSearch =
      appt.patient.toLowerCase().includes(searchQuery.toLowerCase()) ||
      appt.doctor.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesStatus =
      statusFilter === "all" || appt.status === statusFilter;
    return matchesSearch && matchesStatus;
  });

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
            Appointments
          </motion.h1>
          <p className="text-sm text-muted-foreground mt-1">
            Manage clinical appointments and schedules
          </p>
        </div>
        <motion.button
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          className="flex items-center gap-2 rounded-xl gradient-primary px-5 py-2.5 text-sm font-semibold text-white shadow-lg shadow-blue-500/25"
        >
          <Plus className="h-4 w-4" /> New Appointment
        </motion.button>
      </div>

      {/* Filters */}
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex flex-wrap items-center gap-3 mb-6"
      >
        <div className="relative flex-1 max-w-sm">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <input
            type="text"
            placeholder="Search patients or doctors..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full rounded-xl border border-border bg-white pl-10 pr-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary"
          />
        </div>
        <div className="flex gap-1.5 rounded-xl border border-border bg-white p-1">
          {["all", "scheduled", "confirmed", "completed", "cancelled"].map(
            (status) => (
              <button
                key={status}
                onClick={() => setStatusFilter(status)}
                className={`rounded-lg px-3 py-1.5 text-xs font-medium transition-colors ${
                  statusFilter === status
                    ? "bg-primary text-white"
                    : "text-muted-foreground hover:bg-muted"
                }`}
              >
                {status === "all" ? "All" : status.charAt(0).toUpperCase() + status.slice(1)}
              </button>
            )
          )}
        </div>
        <div className="flex gap-1.5 rounded-xl border border-border bg-white p-1">
          <button
            onClick={() => setViewMode("list")}
            className={`rounded-lg px-3 py-1.5 text-xs font-medium ${
              viewMode === "list" ? "bg-primary text-white" : "text-muted-foreground"
            }`}
          >
            List
          </button>
          <button
            onClick={() => setViewMode("calendar")}
            className={`rounded-lg px-3 py-1.5 text-xs font-medium ${
              viewMode === "calendar" ? "bg-primary text-white" : "text-muted-foreground"
            }`}
          >
            Calendar
          </button>
        </div>
      </motion.div>

      {/* Appointment Cards */}
      <div className="space-y-3">
        {filteredAppointments.map((appt, i) => (
          <motion.div
            key={appt.id}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
            className="rounded-2xl bg-white border border-border/50 p-5 shadow-sm hover:shadow-md transition-all group"
          >
            <div className="flex items-start justify-between">
              <div className="flex items-start gap-4">
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary/10 text-primary">
                  <Calendar className="h-5 w-5" />
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <h3 className="text-sm font-semibold">{appt.patient}</h3>
                    <span
                      className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ${
                        STATUS_COLORS[appt.status] || "bg-gray-100 text-gray-600"
                      }`}
                    >
                      {appt.status}
                    </span>
                    {appt.type === "teleconsult" && (
                      <span className="rounded-full bg-purple-100 text-purple-700 px-2 py-0.5 text-[10px] font-semibold">
                        Teleconsult
                      </span>
                    )}
                  </div>
                  <div className="flex items-center gap-4 mt-2 text-xs text-muted-foreground">
                    <span className="flex items-center gap-1">
                      <Stethoscope className="h-3 w-3" />
                      {appt.doctor}
                    </span>
                    <span className="flex items-center gap-1">
                      <Clock className="h-3 w-3" />
                      {new Date(appt.time).toLocaleDateString("en-US", {
                        month: "short",
                        day: "numeric",
                      })}{" "}
                      at{" "}
                      {new Date(appt.time).toLocaleTimeString("en-US", {
                        hour: "numeric",
                        minute: "2-digit",
                      })}
                    </span>
                    <span className="flex items-center gap-1">
                      <MapPin className="h-3 w-3" />
                      {appt.location}
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-muted-foreground">
                    {appt.reason}
                  </p>
                </div>
              </div>
              <div className="flex gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                <button className="rounded-lg bg-muted px-3 py-1.5 text-xs font-medium hover:bg-muted/80">
                  Reschedule
                </button>
                <button className="rounded-lg bg-red-50 text-red-600 px-3 py-1.5 text-xs font-medium hover:bg-red-100">
                  Cancel
                </button>
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      {filteredAppointments.length === 0 && (
        <div className="text-center py-12 text-muted-foreground">
          <Calendar className="h-12 w-12 mx-auto mb-3 opacity-30" />
          <p className="text-sm">No appointments found</p>
        </div>
      )}
    </div>
  );
}
