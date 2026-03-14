"use client";

import React, { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Phone,
  PhoneOff,
  Mic,
  MicOff,
  Volume2,
  VolumeX,
  Globe,
  Brain,
  Wrench,
  User,
  Bot,
} from "lucide-react";

// Waveform visualizer
function Waveform({ isActive }: { isActive: boolean }) {
  return (
    <div className="flex items-center justify-center gap-1 h-12">
      {Array.from({ length: 8 }).map((_, i) => (
        <div
          key={i}
          className={`w-1.5 rounded-full transition-all duration-300 ${
            isActive
              ? "bg-primary waveform-bar"
              : "bg-muted-foreground/20 h-1"
          }`}
          style={
            isActive
              ? { animationDelay: `${i * 0.1}s` }
              : undefined
          }
        />
      ))}
    </div>
  );
}

// Transcript message
function TranscriptMessage({
  role,
  content,
  language,
  timestamp,
}: {
  role: "user" | "assistant";
  content: string;
  language?: string;
  timestamp: string;
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className={`flex gap-3 ${role === "user" ? "flex-row-reverse" : ""}`}
    >
      <div
        className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full ${
          role === "user"
            ? "bg-primary text-primary-foreground"
            : "bg-gradient-to-br from-purple-500 to-indigo-600 text-white"
        }`}
      >
        {role === "user" ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
      </div>
      <div
        className={`max-w-[75%] rounded-2xl px-4 py-3 ${
          role === "user"
            ? "bg-primary text-primary-foreground rounded-tr-md"
            : "bg-muted rounded-tl-md"
        }`}
      >
        <p className="text-sm">{content}</p>
        <div className="flex items-center gap-2 mt-1">
          <span className="text-[10px] opacity-60">{timestamp}</span>
          {language && (
            <span className="text-[10px] opacity-60 uppercase">{language}</span>
          )}
        </div>
      </div>
    </motion.div>
  );
}

export default function LiveCallConsole() {
  const [isConnected, setIsConnected] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [isMuted, setIsMuted] = useState(false);
  const [isSpeakerOn, setIsSpeakerOn] = useState(true);
  const [language, setLanguage] = useState("en");
  const [transcript, setTranscript] = useState<
    { role: "user" | "assistant"; content: string; language: string; timestamp: string }[]
  >([]);
  const [reasoningTrace, setReasoningTrace] = useState<string[]>([]);
  const [tools, setTools] = useState<string[]>([]);
  const [latency, setLatency] = useState({ asr: 0, llm: 0, tts: 0, total: 0 });

  const transcriptRef = useRef<HTMLDivElement>(null);
  const ws = useRef<WebSocket | null>(null);
  const mediaRecorder = useRef<MediaRecorder | null>(null);
  const audioChunks = useRef<BlobPart[]>([]);
  const sessionId = useRef<string>("");

  useEffect(() => {
    setTranscript([
      {
        role: "assistant",
        content: "Hello! Welcome to Apollo Clinics. I am ready to help you book an appointment.",
        language: "en",
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      }
    ]);
  }, []);

  useEffect(() => {
    if (transcriptRef.current) {
      transcriptRef.current.scrollTop = transcriptRef.current.scrollHeight;
    }
  }, [transcript, reasoningTrace]);

  // Clean up on unmount
  useEffect(() => {
    return () => {
      if (mediaRecorder.current && mediaRecorder.current.state !== "inactive") {
         mediaRecorder.current.stop();
         mediaRecorder.current.stream.getTracks().forEach(t => t.stop());
      }
      if (ws.current) {
         try {
           ws.current.send(JSON.stringify({ type: "end" }));
         } catch (e) {}
         ws.current.close();
      }
    };
  }, []);

  const startCall = async () => {
    try {
      if (!sessionId.current) {
        sessionId.current = Math.random().toString(36).substring(2, 15);
      }
      
      const wsUrl = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000";
      console.log(`Attempting to connect to WebSocket at: ${wsUrl}/ws/voice/${sessionId.current}`);
      
      ws.current = new WebSocket(`${wsUrl}/ws/voice/${sessionId.current}`);
      
      ws.current.onopen = () => {
        setIsConnected(true);
        ws.current?.send(JSON.stringify({
          patient_id: null,
          language: language
        }));
        setReasoningTrace(prev => [...prev, "WebSocket connected. Waiting for audio..."]);
      };

      ws.current.onmessage = async (event) => {
        if (event.data instanceof Blob) {
           // Audio response received
           if (isSpeakerOn) {
             const url = URL.createObjectURL(event.data);
             const audio = new Audio(url);
             audio.play();
           }
        } else {
           const msg = JSON.parse(event.data);
           const timeStr = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

           if (msg.type === "transcript") {
             setTranscript(p => [...p, { role: "user", content: msg.text, language: msg.language, timestamp: timeStr }]);
             if (msg.language) setLanguage(msg.language);
           } else if (msg.type === "response") {
             setTranscript(p => [...p, { role: "assistant", content: msg.text, language: language, timestamp: timeStr }]);
             if (msg.reasoning_trace) {
               const newTraces = msg.reasoning_trace.map((t: any) => `[${t.node}] ${t.output || 'Agent action'}`);
               setReasoningTrace(p => [...p, ...newTraces]);
             }
             if (msg.tools_used && msg.tools_used.length > 0) {
               setTools(prev => {
                  const merged = new Set([...prev, ...msg.tools_used]);
                  return Array.from(merged);
               });
             }
           } else if (msg.type === "metrics") {
             setLatency({
               asr: Math.round(msg.data.asr_latency_ms || 0),
               llm: Math.round(msg.data.llm_inference_ms || 0),
               tts: Math.round(msg.data.tts_latency_ms || 0),
               total: Math.round(msg.data.total_latency_ms || 0)
             });
           }
        }
      };

      ws.current.onerror = (error) => {
        console.error("WebSocket error:", error);
        setReasoningTrace(prev => [...prev, "WebSocket connection error"]);
      };

      ws.current.onclose = () => {
        setIsConnected(false);
        setReasoningTrace(prev => [...prev, "WebSocket disconnected"]);
      };

      // Get microphone access
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorder.current = new MediaRecorder(stream, { mimeType: 'audio/webm' });
      
      mediaRecorder.current.ondataavailable = (e) => {
        if (e.data.size > 0) audioChunks.current.push(e.data);
      };
      
      mediaRecorder.current.onstop = () => {
        const audioBlob = new Blob(audioChunks.current, { type: 'audio/webm' });
        audioChunks.current = [];
        if (ws.current && ws.current.readyState === WebSocket.OPEN && !isMuted) {
          setReasoningTrace(prev => [...prev, "Sending audio block to server..."]);
          ws.current.send(audioBlob);
        }
      };

    } catch (error) {
       console.error("Failed to start call", error);
       alert("Microphone access denied or websocket failed. Make sure backend is running on port 8000.");
    }
  };

  const endCall = () => {
     if (mediaRecorder.current && mediaRecorder.current.state !== "inactive") {
        mediaRecorder.current.stop();
        mediaRecorder.current.stream.getTracks().forEach(t => t.stop());
     }
     if (ws.current) {
        try {
          ws.current.send(JSON.stringify({ type: "end" }));
        } catch (e) {}
        ws.current.close();
     }
     setIsConnected(false);
     setIsRecording(false);
  };

  const startRecording = () => {
    if (!mediaRecorder.current || isMuted) return;
    audioChunks.current = [];
    mediaRecorder.current.start();
    setIsRecording(true);
  };

  const stopRecording = () => {
    if (!mediaRecorder.current || mediaRecorder.current.state === "inactive") return;
    mediaRecorder.current.stop();
    setIsRecording(false);
  };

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
            Live Call Console
          </motion.h1>
          <p className="text-sm text-muted-foreground mt-1">
            Real-time voice conversation with AI agent
          </p>
        </div>
        <div className="flex gap-3">
          {isConnected && (
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onMouseDown={startRecording}
              onMouseUp={stopRecording}
              onMouseLeave={stopRecording}
              onTouchStart={startRecording}
              onTouchEnd={stopRecording}
              className={`flex items-center gap-2 rounded-xl px-6 py-3 text-sm font-semibold text-white shadow-lg transition-all ${
                isRecording
                  ? "bg-red-500 shadow-red-500/40 animate-pulse"
                  : "bg-orange-500 hover:bg-orange-600 shadow-orange-500/25 cursor-pointer"
              }`}
            >
              <Mic className="h-4 w-4" /> {isRecording ? "Recording... Release to send" : "Hold to Talk"}
            </motion.button>
          )}

          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={isConnected ? endCall : startCall}
            className={`flex items-center gap-2 rounded-xl px-6 py-3 text-sm font-semibold text-white shadow-lg transition-all ${
              isConnected
                ? "bg-red-500 hover:bg-red-600 shadow-red-500/25"
                : "gradient-primary shadow-blue-500/25 hover:shadow-blue-500/40"
            }`}
          >
            {isConnected ? (
              <>
                <PhoneOff className="h-4 w-4" /> End Call
              </>
            ) : (
              <>
                <Phone className="h-4 w-4" /> Start Live Call
              </>
            )}
          </motion.button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        {/* Main Call Area */}
        <div className="lg:col-span-2 space-y-5">
          {/* Call Status */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="rounded-2xl bg-white border border-border/50 p-6 shadow-sm"
          >
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-3">
                {isConnected && (
                  <span className="live-indicator h-3 w-3 rounded-full bg-green-500" />
                )}
                <span className="text-sm font-semibold">
                  {isConnected ? "Call Active" : "Ready"}
                </span>
                <div className="flex items-center gap-1 rounded-full bg-muted px-2.5 py-0.5">
                  <Globe className="h-3 w-3" />
                  <span className="text-xs font-medium uppercase">{language}</span>
                </div>
              </div>
              <div className="flex gap-2">
                <button
                  onClick={() => setIsMuted(!isMuted)}
                  className={`rounded-xl p-2.5 transition-colors ${
                    isMuted ? "bg-red-100 text-red-600" : "bg-muted text-muted-foreground hover:bg-muted/80"
                  }`}
                  title="Mute Microphone"
                >
                  {isMuted ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
                </button>
                <button
                  onClick={() => setIsSpeakerOn(!isSpeakerOn)}
                  className={`rounded-xl p-2.5 transition-colors ${
                    !isSpeakerOn ? "bg-red-100 text-red-600" : "bg-muted text-muted-foreground hover:bg-muted/80"
                  }`}
                  title="Toggle Speaker Output"
                >
                  {isSpeakerOn ? <Volume2 className="h-4 w-4" /> : <VolumeX className="h-4 w-4" />}
                </button>
              </div>
            </div>

            {/* Waveform */}
            <div className="flex items-center justify-center py-4">
              <Waveform isActive={isConnected || isRecording} />
            </div>

            {/* Latency metrics */}
            {isConnected && (
              <div className="grid grid-cols-4 gap-3 mt-4">
                {[
                  { label: "ASR", value: latency.asr, color: "text-blue-600" },
                  { label: "LLM", value: latency.llm, color: "text-purple-600" },
                  { label: "TTS", value: latency.tts, color: "text-green-600" },
                  { label: "E2E", value: latency.total, color: "text-orange-600" },
                ].map((m) => (
                  <div key={m.label} className="text-center rounded-xl bg-muted/40 p-2">
                    <p className="text-[10px] text-muted-foreground">{m.label}</p>
                    <p className={`text-sm font-bold ${m.color}`}>{m.value}ms</p>
                  </div>
                ))}
              </div>
            )}
          </motion.div>

          {/* Transcript */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="rounded-2xl bg-white border border-border/50 shadow-sm"
          >
            <div className="p-4 border-b border-border/50">
              <h3 className="text-sm font-semibold">Live Transcript</h3>
            </div>
            <div
              ref={transcriptRef}
              className="p-4 space-y-4 max-h-[400px] overflow-y-auto"
            >
              <AnimatePresence>
                {transcript.map((msg, i) => (
                  <TranscriptMessage key={i} {...msg} />
                ))}
              </AnimatePresence>
            </div>
          </motion.div>
        </div>

        {/* Right Sidebar */}
        <div className="space-y-5">
          {/* Agent Reasoning */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="rounded-2xl bg-white border border-border/50 shadow-sm"
          >
            <div className="p-4 border-b border-border/50 flex items-center gap-2">
              <Brain className="h-4 w-4 text-purple-500" />
              <h3 className="text-sm font-semibold">Agent Reasoning</h3>
            </div>
            <div className="p-4 space-y-2 max-h-64 overflow-y-auto">
              <AnimatePresence>
                {reasoningTrace.map((trace, i) => (
                  <motion.div
                    key={i}
                    initial={{ opacity: 0, x: -10 }}
                    animate={{ opacity: 1, x: 0 }}
                    className="flex items-start gap-2"
                  >
                    <div className="mt-1.5 h-1.5 w-1.5 rounded-full bg-purple-400 shrink-0" />
                    <p className="text-xs text-muted-foreground">{trace}</p>
                  </motion.div>
                ))}
              </AnimatePresence>
            </div>
          </motion.div>

          {/* Tools Used */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="rounded-2xl bg-white border border-border/50 shadow-sm"
          >
            <div className="p-4 border-b border-border/50 flex items-center gap-2">
              <Wrench className="h-4 w-4 text-orange-500" />
              <h3 className="text-sm font-semibold">Tools Used</h3>
            </div>
            <div className="p-4 space-y-2">
              {tools.length > 0 ? (
                tools.map((tool, i) => (
                  <motion.div
                    key={i}
                    initial={{ opacity: 0, scale: 0.9 }}
                    animate={{ opacity: 1, scale: 1 }}
                    className="flex items-center gap-2 rounded-lg bg-orange-50 px-3 py-2"
                  >
                    <div className="h-2 w-2 rounded-full bg-orange-400" />
                    <span className="text-xs font-medium text-orange-700">
                      {tool}
                    </span>
                  </motion.div>
                ))
              ) : (
                <p className="text-xs text-muted-foreground">
                  No tools executed yet
                </p>
              )}
            </div>
          </motion.div>

          {/* Call Info */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="rounded-2xl bg-white border border-border/50 p-4 shadow-sm"
          >
            <h3 className="text-sm font-semibold mb-3">Call Details</h3>
            <div className="space-y-2 text-xs">
              <div className="flex justify-between">
                <span className="text-muted-foreground">Patient</span>
                <span className="font-medium">Guest User</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Session ID</span>
                <span className="font-medium">{sessionId.current || '--'}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Direction</span>
                <span className="font-medium">Inbound</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Status</span>
                <span className="font-medium">{isConnected ? "Connected" : "Disconnected"}</span>
              </div>
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  );
}
