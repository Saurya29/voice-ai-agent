import React from "react";
import dynamic from "next/dynamic";

const AppointmentsContent = dynamic(
  () => import("@/components/appointments/appointments-content"),
  { 
    ssr: false,
    loading: () => <div className="p-8">Loading appointments...</div>
  }
);

export default function AppointmentsPage() {
  return <AppointmentsContent />;
}
