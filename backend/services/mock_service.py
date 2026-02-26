import json
import os
import uuid
from datetime import datetime
from typing import Dict, List, Optional
from .interfaces import (
    IEmployeeService, ILeaveService, IClaimService, IFeedbackService,
    LeaveRequestDTO, ClaimRequestDTO, FeedbackDTO
)

# Constants for Data Files
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
LEAVE_FILE = os.path.join(DATA_DIR, "leave_requests.json")
TICKETS_FILE = os.path.join(DATA_DIR, "tickets.json")
FEEDBACK_FILE = os.path.join(DATA_DIR, "feedback.json")

# Helper to Read/Write JSON
def read_json_file(filepath: str) -> List[Dict]:
    if not os.path.exists(filepath):
        return []
    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except Exception:
        return []

def write_json_file(filepath: str, data: List[Dict]):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w") as f:
        json.dump(data, f, indent=4)

# --- MOCK DATA FOR EMPLOYEES (From hrms_mock.py) ---
MOCK_EMPLOYEES = {
    "EMP-001": {
        "id": "EMP-001",
        "name": "John Doe",
        "role": "Senior Developer",
        "employment_type": "Full-Time",
        "active": True
    },
    "EMP-002": {
        "id": "EMP-002",
        "name": "Jane Smith",
        "role": "Intern",
        "employment_type": "Intern",
        "active": True
    }
}

MOCK_LEAVE_BALANCES = {
    "EMP-001": {"PTO": 15, "Sick Leave": 10, "Casual Leave": 5},
    "EMP-002": {"PTO": 5, "Sick Leave": 3, "Casual Leave": 2}
}

# --- IMPLEMENTATIONS ---

class MockEmployeeService(IEmployeeService):
    def get_employee(self, employee_id: str) -> Optional[Dict]:
        return MOCK_EMPLOYEES.get(employee_id)

    def get_leave_balance(self, employee_id: str, leave_type: str) -> int:
        balances = MOCK_LEAVE_BALANCES.get(employee_id, {})
        return balances.get(leave_type, 0)

class MockLeaveService(ILeaveService):
    def submit_leave_request(self, request: LeaveRequestDTO) -> Dict:
        # Load existing
        requests = read_json_file(LEAVE_FILE)
        leave_tickets_file = os.path.join(DATA_DIR, "leave_tickets.json")
        tickets = read_json_file(leave_tickets_file)
        
        # Create record
        leave_id = uuid.uuid4().hex[:8].upper()
        record = request.model_dump()
        record["id"] = f"LR-{leave_id}"
        record["submitted_at"] = str(datetime.now())
        
        # Simulate Deduction (In-Memory for Mock)
        if request.employee_id in MOCK_LEAVE_BALANCES:
            current = MOCK_LEAVE_BALANCES[request.employee_id].get(request.leave_type, 0)
            if current >= 0: # minimal check
                MOCK_LEAVE_BALANCES[request.employee_id][request.leave_type] = max(0, current - 1) # Simple deduction logic

        # Save leave request
        requests.append(record)
        write_json_file(LEAVE_FILE, requests)
        
        # Create ticket for leave request
        ticket_id = f"LT-{leave_id}"
        ticket = {
            "id": ticket_id,
            "leave_request_id": f"LR-{leave_id}",
            "employee_id": request.employee_id,
            "leave_type": request.leave_type,
            "start_date": request.start_date,
            "end_date": request.end_date,
            "status": "PENDING",
            "created_at": str(datetime.now())
        }
        
        tickets.append(ticket)
        write_json_file(leave_tickets_file, tickets)
        
        # Return both leave request and ticket info
        return {
            **record,
            "ticket_id": ticket_id
        }

    def get_leave_history(self, employee_id: str) -> List[Dict]:
        all_requests = read_json_file(LEAVE_FILE)
        return [r for r in all_requests if r.get("employee_id") == employee_id]

class MockClaimService(IClaimService):
    def submit_claim(self, request: ClaimRequestDTO) -> Dict:
        tickets = read_json_file(TICKETS_FILE)
        
        ticket = {
            "ticket_id": f"TKT-{uuid.uuid4().hex[:8]}",
            "employee_id": request.employee_id,
            "claim_type": request.expense_type,
            "data": {
                "amount": str(request.amount),
                "note": request.description,
                "event": "General" # Placeholder
            },
            "status": request.status,
            "created_at": str(datetime.now()),
            "storage_mode": "local_fallback"
        }
        
        tickets.append(ticket)
        write_json_file(TICKETS_FILE, tickets)
        return ticket

class MockFeedbackService(IFeedbackService):
    def submit_feedback(self, feedback: FeedbackDTO) -> Dict:
        feedbacks = read_json_file(FEEDBACK_FILE)
        feedback_tickets_file = os.path.join(DATA_DIR, "feedback_tickets.json")
        tickets = read_json_file(feedback_tickets_file)
        
        # Create feedback record
        feedback_id = uuid.uuid4().hex[:8]
        record = {
            "id": feedback_id,
            "type": feedback.feedback_type,
            "user": "HIDDEN" if feedback.feedback_type == "ANONYMOUS" else feedback.employee_id,
            "message": feedback.message,
            "timestamp": str(datetime.now())
        }
        
        if feedback.sentiment:
            record["classification"] = feedback.sentiment
            
        feedbacks.append(record)
        write_json_file(FEEDBACK_FILE, feedbacks)
        
        # Create ticket for feedback
        ticket_id = f"FT-{feedback_id.upper()}"
        ticket = {
            "id": ticket_id,
            "feedback_id": feedback_id,
            "employee_id": "ANONYMOUS" if feedback.feedback_type == "ANONYMOUS" else feedback.employee_id,
            "message": feedback.message,
            "status": "OPEN",
            "created_at": str(datetime.now())
        }
        
        tickets.append(ticket)
        write_json_file(feedback_tickets_file, tickets)
        
        # Return both feedback and ticket info
        return {
            **record,
            "ticket_id": ticket_id
        }
