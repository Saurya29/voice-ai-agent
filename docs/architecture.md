# System Architecture

## Full Architecture Diagram

```mermaid
graph TB
    subgraph Frontend["Frontend (Next.js 14)"]
        UI["Dashboard UI"]
        WRT["WebRTC Audio"]
        WSC["WebSocket Client"]
    end

    subgraph API["API Gateway (FastAPI)"]
        REST["REST API Routes"]
        WSS["WebSocket Server"]
        MW["Middleware<br/>CORS / Latency / Auth"]
    end

    subgraph Voice["Voice Processing Layer"]
        ASR["Streaming ASR<br/>(Deepgram Nova-2)"]
        LD["Language Detector<br/>(EN/HI/TA)"]
        TTS["TTS Engine<br/>(ElevenLabs)"]
        VP["Voice Pipeline<br/>Barge-in Handler"]
    end

    subgraph Agent["Agent Layer (LangGraph)"]
        ORCH["Agent Orchestrator"]
        TOOLS["Tool Suite"]
        LLM["LLM<br/>(GPT-4o)"]

        subgraph ToolList["Agent Tools"]
            T1["BookAppointment"]
            T2["RescheduleAppointment"]
            T3["CancelAppointment"]
            T4["CheckDoctorAvailability"]
            T5["GetPatientHistory"]
            T6["SavePatientPreference"]
            T7["CampaignScheduler"]
        end
    end

    subgraph Memory["Memory Layer"]
        SM["Session Memory<br/>(Redis, 30min TTL)"]
        LTM["Long-term Memory<br/>(PostgreSQL)"]
    end

    subgraph Schedule["Scheduling Engine"]
        SE["Slot Manager"]
        CD["Conflict Detector"]
        AS["Alternative Suggester"]
    end

    subgraph Campaign["Campaign System"]
        CS["Campaign Manager"]
        CQ["Celery Queue<br/>(Redis Broker)"]
        CW["Celery Workers"]
        CB["Celery Beat<br/>(Scheduler)"]
    end

    subgraph Data["Data Layer"]
        PG[("PostgreSQL 15<br/>Patients, Doctors,<br/>Appointments")]
        RD[("Redis 7<br/>Sessions, Cache,<br/>Task Queue")]
    end

    subgraph Monitor["Observability"]
        LM["Latency Monitor"]
        OT["OpenTelemetry"]
        SL["Structured Logging<br/>(structlog)"]
    end

    %% Connections
    UI --> REST
    WRT --> WSC
    WSC --> WSS

    WSS --> VP
    VP --> ASR
    ASR --> LD
    LD --> ORCH
    ORCH --> LLM
    ORCH --> TOOLS
    TOOLS --> T1 & T2 & T3 & T4 & T5 & T6 & T7
    ORCH --> TTS
    TTS --> VP
    VP --> WSS

    T1 & T2 & T3 --> SE
    SE --> CD
    CD --> AS
    T4 --> SE
    T5 --> LTM
    T6 --> LTM
    T7 --> CS

    ORCH --> SM
    SM --> RD
    LTM --> PG
    SE --> PG
    CS --> CQ
    CQ --> CW
    CB --> CQ
    CW --> VP

    REST --> PG
    MW --> LM
    LM --> OT
    LM --> SL
```

## Component Descriptions

### Frontend (Next.js 14)
- **Dashboard UI**: 8-page healthcare SaaS dashboard with TailwindCSS + ShadCN UI
- **WebRTC Audio**: Real-time audio capture and playback via browser APIs
- **WebSocket Client**: Bidirectional communication for voice sessions

### API Gateway (FastAPI)
- **REST Routes**: CRUD for patients, doctors, appointments, campaigns
- **WebSocket Server**: Real-time voice session management
- **Middleware**: CORS, response latency tracking, request logging

### Voice Processing Layer
- **Deepgram ASR**: Nova-2 model for streaming speech-to-text (EN/HI/TA)
- **Language Detector**: Multi-strategy detection (script, keyword, statistical)
- **ElevenLabs TTS**: Multilingual neural text-to-speech
- **Voice Pipeline**: Orchestrates ASR→Agent→TTS with barge-in support

### Agent Layer (LangGraph)
- **Orchestrator**: State graph with classify→execute→respond flow
- **GPT-4o LLM**: Multilingual reasoning and response generation
- **7 Specialized Tools**: Appointment CRUD, availability, preferences, campaigns

### Memory Layer
- **Session Memory (Redis)**: Active conversation state with 30-min TTL
- **Long-term Memory (PostgreSQL)**: Patient profiles, preferences, history

### Scheduling Engine
- **Slot Manager**: 30-minute interval slot generation
- **Conflict Detector**: Double-booking, past-time, unavailability checks
- **Alternative Suggester**: Finds nearest available slots on conflict

### Campaign System
- **Campaign Manager**: CRUD with start/pause/cancel lifecycle
- **Celery Queue**: Redis-backed async task distribution
- **Celery Workers**: Execute outbound calls with retry logic
- **Celery Beat**: Periodic checks for scheduled campaigns and reminders

### Data Layer
- **PostgreSQL 15**: Patients, doctors, appointments, campaigns, call logs
- **Redis 7**: Session memory, Celery broker/backend, caching

### Observability
- **Latency Monitor**: Per-stage pipeline latency (ASR, LLM, TTS, E2E)
- **OpenTelemetry**: Distributed tracing and metrics export
- **Structured Logging**: JSON-formatted logs via structlog

## Data Flow

### Inbound Voice Call
```
Patient speaks → WebRTC → WebSocket → Deepgram ASR (150ms)
→ Language Detection (5ms) → LangGraph Agent + GPT-4o (200ms)
→ Tool Execution (if needed) → ElevenLabs TTS (100ms)
→ WebSocket → WebRTC → Patient hears response
Total: ~450ms end-to-end
```

### Outbound Campaign
```
Campaign Scheduled → Celery Beat detects → Enqueue calls
→ Celery Worker picks call → Voice Pipeline initiates
→ Conversation with patient → Record outcome → Update DB
```
