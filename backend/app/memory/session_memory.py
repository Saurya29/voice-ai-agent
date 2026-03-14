"""
Session Memory - Redis-backed fast context memory with TTL
"""
import json
import time
from typing import Optional, Dict, Any, List
from datetime import datetime
import redis.asyncio as redis
from app.config import get_settings

settings = get_settings()


class SessionMemory:
    """
    Fast in-memory session state for active conversations.
    Stored in Redis with configurable TTL (default 30 min).
    
    Stores:
    - Conversation history
    - Pending confirmations
    - Last user intent
    - Current language
    - Active context (doctor, appointment being discussed)
    """

    def __init__(self):
        self.redis_client: Optional[redis.Redis] = None
        self.ttl = settings.REDIS_SESSION_TTL
        self.key_prefix = "session:"

    async def connect(self):
        """Initialize Redis connection."""
        self.redis_client = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )

    async def disconnect(self):
        """Close Redis connection."""
        if self.redis_client:
            await self.redis_client.close()

    def _key(self, session_id: str) -> str:
        return f"{self.key_prefix}{session_id}"

    async def create_session(self, session_id: str, patient_id: Optional[str] = None,
                             language: str = "en") -> Dict[str, Any]:
        """Create a new conversation session."""
        session_data = {
            "session_id": session_id,
            "patient_id": patient_id,
            "language": language,
            "conversation_history": [],
            "pending_confirmation": None,
            "last_intent": None,
            "active_context": {},
            "turn_count": 0,
            "created_at": datetime.utcnow().isoformat(),
            "last_activity": datetime.utcnow().isoformat(),
        }
        await self.redis_client.setex(
            self._key(session_id),
            self.ttl,
            json.dumps(session_data),
        )
        return session_data

    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve session state."""
        data = await self.redis_client.get(self._key(session_id))
        if data:
            # Refresh TTL on access
            await self.redis_client.expire(self._key(session_id), self.ttl)
            return json.loads(data)
        return None

    async def update_session(self, session_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update session state fields."""
        session = await self.get_session(session_id)
        if not session:
            session = await self.create_session(session_id)

        session.update(updates)
        session["last_activity"] = datetime.utcnow().isoformat()

        await self.redis_client.setex(
            self._key(session_id),
            self.ttl,
            json.dumps(session),
        )
        return session

    async def add_message(self, session_id: str, role: str, content: str,
                          metadata: Optional[Dict] = None):
        """Add a message to conversation history."""
        session = await self.get_session(session_id)
        if not session:
            session = await self.create_session(session_id)

        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
        }
        if metadata:
            message["metadata"] = metadata

        session["conversation_history"].append(message)
        session["turn_count"] = len([m for m in session["conversation_history"] if m["role"] == "user"])
        session["last_activity"] = datetime.utcnow().isoformat()

        # Keep last 50 messages to prevent memory bloat
        if len(session["conversation_history"]) > 50:
            session["conversation_history"] = session["conversation_history"][-50:]

        await self.redis_client.setex(
            self._key(session_id),
            self.ttl,
            json.dumps(session),
        )

    async def set_pending_confirmation(self, session_id: str, confirmation: Dict[str, Any]):
        """Set a pending confirmation (e.g., appointment booking awaiting patient confirmation)."""
        await self.update_session(session_id, {"pending_confirmation": confirmation})

    async def clear_pending_confirmation(self, session_id: str):
        """Clear pending confirmation after it's resolved."""
        await self.update_session(session_id, {"pending_confirmation": None})

    async def set_intent(self, session_id: str, intent: str):
        """Update the last detected intent."""
        await self.update_session(session_id, {"last_intent": intent})

    async def set_language(self, session_id: str, language: str):
        """Update the conversation language."""
        await self.update_session(session_id, {"language": language})

    async def set_active_context(self, session_id: str, context: Dict[str, Any]):
        """Update active context (e.g., doctor being discussed)."""
        session = await self.get_session(session_id)
        if session:
            current_context = session.get("active_context", {})
            current_context.update(context)
            await self.update_session(session_id, {"active_context": current_context})

    async def get_conversation_history(self, session_id: str, last_n: int = 10) -> List[Dict]:
        """Get recent conversation history for LLM context."""
        session = await self.get_session(session_id)
        if not session:
            return []
        return session["conversation_history"][-last_n:]

    async def delete_session(self, session_id: str):
        """Delete a session."""
        await self.redis_client.delete(self._key(session_id))

    async def get_active_sessions(self) -> List[str]:
        """Get all active session IDs."""
        keys = []
        async for key in self.redis_client.scan_iter(f"{self.key_prefix}*"):
            keys.append(key.replace(self.key_prefix, ""))
        return keys


# Singleton instance
session_memory = SessionMemory()
