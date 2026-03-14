import React from "react";
import dynamic from "next/dynamic";

const PatientsContent = dynamic(
  () => import("@/components/patients/patients-content"),
  { 
    ssr: false,
    loading: () => <div className="p-8">Loading patients...</div>
  }
);

export default function PatientsPage() {
  return <PatientsContent />;
}
