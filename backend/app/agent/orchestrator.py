"""
LangGraph Agent Orchestrator
Implements the agentic architecture for clinical appointment booking.
"""
import json
import time
import uuid
from typing import Dict, Any, List, Optional, TypedDict, Annotated, Sequence
from datetime import datetime
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage, BaseMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from app.agent.tools import AGENT_TOOLS
from app.config import get_settings
import structlog

logger = structlog.get_logger()
settings = get_settings()


# ===== System Prompts =====
SYSTEM_PROMPTS = {
    "en": """You are a professional clinical appointment booking assistant. You help patients book, reschedule, and cancel medical appointments. You are warm, empathetic, and efficient.

Key behaviors:
- Always confirm important details before executing actions (doctor, date, time)
- Suggest alternatives when the requested slot is unavailable
- Be concise but caring in your responses
- If a patient seems confused, guide them step by step
- Remember patient preferences from context provided

Available information about the patient is in the conversation context. Use the tools provided to manage appointments.""",

    "hi": """आप एक पेशेवर क्लिनिकल अपॉइंटमेंट बुकिंग सहायक हैं। आप मरीजों को मेडिकल अपॉइंटमेंट बुक करने, रीशेड्यूल करने और रद्द करने में मदद करते हैं। आप गर्मजोशी से भरे, सहानुभूतिपूर्ण और कुशल हैं।

मुख्य व्यवहार:
- कार्यों को निष्पादित करने से पहले हमेशा महत्वपूर्ण विवरणों की पुष्टि करें (डॉक्टर, तारीख, समय)
- जब अनुरोधित स्लॉट उपलब्ध न हो तो विकल्प सुझाएं
- अपनी प्रतिक्रियाओं में संक्षिप्त लेकिन देखभाल करने वाले बनें
- हिंदी में जवाब दें

उपलब्ध उपकरणों का उपयोग अपॉइंटमेंट प्रबंधित करने के लिए करें।""",

    "ta": """நீங்கள் ஒரு தொழில்முறை மருத்துவ சந்திப்பு முன்பதிவு உதவியாளர். நோயாளிகள் மருத்துவ சந்திப்புகளை முன்பதிவு செய்ய, மறு திட்டமிட மற்றும் ரத்து செய்ய உதவுகிறீர்கள். நீங்கள் அன்பான, அனுதாபமுள்ள மற்றும் திறமையான.

முக்கிய நடத்தைகள்:
- செயல்களை செயல்படுத்துவதற்கு முன் முக்கியமான விவரங்களை எப்போதும் உறுதிப்படுத்தவும்
- கோரிய நேரம் கிடைக்காதபோது மாற்று வழிகளை பரிந்துரைக்கவும்
- தமிழில் பதிலளிக்கவும்

சந்திப்புகளை நிர்வகிக்க வழங்கப்பட்ட கருவிகளைப் பயன்படுத்தவும்.""",
}


# ===== Agent State =====
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], lambda x, y: list(x) + list(y)]
    language: str
    session_id: str
    patient_context: Dict[str, Any]
    reasoning_trace: List[Dict[str, Any]]
    turn_start_time: float
    tools_used: List[str]


class AgentOrchestrator:
    """
    LangGraph-based agent orchestrator for clinical appointment booking.
    
    Graph structure:
    START → agent_node → should_continue → tool_node → agent_node → ... → END
    
    Features:
    - Multilingual system prompts
    - Reasoning trace logging
    - Tool execution tracking
    - Performance monitoring
    """

    def __init__(self):
        llm_kwargs = dict(
            model=settings.OPENAI_MODEL,
            temperature=settings.OPENAI_TEMPERATURE,
            api_key=settings.OPENAI_API_KEY,
            streaming=True,
        )
        if settings.OPENAI_BASE_URL:
            llm_kwargs["base_url"] = settings.OPENAI_BASE_URL
        self.llm = ChatOpenAI(**llm_kwargs)
        self.llm_with_tools = self.llm.bind_tools(AGENT_TOOLS)
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state graph."""
        workflow = StateGraph(AgentState)

        # Add nodes
        workflow.add_node("agent", self._agent_node)
        workflow.add_node("tools", ToolNode(AGENT_TOOLS))

        # Set entry point
        workflow.set_entry_point("agent")

        # Add conditional edges
        workflow.add_conditional_edges(
            "agent",
            self._should_continue,
            {
                "continue": "tools",
                "end": END,
            },
        )
        workflow.add_edge("tools", "agent")

        return workflow.compile()

    async def _agent_node(self, state: AgentState) -> Dict[str, Any]:
        """Main agent reasoning node."""
        messages = list(state["messages"])
        language = state.get("language", "en")
        patient_context = state.get("patient_context", {})

        # Build system message with language and patient context
        system_prompt = SYSTEM_PROMPTS.get(language, SYSTEM_PROMPTS["en"])
        if patient_context:
            context_str = json.dumps(patient_context, indent=2, default=str)
            system_prompt += f"\n\nPatient Context:\n{context_str}"

        # Ensure system message is first
        if not messages or not isinstance(messages[0], SystemMessage):
            messages.insert(0, SystemMessage(content=system_prompt))

        # Record reasoning
        trace_entry = {
            "node": "agent",
            "timestamp": datetime.utcnow().isoformat(),
            "input_messages": len(messages),
            "language": language,
        }

        response = await self.llm_with_tools.ainvoke(messages)

        trace_entry["output"] = response.content[:200] if response.content else "[tool_call]"
        trace_entry["tool_calls"] = [
            tc["name"] for tc in response.tool_calls
        ] if hasattr(response, "tool_calls") else []

        reasoning_trace = list(state.get("reasoning_trace", []))
        reasoning_trace.append(trace_entry)

        return {
            "messages": [response],
            "reasoning_trace": reasoning_trace,
        }

    def _should_continue(self, state: AgentState) -> str:
        """Determine if agent should continue with tool execution or end."""
        messages = state["messages"]
        last_message = messages[-1]

        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "continue"
        return "end"

    async def process_message(
        self,
        user_message: str,
        session_id: str,
        language: str = "en",
        patient_context: Optional[Dict[str, Any]] = None,
        conversation_history: Optional[List[Dict]] = None,
    ) -> Dict[str, Any]:
        """
        Process a user message through the agent pipeline.
        
        Returns:
            {
                "response": str,
                "reasoning_trace": list,
                "tools_used": list,
                "inference_time_ms": float,
            }
        """
        start_time = time.time()

        # Build message history
        messages: List[BaseMessage] = []
        if conversation_history:
            for msg in conversation_history[-10:]:  # Last 10 messages for context
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    messages.append(AIMessage(content=msg["content"]))

        messages.append(HumanMessage(content=user_message))

        # Run the graph
        initial_state: AgentState = {
            "messages": messages,
            "language": language,
            "session_id": session_id,
            "patient_context": patient_context or {},
            "reasoning_trace": [],
            "turn_start_time": start_time,
            "tools_used": [],
        }

        result = await self.graph.ainvoke(initial_state)

        # Extract response
        final_messages = result["messages"]
        response_text = ""
        tools_used = []

        for msg in final_messages:
            if isinstance(msg, AIMessage):
                if msg.content:
                    response_text = msg.content
                if hasattr(msg, "tool_calls") and msg.tool_calls:
                    tools_used.extend([tc["name"] for tc in msg.tool_calls])

        inference_time = (time.time() - start_time) * 1000

        logger.info(
            "agent_response",
            session_id=session_id,
            language=language,
            tools_used=tools_used,
            inference_time_ms=inference_time,
        )

        return {
            "response": response_text,
            "reasoning_trace": result.get("reasoning_trace", []),
            "tools_used": list(set(tools_used)),
            "inference_time_ms": round(inference_time, 2),
        }


# Singleton instance
agent_orchestrator = AgentOrchestrator()
