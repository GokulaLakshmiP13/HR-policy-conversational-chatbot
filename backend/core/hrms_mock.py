"""
HRMS Mock Service
Simulates Orange HRMS API for development/testing.
Designed with Orange HRMS-compatible data structures for future migration.
"""

from typing import Dict, Optional, List
from datetime import datetime


# Mock Employee Database
MOCK_EMPLOYEES = {
    "EMP-001": {
        "id": "EMP-001",
        "name": "John Doe",
        "email": "john.doe@company.com",
        "role": "Senior Developer",
        "department": "Engineering",
        "active": True,
        "employment_type": "Full-Time",
        "join_date": "2022-01-15"
    },
    "EMP-002": {
        "id": "EMP-002",
        "name": "Jane Smith",
        "email": "jane.smith@company.com",
        "role": "Intern",
        "department": "Marketing",
        "active": True,
        "employment_type": "Intern",
        "join_date": "2025-06-01"
    },
    "EMP-003": {
        "id": "EMP-003",
        "name": "Alice Johnson",
        "email": "alice.johnson@company.com",
        "role": "HR Manager",
        "department": "Human Resources",
        "active": True,
        "employment_type": "Full-Time",
        "join_date": "2020-03-10"
    }
}

# Mock Leave Balances (Orange HRMS uses similar structure)
MOCK_LEAVE_BALANCES = {
    "EMP-001": {
        "PTO": 15,
        "Sick Leave": 10,
        "Casual Leave": 5
    },
    "EMP-002": {
        "PTO": 5,
        "Sick Leave": 3,
        "Casual Leave": 2
    },
    "EMP-003": {
        "PTO": 20,
        "Sick Leave": 12,
        "Casual Leave": 8
    }
}

# Claim Eligibility Rules
CLAIM_ELIGIBILITY_RULES = {
    "Travel": ["Full-Time"],  # Only full-time employees
    "Food Claim": ["Full-Time", "Intern"],
    "Medical Claim": ["Full-Time", "Intern"],
    "Internet Claim": ["Full-Time"],
    "Training Claim": ["Full-Time"],
    "Office Supplies": ["Full-Time", "Intern"]
}


def get_employee_details(employee_id: str) -> Optional[Dict]:
    """
    Retrieve employee details from mock HRMS.
    
    Args:
        employee_id: Employee ID (e.g., "EMP-001")
    
    Returns:
        Employee details dict or None if not found
    """
    return MOCK_EMPLOYEES.get(employee_id)


def get_leave_balance(employee_id: str, leave_type: str) -> int:
    """
    Get remaining leave balance for an employee.
    
    Args:
        employee_id: Employee ID
        leave_type: Type of leave (PTO, Sick Leave, Casual Leave)
    
    Returns:
        Number of days remaining (0 if employee/type not found)
    """
    employee_balances = MOCK_LEAVE_BALANCES.get(employee_id, {})
    return employee_balances.get(leave_type, 0)


def check_claim_eligibility(employee_id: str, claim_type: str) -> bool:
    """
    Check if employee is eligible for a specific claim type.
    
    Args:
        employee_id: Employee ID
        claim_type: Type of claim (Travel, Medical Claim, etc.)
    
    Returns:
        True if eligible, False otherwise
    """
    employee = get_employee_details(employee_id)
    if not employee or not employee.get("active"):
        return False
    
    employment_type = employee.get("employment_type", "")
    eligible_types = CLAIM_ELIGIBILITY_RULES.get(claim_type, [])
    
    return employment_type in eligible_types


def deduct_leave_balance(employee_id: str, leave_type: str, days: int) -> bool:
    """
    Deduct leave days from employee balance (mock operation).
    
    Args:
        employee_id: Employee ID
        leave_type: Type of leave
        days: Number of days to deduct
    
    Returns:
        True if successful, False if insufficient balance
    """
    current_balance = get_leave_balance(employee_id, leave_type)
    if current_balance >= days:
        # In a real system, this would update the database
        MOCK_LEAVE_BALANCES[employee_id][leave_type] -= days
        return True
    return False


def validate_employee(employee_id: str) -> bool:
    """
    Validate if employee exists and is active.
    
    Args:
        employee_id: Employee ID
    
    Returns:
        True if valid and active, False otherwise
    """
    employee = get_employee_details(employee_id)
    return employee is not None and employee.get("active", False)
