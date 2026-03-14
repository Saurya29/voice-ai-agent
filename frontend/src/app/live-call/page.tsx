import React from "react";
import dynamic from "next/dynamic";

const LiveCallConsole = dynamic(
  () => import("@/components/live-call/live-call-console"),
  { 
    ssr: false,
    loading: () => (
      <div className="flex h-[400px] items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent" />
      </div>
    )
  }
);

export default function LiveCallPage() {
  return <LiveCallConsole />;
}
