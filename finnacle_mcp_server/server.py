"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """Input validation for get_my_expense_claims: accepts no parameters."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the authenticated employee's expense claims.
    
    This tool takes no input and returns the expense claims for the employee who is asking.
    The employee is identified by the system automatically; the AI model cannot specify an employee.
    
    Input: None. This tool accepts no parameters.
    
    Returns: A JSON list of expense claim objects, sorted newest first by submission date.
    Each claim object contains:
    - claim_id: The claim identifier (e.g., "EXP-0033")
    - employee_id: The employee who submitted the claim (e.g., "E017")
    - expense_date: When the expense occurred, in YYYY-MM-DD format (e.g., "2026-12-07")
    - vendor: The vendor or merchant name (e.g., "The Bay Leaf")
    - category: Expense category (e.g., "client_entertainment", "meal", "local_conveyance")
    - amount: Amount in rupees, as a number (e.g., 4200 or 420.50)
    - status: Claim status (e.g., "pending", "approved", "rejected")
    - decided_by: Who approved/rejected the claim, or empty if pending
    - submitted_on: When the claim was submitted, in YYYY-MM-DD format (e.g., "2026-12-08")
    
    Returns an empty list if the employee has no claims.
    """
    # Step 4: Get and validate the asker_id
    asker_id = asker_id_from(ctx)
    if not asker_id:
        raise ValueError("No asker_id in request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 5: Read and parse the CSV file
    # server.py is in finnacle_mcp_server/, so go up one level to find data/
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    
    all_claims = []
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    # Step 6: Filter for the employee's claims
    employee_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    
    # Step 7: Sort by submission date, newest first
    # submitted_on is in YYYY-MM-DD format, which sorts correctly as strings
    sorted_claims = sorted(employee_claims, key=lambda c: c["submitted_on"], reverse=True)
    
    # Step 8: Return as JSON
    return json.dumps(sorted_claims, ensure_ascii=False)
