"""
Quick test script to verify LLM integration works correctly
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from core.llm_service import classify_intent_with_llm

# Test cases
test_messages = [
    "I want 10 days PTO leave",
    "Hi",
    "What is the remote work policy?",
    "I need to submit a travel claim for $500",
    "Sick leave for tomorrow"
]

print("Testing LLM Integration...\n")
print("=" * 60)

for msg in test_messages:
    print(f"\nUser: {msg}")
    result = classify_intent_with_llm(msg)
    print(f"Result: {result}")
    print("-" * 60)
