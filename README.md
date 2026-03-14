# 🏥 Real-Time Multilingual Voice AI Agent for Clinical Appointment Booking

A production-grade AI-powered voice agent system that enables real-time multilingual conversations with patients to book, reschedule, cancel, and manage clinical appointments. Supports **English**, **Hindi**, and **Tamil** with sub-450ms response latency.

![Architecture](docs/architecture.md)

## ✨ Key Features

- **Real-Time Voice Conversations** — Streaming ASR → LLM Agent → TTS pipeline with <450ms latency
- **Multilingual Support** — Automatic language detection for English, Hindi, and Tamil
- **Agentic Architecture** — LangGraph-based agent with 7 specialized clinical tools
- **Dual Memory System** — Redis session memory + PostgreSQL long-term patient memory
- **Smart Scheduling** — Conflict detection, alternative slot suggestion, doctor availability management
- **Outbound Campaigns** — Appointment reminders and follow-up calls via Celery job queue
- **Production Dashboard** — 8-page healthcare SaaS UI with live call console, analytics, and monitoring
- **Barge-in Handling** — Interrupt support for natural conversation flow
- **Observability** — OpenTelemetry integration with latency tracking at every pipeline stage

## 🏗 Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                        FRONTEND (Next.js 14)                        │
│  Dashboard │ Live Call │ Appointments │ Campaigns │ Monitoring       │
│                    WebRTC Audio Stream                               │
└───────────────────────┬──────────────────────────────────────────────┘
                        │ WebSocket / REST
┌───────────────────────▼──────────────────────────────────────────────┐
│                     API GATEWAY (FastAPI)                            │
│              REST Routes │ WebSocket Endpoints                       │
└──┬────────────┬──────────┬────────────┬──────────┬───────────────────┘
   │            │          │            │          │
┌──▼──┐   ┌────▼───┐  ┌───▼────┐  ┌────▼───┐  ┌──▼──────────┐
│Voice│   │ Agent  │  │Memory  │  │Schedule│  │  Campaign   │
│Pipe │   │LangGrph│  │Redis+PG│  │Engine  │  │  Celery Q   │
└─────┘   └────────┘  └────────┘  └────────┘  └─────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (recommended)

### Using Docker Compose (Recommended)

```bash
# Clone the repository
git clone <repo-url>
cd voice-ai-agent

# Copy environment variables
cp .env.example .env
# Edit .env with your API keys (OpenAI, Deepgram, ElevenLabs)

# Start all services
docker-compose up -d

# Access the dashboard
open http://localhost:3000
```

### Manual Setup

#### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Seed sample data
python -m app.seed

# Start the server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

#### Celery Worker (for campaigns)

```bash
cd backend
celery -A app.campaigns.celery_app worker --loglevel=info
celery -A app.campaigns.celery_app beat --loglevel=info
```

## 📁 Project Structure

```
voice-ai-agent/
├── frontend/                  # Next.js 14 + TypeScript + TailwindCSS + ShadCN
│   ├── src/
│   │   ├── app/              # App router pages
│   │   ├── components/       # Reusable UI components
│   │   ├── lib/              # Utilities and API client
│   │   └── hooks/            # Custom React hooks
│   └── package.json
├── backend/                   # Python FastAPI
│   ├── app/
│   │   ├── main.py           # FastAPI application entry
│   │   ├── config.py         # Configuration management
│   │   ├── models/           # SQLAlchemy database models
│   │   ├── schemas/          # Pydantic request/response schemas
│   │   ├── api/              # REST and WebSocket routes
│   │   ├── services/         # Business logic layer
│   │   ├── agent/            # LangGraph orchestration + tools
│   │   ├── voice/            # ASR, TTS, voice pipeline
│   │   ├── memory/           # Redis session + PostgreSQL long-term
│   │   ├── scheduler/        # Appointment scheduling engine
│   │   ├── campaigns/        # Celery outbound campaign system
│   │   └── monitoring/       # Latency tracking + OpenTelemetry
│   ├── tests/                # pytest test suite
│   ├── alembic/              # Database migrations
│   ├── requirements.txt
│   └── Dockerfile
├── infra/                     # Infrastructure configs
├── docs/                      # Architecture documentation
├── docker-compose.yml
├── .env.example
└── README.md
```

## 🔑 Environment Variables

| Variable | Description |
|----------|-------------|
| `OPENAI_API_KEY` | OpenAI API key for GPT-4o |
| `DEEPGRAM_API_KEY` | Deepgram API key for streaming ASR |
| `ELEVENLABS_API_KEY` | ElevenLabs API key for TTS |
| `DATABASE_URL` | PostgreSQL connection string |
| `REDIS_URL` | Redis connection string |
| `SECRET_KEY` | Application secret key |

## 📊 Dashboard Pages

| Page | Description |
|------|-------------|
| **Dashboard** | KPI cards, call volume trends, appointment statistics |
| **Live Call Console** | Real-time voice call with transcript, agent reasoning, waveform |
| **Appointments** | Calendar view, booking management, status tracking |
| **Campaigns** | Outbound campaign creation, scheduling, analytics |
| **Doctor Availability** | Doctor profiles, slot management, schedule editor |
| **Patient History** | Patient records, appointment timeline, preferences |
| **System Logs** | Agent reasoning traces, searchable event logs |
| **Latency Monitor** | Real-time pipeline latency charts (ASR/LLM/TTS) |

## 🩺 Supported Languages

- 🇬🇧 **English** — Full conversational support
- 🇮🇳 **Hindi** (हिन्दी) — Full conversational support
- 🇮🇳 **Tamil** (தமிழ்) — Full conversational support

Language is automatically detected and persisted per patient profile.

## 📈 Performance Targets

| Metric | Target |
|--------|--------|
| End-to-end latency | < 450ms |
| ASR processing | < 150ms |
| LLM inference | < 200ms |
| TTS generation | < 100ms |

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14, TypeScript, TailwindCSS, ShadCN UI, Framer Motion |
| Backend | Python FastAPI, SQLAlchemy, Alembic |
| AI/Voice | OpenAI GPT-4o, Deepgram ASR, ElevenLabs TTS |
| Agent | LangGraph orchestration |
| Database | PostgreSQL 15 |
| Cache/Memory | Redis 7 |
| Queue | Celery + Redis |
| Observability | OpenTelemetry |
| Deployment | Docker Compose |

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
