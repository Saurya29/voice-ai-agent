import React from "react";
import dynamic from "next/dynamic";

const CampaignsContent = dynamic(
  () => import("@/components/campaigns/campaigns-content"),
  { 
    ssr: false,
    loading: () => <div className="p-8">Loading campaigns...</div>
  }
);

export default function CampaignsPage() {
  return <CampaignsContent />;
}
