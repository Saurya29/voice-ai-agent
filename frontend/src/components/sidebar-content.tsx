"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion } from "framer-motion";
import {
  LayoutDashboard,
  Phone,
  Calendar,
  Megaphone,
  Stethoscope,
  Users,
  FileText,
  Activity,
  HeartPulse,
} from "lucide-react";

const navigation = [
  { name: "Dashboard", href: "/", icon: LayoutDashboard },
  { name: "Live Call", href: "/live-call", icon: Phone },
  { name: "Appointments", href: "/appointments", icon: Calendar },
  { name: "Campaigns", href: "/campaigns", icon: Megaphone },
  { name: "Doctors", href: "/doctors", icon: Stethoscope },
  { name: "Patients", href: "/patients", icon: Users },
  { name: "System Logs", href: "/logs", icon: FileText },
  { name: "Latency", href: "/latency", icon: Activity },
];

export default function SidebarContent() {
  const pathname = usePathname();
  
  return (
    <aside className="fixed left-0 top-0 z-40 h-screen w-64 border-r border-border/50 bg-white/80 backdrop-blur-xl">
      {/* Logo */}
      <div className="flex h-16 items-center gap-3 border-b border-border/50 px-6">
        <div className="flex h-9 w-9 items-center justify-center rounded-xl gradient-primary shadow-lg shadow-blue-500/25">
          <HeartPulse className="h-5 w-5 text-white" />
        </div>
        <div>
          <h1 className="text-sm font-bold text-foreground tracking-tight">VoiceAI</h1>
          <p className="text-[10px] font-medium text-muted-foreground">Clinical Agent</p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="mt-4 px-3 space-y-1">
        {navigation.map((item) => {
          const isActive = pathname === item.href;
          return (
            <Link key={item.name} href={item.href}>
              <motion.div
                className={`relative flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-200 ${
                  isActive
                    ? "bg-primary/10 text-primary"
                    : "text-muted-foreground hover:bg-muted hover:text-foreground"
                }`}
                whileHover={{ x: 2 }}
                whileTap={{ scale: 0.98 }}
              >
                {isActive && (
                  <motion.div
                    layoutId="activeNav"
                    className="absolute left-0 top-1/2 -translate-y-1/2 w-1 h-6 rounded-r-full bg-primary"
                    transition={{ type: "spring", stiffness: 300, damping: 30 }}
                  />
                )}
                <item.icon className={`h-4.5 w-4.5 ${isActive ? "text-primary" : ""}`} />
                {item.name}
              </motion.div>
            </Link>
          );
        })}
      </nav>

      {/* Status */}
      <div className="absolute bottom-4 left-3 right-3">
        <div className="rounded-xl bg-gradient-to-br from-medical-50 to-medical-100 p-4 border border-medical-200/50">
          <div className="flex items-center gap-2 mb-2">
            <span className="live-indicator h-2 w-2 rounded-full bg-green-500" />
            <span className="text-xs font-semibold text-medical-700">System Online</span>
          </div>
          <p className="text-[10px] text-medical-600">
            3 languages active · Voice pipeline ready
          </p>
        </div>
      </div>
    </aside>
  );
}
