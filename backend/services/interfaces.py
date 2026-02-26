from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from pydantic import BaseModel

# --- DATA MODELS (DTOs) ---

class LeaveRequestDTO(BaseModel):
    employee_id: str
    leave_type: str
    start_date: str
    end_date: str
    reason: str
    status: str = "Pending"

class ClaimRequestDTO(BaseModel):
    employee_id: str
    expense_type: str
    amount: float
    description: str
    status: str = "Pending"

class FeedbackDTO(BaseModel):
    employee_id: str
    feedback_type: str # "ANONYMOUS" or "NAMED"
    message: str
    sentiment: Optional[str] = None

# --- SERVICE INTERFACES ---

class IEmployeeService(ABC):
    @abstractmethod
    def get_employee(self, employee_id: str) -> Dict:
        """Get employee details like ID, Name, Role"""
        pass

    @abstractmethod
    def get_leave_balance(self, employee_id: str, leave_type: str) -> int:
        """Get remaining leave balance for a specific type"""
        pass

class ILeaveService(ABC):
    @abstractmethod
    def submit_leave_request(self, request: LeaveRequestDTO) -> Dict:
        """Submit a new leave request"""
        pass

    @abstractmethod
    def get_leave_history(self, employee_id: str) -> List[Dict]:
        """Get past leave requests"""
        pass

class IClaimService(ABC):
    @abstractmethod
    def submit_claim(self, request: ClaimRequestDTO) -> Dict:
        """Submit a new expense claim"""
        pass

class IFeedbackService(ABC):
    @abstractmethod
    def submit_feedback(self, feedback: FeedbackDTO) -> Dict:
        """Submit employee feedback"""
        pass
