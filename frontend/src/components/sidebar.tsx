"use client";

import React from "react";
import dynamic from "next/dynamic";

// Dynamically import SidebarContent to avoid any hydration/hook issues 
// with usePathname and framer-motion in the sidebar.
const SidebarContent = dynamic(
  () => import("./sidebar-content"),
  { 
    ssr: false,
    loading: () => (
      <div className="fixed left-0 top-0 h-screen w-64 border-r border-border/50 bg-white" />
    )
  }
);

export default function Sidebar() {
  return <SidebarContent />;
}
