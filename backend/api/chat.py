from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Dict, Any

from core.session import get_session
from core.logger import logger
from core.security import get_current_user
from core.workflow import WorkflowEngine
from core.llm_service import classify_intent_with_llm

from services.mock_service import (
    MockLeaveService, MockClaimService, MockFeedbackService, MockEmployeeService
)

router = APIRouter()

# --- INITIALIZATION ---
# In a real app, use Dependency Injection or a Factory
leave_service = MockLeaveService()
claim_service = MockClaimService()
feedback_service = MockFeedbackService()
employee_service = MockEmployeeService()

workflow_engine = WorkflowEngine(
    leave_service=leave_service,
    claim_service=claim_service,
    feedback_service=feedback_service,
    employee_service=employee_service
)

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatResponse(BaseModel):
    session_id: str
    intent: str
    step: str | None
    reply: str
    confidence: float

def detect_intent_fallback(message: str) -> str:
    msg = message.lower()
    if "claim" in msg: return "CLAIM"
    elif "policy" in msg or "leave" in msg: return "POLICY"
    elif "feedback" in msg: return "FEEDBACK"
    else: return "UNKNOWN"

@router.post("/", response_model=ChatResponse)
def chat(req: ChatRequest, user: Dict[str, Any] = Depends(get_current_user)):
    session = get_session(req.session_id)
    
    # Store user info in session if needed, or just pass to workflow
    session["user_id"] = user["id"]

    logger.info(f"[INPUT] Session={req.session_id} | User={user['id']} | Message='{req.message}'")

    # --- INTENT CLASSIFICATION ---
    # Only if not in active flow
    if session.get("step") is None:
        llm_result = classify_intent_with_llm(req.message)
        logger.info(f"[LLM] Result: {llm_result}")
        
        # Logic to decide if we switch intent
        new_intent = llm_result.get("intent", "UNKNOWN")
        
        # Mappings
        MAPPING = {
            "LEAVE_REQUEST": "LEAVE",
            "CLAIM_REQUEST": "CLAIM",
            "FEEDBACK_SUBMISSION": "FEEDBACK",
            "POLICY_QUESTION": "POLICY",
            "GREETING": "GREETING"
        }
        
        mapped = MAPPING.get(new_intent, "UNKNOWN")
        
        # Update Session Intent
        if mapped != "UNKNOWN":
            session["intent"] = mapped
            
            # Pre-fill entities from LLM into session["data"]
            entities = llm_result.get("entities", {})
            if "data" not in session: session["data"] = {}
            
            # Simple merge of entities (Validation happens in Workflow)
            if mapped == "LEAVE":
                if entities.get("leave_type"): session["data"]["leave_type"] = entities["leave_type"]
                if entities.get("duration"): session["data"]["days_requested"] = entities["duration"]
            elif mapped == "CLAIM":
                 if entities.get("amount"): session["data"]["amount"] = entities["amount"]
                 # ... other fields
    
    # Check if intent is set, if not fallback
    # Check if intent is set, if not fallback
    if not session.get("intent"):
        session["intent"] = detect_intent_fallback(req.message)
    
    # Initialize step for new intents (if step is None)
    if session.get("step") is None and session.get("intent"):
        intent = session["intent"]
        if intent == "FEEDBACK":
            session["step"] = "ASK_FEEDBACK_TYPE"
        elif intent == "LEAVE":
            session["step"] = "ASK_LEAVE_TYPE"
        elif intent == "CLAIM":
            session["step"] = "ASK_EVENT_TYPE"
        elif intent == "POLICY":
            session["step"] = "ANSWER_POLICY"


    # --- PROCESS WORKFLOW ---
    result = workflow_engine.process(user, req.message, session)
    
    # Update session state from result (Workflow returns new state)
    if result.get("intent"): session["intent"] = result["intent"]
    if result.get("step"): session["step"] = result["step"]
    
    # Check for completion (if Step is DONE, maybe reset intent but keep history?)
    # WorkflowEngine currently returns step="DONE" for completion.
    if result.get("step") == "DONE":
        # Reset specific parts or keep intent?
        # Usually we reset intent to None to allow new conversation
        session["intent"] = None
        session["step"] = None
        session["data"] = {}

    return ChatResponse(
        session_id=req.session_id,
        intent=session.get("intent") or "UNKNOWN",
        step=session.get("step"),
        reply=result.get("reply", "Error processing request"),
        confidence=result.get("confidence", 0.5)
    )
