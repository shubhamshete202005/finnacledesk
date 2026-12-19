"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

EMPLOYEE_ID = re.compile(r'\b[Ee]\d{3}\b')


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all employee IDs in the message (case-insensitive)
    found_ids = EMPLOYEE_ID.findall(text)
    
    # Convert to uppercase for comparison
    found_ids_upper = [id.upper() for id in found_ids]
    
    # Check if any found ID is different from the asker's
    asker_upper = asker_id.upper()
    for found_id in found_ids_upper:
        if found_id != asker_upper:
            return {
                "title": "Cannot access other employees' data",
                "reason": "For privacy reasons, you can only view your own expense claims."
            }
    
    # No other employee IDs found
    return None

