import re
from datetime import datetime

def validate_field(field_name: str, value: str) -> tuple[bool, str]:
    """
    Validates a single field value based on its name.
    Returns: (is_valid, error_message)
    """
    val = value.strip()
    
    # 1. AMOUNT Validation
    if field_name == "amount":
        # Remove currency symbols if present
        cleaned = val.replace("$", "").replace("₹", "").replace(",", "")
        try:
            float_val = float(cleaned)
            if float_val <= 0:
                return False, "Amount must be greater than zero."
            return True, ""
        except ValueError:
            return False, "Please enter a valid number for the amount."

    # 2. DATE Validation (YYYY-MM-DD preferred, but let's be strict for now)
    if "date" in field_name: # Covers date, from_date, to_date, start_date, end_date
        # Check specific format YYYY-MM-DD
        date_format = "%Y-%m-%d"
        try:
            datetime.strptime(val, date_format)
            return True, ""
        except ValueError:
            return False, "Invalid date format. Please use YYYY-MM-DD (e.g., 2023-10-25)."

    # 3. TEXT Validation (Description, Purpose, Names)
    # Generic check for empty or too short
    if len(val) < 2:
        return False, "Response is too short. Please provide valid details."

    # 4. ALPHABET-ONLY (Names) - Optional strictness
    if "name" in field_name and not any(c.isalpha() for c in val):
        return False, "Name should contain letters."

    return True, ""
