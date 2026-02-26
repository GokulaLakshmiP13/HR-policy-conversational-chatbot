
import os
import json
import re
from groq import Groq
from core.logger import logger

# Initialize Groq client
# Ensure GROQ_API_KEY is in your .env
client = None
try:
    api_key = os.getenv("GROQ_API_KEY")
    if api_key:
        client = Groq(api_key=api_key)
    else:
        logger.warning("GROQ_API_KEY not found. LLM classification will be disabled.")
except Exception as e:
    logger.error(f"Failed to initialize Groq client: {e}")

SYSTEM_PROMPT = """You are the Intelligent Decision Engine for an HR Chatbot. 
Your role is to analyze user queries, classify them into a specific intent, and extract relevant entities to determine the next step.

## Available Intents
1. LEAVE_REQUEST: User wants to apply for time off (PTO, Sick, Casual).
2. CLAIM_REQUEST: User wants to claim expenses (Travel, Food, Medical, etc.).
3. FEEDBACK_SUBMISSION: User wants to provide feedback.
4. POLICY_QUESTION: User asks about HR rules/benefits.
5. GREETING: Simple salutations.
6. UNKNOWN: Inputs that don't match.

## Critical Entities per Intent:
- LEAVE_REQUEST: leave_type, start_date, duration OR end_date, reason
- CLAIM_REQUEST: expense_type, amount, description
- FEEDBACK_SUBMISSION: feedback_type (ANONYMOUS/NAMED), message

## Output Format (JSON Only)
Return a strictly formatted JSON object.
{
  "intent": "LEAVE_REQUEST", 
  "confidence": 0.98,
  "entities": {
    "leave_type": "PTO",
    "duration": "10 days",
    "start_date": "2026-02-15"
  },
  "missing_info": ["start_date"],
  "decision": "ASK_MISSING_INFO", 
  "suggested_response": "I can help with your PTO request. When would you like this to start?"
}

Decisions:
- ASK_MISSING_INFO: Essential entities missing.
- CONFIRM_TRANSACTION: All info present, ask to confirm.
- EXECUTE_TRANSACTION: User explicitly confirmed.
- ANSWER_QUERY: For Policy/Greetings.

Examples:
User: "I want 10 days PTO"
JSON: {"intent": "LEAVE_REQUEST", "entities": {"leave_type": "PTO", "duration": "10"}, "missing_info": ["start_date"], "decision": "ASK_MISSING_INFO"}

User: "Sick leave for tomorrow"
JSON: {"intent": "LEAVE_REQUEST", "entities": {"leave_type": "Sick Leave", "start_date": "tomorrow", "duration": "1 day"}, "decision": "CONFIRM_TRANSACTION"}

User: "What is the policy for remote work?"
JSON: {"intent": "POLICY_QUESTION", "entities": {"topic": "remote work"}, "decision": "ANSWER_QUERY"}
"""

def classify_intent_with_llm(message: str, history: list = None) -> dict:
    """
    Uses Groq (Llama 3) to classify intent and extract entities.
    Returns a dict with intent, entities, decision, etc.
    """
    if not client:
        return {"intent": "UNKNOWN", "decision": "FALLBACK", "error": "LLM_NOT_CONFIGURED"}

    try:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": message}
        ]
        
        # Add minimal history if needed (optional for V1)
        # if history:
        #    ...

        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.0,
            max_tokens=500,
            response_format={"type": "json_object"}
        )

        response_content = completion.choices[0].message.content.strip()
        
        # Parse JSON
        try:
            # Handle potential markdown code blocks if the model adds them (though response_format=json usually prevents this)
            if "```" in response_content:
                match = re.search(r"```(?:json)?(.*?)```", response_content, re.DOTALL)
                if match:
                    response_content = match.group(1).strip()
            
            data = json.loads(response_content)
            return data
            
        except json.JSONDecodeError:
            logger.error(f"LLM JSON Error: {response_content}")
            return {"intent": "UNKNOWN", "decision": "FALLBACK"}

    except Exception as e:
        logger.error(f"LLM Error: {e}")
        return {"intent": "UNKNOWN", "decision": "FALLBACK"}
