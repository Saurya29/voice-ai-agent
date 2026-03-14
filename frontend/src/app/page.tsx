import React from "react";
import dynamic from "next/dynamic";

const DashboardContent = dynamic(
  () => import("@/components/dashboard/dashboard-content"),
  { 
    ssr: false,
    loading: () => <div className="p-8">Loading dashboard...</div>
  }
);

export default function DashboardPage() {
  return <DashboardContent />;
}
