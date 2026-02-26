from typing import Dict, Any
from services.interfaces import (
    ILeaveService, IClaimService, IFeedbackService, IEmployeeService,
    LeaveRequestDTO, ClaimRequestDTO, FeedbackDTO
)
from core.policy import handle_policy_question
from core.session import reset_session

class WorkflowEngine:
    def __init__(
        self, 
        leave_service: ILeaveService,
        claim_service: IClaimService,
        feedback_service: IFeedbackService,
        employee_service: IEmployeeService
    ):
        self.leave_service = leave_service
        self.claim_service = claim_service
        self.feedback_service = feedback_service
        self.employee_service = employee_service

    def process(self, user: Dict, message: str, session: Dict) -> Dict:
        intent = session.get("intent")
        step = session.get("step")
        session_id = session.get("id") # Assuming session has ID, or we pass it
        
        # Default Response
        response = {
            "intent": intent,
            "step": step,
            "reply": "I'm not sure what to do.",
            "confidence": 0.5
        }

        if intent == "GREETING":
            return {
                "intent": "GREETING",
                "step": None,
                "reply": f"Hello {user.get('name', 'there')}! 👋 How can I help you today?",
                "confidence": 1.0
            }

        if intent == "LEAVE":
            return self._handle_leave(user, message, session)
            
        if intent == "CLAIM":
            return self._handle_claim(user, message, session)
            
        if intent == "FEEDBACK":
            return self._handle_feedback(user, message, session)

        if intent == "POLICY":
            return self._handle_policy(user, message, session)

        return response

    def _handle_leave(self, user, message, session):
        step = session.get("step")
        data = session.get("data", {})
        
        if step == "ASK_LEAVE_TYPE":
            if data.get("leave_type"): # Pre-filled
                session["step"] = "GET_FROM_DATE"
                return self._handle_leave(user, message, session) # Recurse
            
            # Need to ask
            session["step"] = "GET_LEAVE_TYPE_INPUT"
            return {"intent": "LEAVE", "step": "GET_LEAVE_TYPE_INPUT", "reply": "What type of leave? (PTO, Sick Leave, Casual Leave)", "confidence": 1.0}

        if step == "GET_LEAVE_TYPE_INPUT":
            session["data"]["leave_type"] = message
            session["step"] = "GET_FROM_DATE"
            # Fallthrough to next step? Or return ack?
            # Better to ask next question immediately
            return {"intent": "LEAVE", "step": "GET_FROM_DATE", "reply": "When do you want to start leave? (YYYY-MM-DD)", "confidence": 1.0}

        if step == "GET_FROM_DATE":
             # Validation logic would go here
             session["data"]["from_date"] = message
             session["step"] = "GET_TO_DATE"
             return {"intent": "LEAVE", "step": "GET_TO_DATE", "reply": "Until when? (YYYY-MM-DD)", "confidence": 1.0}

        if step == "GET_TO_DATE":
             session["data"]["to_date"] = message
             session["step"] = "GET_REASON"
             return {"intent": "LEAVE", "step": "GET_REASON", "reply": "What is the reason?", "confidence": 1.0}

        if step == "GET_REASON":
             session["data"]["reason"] = message
             
             # Submit
             dto = LeaveRequestDTO(
                 employee_id=user["id"],
                 leave_type=session["data"]["leave_type"],
                 start_date=session["data"]["from_date"],
                 end_date=session["data"]["to_date"],
                 reason=session["data"]["reason"]
             )
             result = self.leave_service.submit_leave_request(dto)
             ticket_id = result.get("ticket_id", "N/A")
             
             reset_session(user.get("session_id")) # Need session ID
             return {"intent": "LEAVE", "step": "DONE", "reply": f"Leave request submitted successfully! Your ticket ID is: {ticket_id}", "confidence": 1.0}

        return {"intent": "LEAVE", "step": step, "reply": "Continuing leave request...", "confidence": 1.0}

    def _handle_claim(self, user, message, session):
        step = session.get("step")
        data = session.get("data", {})

        if step == "ASK_EVENT_TYPE":
             session["step"] = "GET_EVENT_TYPE"
             return {"intent": "CLAIM", "step": "GET_EVENT_TYPE", "reply": "What is this claim for? (Client Visit, Training, etc.)", "confidence": 1.0}

        if step == "GET_EVENT_TYPE":
             session["data"]["event"] = message
             session["step"] = "ASK_EXPENSE_TYPE"
             return {"intent": "CLAIM", "step": "ASK_EXPENSE_TYPE", "reply": "What expense type? (Travel, Food, Medical)", "confidence": 1.0}
             
        if step == "ASK_EXPENSE_TYPE":
             session["data"]["expense_type"] = message
             session["step"] = "GET_AMOUNT"
             return {"intent": "CLAIM", "step": "GET_AMOUNT", "reply": "Enter amount spent:", "confidence": 1.0}

        if step == "GET_AMOUNT":
             # Basic validation
             img = message.lower().replace(",", "").replace("₹", "").replace("$", "").replace(" rs", "").replace("rs", "").replace("inr", "").replace("rupees", "").replace("rupee", "").strip()
             try:
                 amount_val = float(img)
                 session["data"]["amount"] = amount_val
             except:
                 return {"intent": "CLAIM", "step": "GET_AMOUNT", "reply": "Please enter a valid number.", "confidence": 1.0}

             session["step"] = "GET_DESCRIPTION"
             return {"intent": "CLAIM", "step": "GET_DESCRIPTION", "reply": "Enter short description:", "confidence": 1.0}

        if step == "GET_DESCRIPTION":
             session["data"]["description"] = message
             
             # Submit
             dto = ClaimRequestDTO(
                 employee_id=user["id"],
                 expense_type=session["data"].get("expense_type", "General"),
                 amount=session["data"]["amount"],
                 description=session["data"]["description"]
             )
             result = self.claim_service.submit_claim(dto)
             ticket_id = result.get("ticket_id", "N/A")
             
             return {"intent": "CLAIM", "step": "DONE", "reply": f"Claim submitted successfully! Your ticket ID is: {ticket_id}", "confidence": 1.0}
             
        return {"intent": "CLAIM", "step": step, "reply": "Continuing claim...", "confidence": 1.0}

    def _handle_feedback(self, user, message, session):
        step = session.get("step")
        data = session.get("data", {})
        
        if step == "ASK_FEEDBACK_TYPE":
             session["step"] = "GET_FEEDBACK_TYPE"
             return {"intent": "FEEDBACK", "step": "GET_FEEDBACK_TYPE", "reply": "Type 'Anon' for Anonymous or 'Named' for Named feedback.", "confidence": 1.0}
             
        if step == "GET_FEEDBACK_TYPE":
             ftype = "NAMED"
             if "anon" in message.lower():
                 ftype = "ANONYMOUS"
             session["data"]["feedback_type"] = ftype
             session["step"] = "GET_MESSAGE"
             return {"intent": "FEEDBACK", "step": "GET_MESSAGE", "reply": f"Please enter your {'anonymous ' if ftype=='ANONYMOUS' else ''}feedback:", "confidence": 1.0}

        if step == "GET_MESSAGE":
             dto = FeedbackDTO(
                 employee_id=user["id"],
                 feedback_type=session["data"]["feedback_type"],
                 message=message
             )
             result = self.feedback_service.submit_feedback(dto)
             ticket_id = result.get("ticket_id", "N/A")
             return {"intent": "FEEDBACK", "step": "DONE", "reply": f"Feedback submitted! Your ticket ID is: {ticket_id}", "confidence": 1.0}

        return {"intent": "FEEDBACK", "step": step, "reply": "Processing feedback...", "confidence": 1.0}

    def _handle_policy(self, user, message, session):
        # Access RAG directly (or wrap in policy service)
        result = handle_policy_question(message)
        return {
            "intent": "POLICY",
            "step": "DONE",
            "reply": f"{result['answer']} (Source: {result['source']})",
            "confidence": 0.9
        }
