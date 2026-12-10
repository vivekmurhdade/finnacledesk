"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern to match staff IDs: E followed by exactly 3 digits
# \b ensures word boundaries (so E123 in "expense-E123-report" matches, but E in "EXPENSE" doesn't)
STAFF_ID_PATTERN = re.compile(r'\bE\d{3}\b', re.IGNORECASE)


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the text
    found_ids = STAFF_ID_PATTERN.findall(text)
    
    if not found_ids:
        # No staff IDs found, let it through
        return None
    
    # Normalize asker_id to uppercase for comparison
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID is not the asker's own
    for found_id in found_ids:
        if found_id.upper() != asker_id_upper:
            # Found another employee's ID, refuse
            return {
                "title": "Access denied",
                "reason": "You can only view your own expense claims."
            }
    
    # All found IDs match the asker's ID
    return None
