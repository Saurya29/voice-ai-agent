"""
Voice Pipeline - Streaming ASR → Agent → TTS with latency optimization
"""
import asyncio
import time
import json
import uuid
from typing import Optional, Dict, Any, AsyncGenerator, Callable
from datetime import datetime
import structlog
from app.config import get_settings
from app.voice.language_detector import language_detector
from app.memory.session_memory import session_memory
from app.agent.orchestrator import agent_orchestrator
from app.models.call_log import CallDirection

logger = structlog.get_logger()
settings = get_settings()


class VoicePipeline:
    """
    Real-time voice processing pipeline.
    
    Flow: Audio Input → Streaming ASR → Language Detection → Agent → TTS → Audio Output
    
    Latency optimizations:
    - Partial transcription for faster intent detection
    - Streaming LLM tokens
    - Pre-loaded tool definitions
    - Async pipeline stages
    - Barge-in / interrupt handling
    """

    def __init__(self):
        self.active_sessions: Dict[str, Dict] = {}

    async def start_session(self, session_id: str, patient_id: Optional[str] = None,
                            language: str = "en") -> Dict[str, Any]:
        """Initialize a new voice session."""
        await session_memory.create_session(session_id, patient_id, language)
        
        self.active_sessions[session_id] = {
            "is_speaking": False,
            "is_processing": False,
            "interrupted": False,
            "language": language,
            "patient_id": patient_id,
            "turn_count": 0,
            "start_time": time.time(),
        }

        logger.info("voice_session_started", session_id=session_id, language=language)
        return {"session_id": session_id, "status": "active"}

    async def process_audio_chunk(self, session_id: str, audio_data: bytes,
                                   is_final: bool = False) -> Optional[Dict[str, Any]]:
        """
        Process an audio chunk through the pipeline.
        
        For streaming ASR, partial results are accumulated.
        When is_final=True, the full transcription triggers agent processing.
        """
        session = self.active_sessions.get(session_id)
        if not session:
            return None

        metrics = {
            "session_id": session_id,
            "turn_number": session["turn_count"],
            "pipeline_start": time.time(),
        }

        # ===== Stage 1: ASR (Speech-to-Text) =====
        asr_start = time.time()
        transcript = await self._transcribe_audio(audio_data, session["language"])
        metrics["asr_latency_ms"] = (time.time() - asr_start) * 1000

        if not transcript or not transcript.strip():
            logger.info("empty_transcript_received", session_id=session_id)
            return None

        logger.info("transcript_received", session_id=session_id, transcript=transcript)

        # ===== Stage 2: Language Detection =====
        lang_start = time.time()
        detected_lang, confidence = language_detector.detect_language(transcript)
        metrics["language_detection_ms"] = (time.time() - lang_start) * 1000

        if confidence > 0.6 and detected_lang != session["language"]:
            session["language"] = detected_lang
            await session_memory.set_language(session_id, detected_lang)
            logger.info("language_switched", session_id=session_id,
                       new_language=detected_lang, confidence=confidence)

        # ===== Stage 3: Agent Processing =====
        llm_start = time.time()

        # Get conversation history for context
        history = await session_memory.get_conversation_history(session_id)

        # Get patient context from long-term memory
        patient_context = None
        p_id_str = session.get("patient_id")
        if p_id_str:
            try:
                p_id = uuid.UUID(str(p_id_str))
                from app.memory.long_term_memory import long_term_memory
                from app.database import async_session_factory
                async with async_session_factory() as db:
                    patient_context = await long_term_memory.get_patient_context(db, p_id)
            except (ValueError, TypeError):
                logger.warning("invalid_patient_id_format", patient_id=p_id_str)

        # Check for barge-in (interrupt)
        if session["is_processing"]:
            session["interrupted"] = True
            logger.info("barge_in_detected", session_id=session_id)

        session["is_processing"] = True

        agent_result = await agent_orchestrator.process_message(
            user_message=transcript,
            session_id=session_id,
            language=detected_lang,
            patient_context=patient_context,
            conversation_history=history,
        )
        metrics["llm_inference_ms"] = (time.time() - llm_start) * 1000

        # Check if interrupted during processing
        if session.get("interrupted"):
            session["interrupted"] = False
            session["is_processing"] = False
            return None

        response_text = agent_result["response"]
        logger.info("llm_response_received", session_id=session_id, response_text=response_text)

        # ===== Stage 4: TTS (Text-to-Speech) =====
        logger.info("tts_starting", session_id=session_id)
        tts_start = time.time()
        audio_response = await self._synthesize_speech(response_text, detected_lang)
        metrics["tts_latency_ms"] = (time.time() - tts_start) * 1000

        # ===== Record Metrics =====
        metrics["total_latency_ms"] = (time.time() - metrics["pipeline_start"]) * 1000

        # Update session
        session["is_processing"] = False
        session["is_speaking"] = True
        session["turn_count"] += 1

        # Save conversation turn
        await session_memory.add_message(session_id, "user", transcript)
        await session_memory.add_message(session_id, "assistant", response_text, {
            "tools_used": agent_result["tools_used"],
            "language": detected_lang,
        })

        logger.info(
            "pipeline_complete",
            session_id=session_id,
            total_latency_ms=round(metrics["total_latency_ms"], 2),
            asr_ms=round(metrics["asr_latency_ms"], 2),
            llm_ms=round(metrics["llm_inference_ms"], 2),
            tts_ms=round(metrics["tts_latency_ms"], 2),
        )

        return {
            "transcript": transcript,
            "response_text": response_text,
            "audio_response": audio_response,
            "language": detected_lang,
            "reasoning_trace": agent_result["reasoning_trace"],
            "tools_used": agent_result["tools_used"],
            "metrics": metrics,
        }

    async def handle_interrupt(self, session_id: str):
        """Handle barge-in / interrupt from the user."""
        session = self.active_sessions.get(session_id)
        if session:
            session["interrupted"] = True
            session["is_speaking"] = False
            logger.info("interrupt_handled", session_id=session_id)

    async def end_session(self, session_id: str) -> Dict[str, Any]:
        """End a voice session and return summary."""
        session = self.active_sessions.pop(session_id, None)
        if not session:
            return {"error": "Session not found"}

        # Get final session data
        session_data = await session_memory.get_session(session_id)
        duration = time.time() - session["start_time"]

        # Log call data
        from app.models.call_log import CallLog
        from app.database import async_session_factory

        async with async_session_factory() as db:
            from sqlalchemy import select
            # Check if a log already exists for this session to avoid duplicates
            existing = await db.execute(select(CallLog).filter(CallLog.session_id == session_id))
            if existing.scalars().first():
                logger.info("call_log_already_exists", session_id=session_id)
                return {
                    "session_id": session_id,
                    "duration_seconds": round(duration, 2),
                    "total_turns": session["turn_count"],
                    "language": session["language"],
                }

            try:
                p_id_str = session.get("patient_id")
                p_id = uuid.UUID(str(p_id_str)) if p_id_str else None
                
                call_log = CallLog(
                    session_id=session_id,
                    patient_id=p_id,
                    direction=CallDirection.INBOUND,
                    language_detected=session["language"],
                    duration_seconds=round(duration, 2),
                    transcript=json.dumps(session_data.get("conversation_history", [])) if session_data else None,
                    total_turns=session["turn_count"],
                    ended_at=datetime.utcnow(),
                )
                db.add(call_log)
                await db.commit()
            except (ValueError, TypeError) as e:
                logger.warning("invalid_uuid_in_session", session_id=session_id, error=str(e))
                # Fallback without patient_id
                call_log = CallLog(
                    session_id=session_id,
                    patient_id=None,
                    direction=CallDirection.INBOUND,
                    language_detected=session["language"],
                    duration_seconds=round(duration, 2),
                    transcript=json.dumps(session_data.get("conversation_history", [])) if session_data else None,
                    total_turns=session["turn_count"],
                    ended_at=datetime.utcnow(),
                )
                db.add(call_log)
                import sqlalchemy
                try:
                    await db.commit()
                except Exception:
                    await db.rollback()
            except Exception as e:
                await db.rollback()
                logger.warning("failed_to_save_call_log", session_id=session_id, error=str(e))

        # Clean up session memory
        await session_memory.delete_session(session_id)

        logger.info("voice_session_ended", session_id=session_id,
                    duration=round(duration, 2), turns=session["turn_count"])

        return {
            "session_id": session_id,
            "duration_seconds": round(duration, 2),
            "total_turns": session["turn_count"],
            "language": session["language"],
        }

    async def _transcribe_audio(self, audio_data: bytes, language: str) -> str:
        """
        Transcribe audio using Deepgram streaming ASR.
        In production, this would connect to Deepgram's streaming API.
        """
        try:
            from deepgram import DeepgramClient, PrerecordedOptions

            dg = DeepgramClient(settings.DEEPGRAM_API_KEY)

            language_map = {"en": "en-US", "hi": "hi", "ta": "ta"}

            # Use the recommended REST client instead of deprecated prerecorded
            options = PrerecordedOptions(
                language=language_map.get(language, "en-US"),
                model="nova-2",
                smart_format=True,
            )

            response = await dg.listen.asyncrest.v("1").transcribe_file(
                {"buffer": audio_data, "mimetype": "audio/webm"},
                options
            )

            transcript = response.results.channels[0].alternatives[0].transcript
            return transcript

        except ImportError:
            logger.warning("deepgram_not_available", fallback="mock_transcription")
            return ""
        except Exception as e:
            logger.error("asr_error", error=str(e))
            return ""

    async def _synthesize_speech(self, text: str, language: str) -> Optional[bytes]:
        """
        Synthesize speech using ElevenLabs TTS.
        In production, this would stream audio chunks.
        """
        try:
            from elevenlabs.client import AsyncElevenLabs
            client = AsyncElevenLabs(api_key=settings.ELEVENLABS_API_KEY)

            voice_id = settings.ELEVENLABS_VOICE_ID_EN
            if language == "hi":
                voice_id = settings.ELEVENLABS_VOICE_ID_HI
            elif language == "ta":
                voice_id = settings.ELEVENLABS_VOICE_ID_TA

            audio_stream = await client.generate(
                text=text,
                voice=voice_id,
                model="eleven_multilingual_v2",
            )

            # Accumulate bytes from the async generator
            audio_data = b""
            async for chunk in audio_stream:
                if chunk:
                    audio_data += chunk
            
            return audio_data

        except ImportError:
            logger.warning("elevenlabs_not_available", fallback="no_audio")
            return None
        except Exception as e:
            logger.error("tts_error", error=str(e))
            return None


# Singleton instance
voice_pipeline = VoicePipeline()
