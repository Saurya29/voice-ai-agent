"use client";

import React from "react";
import { motion } from "framer-motion";
import {
  Stethoscope,
  Plus,
  MapPin,
  Clock,
  Globe,
  Calendar,
  Edit2,
} from "lucide-react";
import { LANGUAGE_LABELS } from "@/lib/utils";

const SAMPLE_DOCTORS = [
  {
    id: "1",
    name: "Dr. Priya Sharma",
    specialization: "General Medicine",
    qualification: "MBBS, MD",
    location: "Apollo Clinic, Connaught Place, Delhi",
    availableDays: ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
    slotTime: "9:00 AM - 5:00 PM",
    languages: ["en", "hi"],
    isActive: true,
    totalAppointments: 245,
  },
  {
    id: "2",
    name: "Dr. Rajesh Kumar",
    specialization: "Cardiology",
    qualification: "MBBS, DM Cardiology",
    location: "Fortis Hospital, Vasant Kunj, Delhi",
    availableDays: ["Monday", "Wednesday", "Friday"],
    slotTime: "10:00 AM - 4:00 PM",
    languages: ["en", "hi"],
    isActive: true,
    totalAppointments: 189,
  },
  {
    id: "3",
    name: "Dr. Lakshmi Venkatesh",
    specialization: "Pediatrics",
    qualification: "MBBS, MD Pediatrics",
    location: "MIOT Hospital, Manapakkam, Chennai",
    availableDays: ["Monday", "Tuesday", "Thursday", "Friday", "Saturday"],
    slotTime: "9:00 AM - 6:00 PM",
    languages: ["en", "ta"],
    isActive: true,
    totalAppointments: 312,
  },
  {
    id: "4",
    name: "Dr. Suresh Patel",
    specialization: "Orthopedics",
    qualification: "MBBS, MS Orthopedics",
    location: "Max Hospital, Saket, Delhi",
    availableDays: ["Tuesday", "Thursday", "Saturday"],
    slotTime: "10:00 AM - 3:00 PM",
    languages: ["en", "hi"],
    isActive: true,
    totalAppointments: 156,
  },
  {
    id: "5",
    name: "Dr. Anitha Ramachandran",
    specialization: "Dermatology",
    qualification: "MBBS, MD Dermatology",
    location: "Apollo Hospital, Greams Road, Chennai",
    availableDays: ["Monday", "Wednesday", "Friday"],
    slotTime: "11:00 AM - 5:00 PM",
    languages: ["en", "ta", "hi"],
    isActive: true,
    totalAppointments: 201,
  },
];

const SPECIALIZATION_COLORS: Record<string, string> = {
  "General Medicine": "bg-blue-100 text-blue-700",
  Cardiology: "bg-red-100 text-red-700",
  Pediatrics: "bg-green-100 text-green-700",
  Orthopedics: "bg-orange-100 text-orange-700",
  Dermatology: "bg-purple-100 text-purple-700",
};

export default function DoctorsContent() {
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
            Doctor Availability
          </motion.h1>
          <p className="text-sm text-muted-foreground mt-1">
            Manage doctor profiles and schedules
          </p>
        </div>
        <motion.button
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          className="flex items-center gap-2 rounded-xl gradient-primary px-5 py-2.5 text-sm font-semibold text-white shadow-lg shadow-blue-500/25"
        >
          <Plus className="h-4 w-4" /> Add Doctor
        </motion.button>
      </div>

      {/* Doctor Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
        {SAMPLE_DOCTORS.map((doctor, i) => (
          <motion.div
            key={doctor.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
            className="rounded-2xl bg-white border border-border/50 p-6 shadow-sm hover:shadow-lg transition-all group"
          >
            {/* Header */}
            <div className="flex items-start justify-between mb-4">
              <div className="flex items-center gap-3">
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary/10 text-primary">
                  <Stethoscope className="h-6 w-6" />
                </div>
                <div>
                  <h3 className="text-sm font-bold">{doctor.name}</h3>
                  <span
                    className={`inline-block mt-0.5 rounded-full px-2 py-0.5 text-[10px] font-semibold ${
                      SPECIALIZATION_COLORS[doctor.specialization] || "bg-gray-100 text-gray-700"
                    }`}
                  >
                    {doctor.specialization}
                  </span>
                </div>
              </div>
              <button className="rounded-lg p-2 text-muted-foreground opacity-0 group-hover:opacity-100 hover:bg-muted transition-all">
                <Edit2 className="h-4 w-4" />
              </button>
            </div>

            {/* Details */}
            <div className="space-y-2.5 text-xs text-muted-foreground">
              <p className="text-xs font-medium text-foreground/70">{doctor.qualification}</p>

              <div className="flex items-start gap-2">
                <MapPin className="h-3.5 w-3.5 shrink-0 mt-0.5" />
                <span>{doctor.location}</span>
              </div>

              <div className="flex items-center gap-2">
                <Clock className="h-3.5 w-3.5" />
                <span>{doctor.slotTime}</span>
              </div>

              <div className="flex items-center gap-2">
                <Globe className="h-3.5 w-3.5" />
                <div className="flex gap-1">
                  {doctor.languages.map((lang) => (
                    <span
                      key={lang}
                      className="rounded bg-muted px-1.5 py-0.5 text-[10px] font-medium uppercase"
                    >
                      {lang}
                    </span>
                  ))}
                </div>
              </div>

              <div className="flex items-center gap-2">
                <Calendar className="h-3.5 w-3.5" />
                <div className="flex flex-wrap gap-1">
                  {["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].map((day) => {
                    const longDay =
                      day === "Mon" ? "Monday" :
                      day === "Tue" ? "Tuesday" :
                      day === "Wed" ? "Wednesday" :
                      day === "Thu" ? "Thursday" :
                      day === "Fri" ? "Friday" : "Saturday";
                    const isAvailable = doctor.availableDays.includes(longDay);
                    return (
                      <span
                        key={day}
                        className={`rounded px-1.5 py-0.5 text-[10px] font-medium ${
                          isAvailable
                            ? "bg-green-100 text-green-700"
                            : "bg-muted text-muted-foreground/40"
                        }`}
                      >
                        {day}
                      </span>
                    );
                  })}
                </div>
              </div>
            </div>

            {/* Footer */}
            <div className="mt-4 pt-3 border-t border-border/50 flex items-center justify-between">
              <span className="text-xs text-muted-foreground">
                {doctor.totalAppointments} total appointments
              </span>
              <span className="flex items-center gap-1 text-xs">
                <span className="h-2 w-2 rounded-full bg-green-500" />
                <span className="text-green-700 font-medium">Active</span>
              </span>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
