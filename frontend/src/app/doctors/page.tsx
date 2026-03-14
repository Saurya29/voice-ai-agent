import React from "react";
import dynamic from "next/dynamic";

const DoctorsContent = dynamic(
  () => import("@/components/doctors/doctors-content"),
  { 
    ssr: false,
    loading: () => <div className="p-8">Loading doctors...</div>
  }
);

export default function DoctorsPage() {
  return <DoctorsContent />;
}
