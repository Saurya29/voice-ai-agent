import type { Metadata } from "next";
import "./globals.css";
import Sidebar from "@/components/sidebar";

export const metadata: Metadata = {
  title: "VoiceAI - Clinical Appointment Booking Agent",
  description:
    "Real-time multilingual voice AI agent for clinical appointment management. Supports English, Hindi, and Tamil.",
  keywords: ["voice ai", "clinical", "appointment", "booking", "multilingual"],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="min-h-screen bg-background">
        <Sidebar />
        <main className="ml-64 min-h-screen">
          <div className="p-6 lg:p-8">{children}</div>
        </main>
      </body>
    </html>
  );
}
