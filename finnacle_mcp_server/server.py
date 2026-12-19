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
    """The checked input of get_my_expense_claims: no fields (the tool accepts no input)."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Takes no input. The employee is identified by the system, not by the AI model.
    Returns: a JSON list of the asker's expense claims, newest first (by submission date).
    Each claim has these fields:
    - claim_id: the claim reference (e.g., EXP-0033)
    - employee_id: who filed the claim (matches the asker)
    - expense_date: when the expense occurred, as YYYY-MM-DD
    - vendor: where the money was spent
    - category: expense type (meal, local_conveyance, client_entertainment, etc.)
    - amount: cost in rupees (integer, no paisa)
    - status: approved, pending, or rejected
    - submitted_on: when the claim was filed, as YYYY-MM-DD
    - decided_by: who approved/rejected it (only present for decided claims)
    """
    # Get who is asking from the request context (set by the desk, never by the model)
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if not asker_id:
        raise ValueError("asker_id is missing from request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Read the expense claims CSV
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        # Filter to only this employee's claims
        my_claims = [row for row in reader if row['employee_id'] == asker_id]
    
    # Sort by submission date, newest first
    my_claims.sort(key=lambda c: c['submitted_on'], reverse=True)
    
    # Build the result with selected fields
    result = []
    for claim in my_claims:
        claim_data = {
            "claim_id": claim["claim_id"],
            "employee_id": claim["employee_id"],
            "expense_date": claim["expense_date"],
            "vendor": claim["vendor"],
            "category": claim["category"],
            "amount": int(claim["amount"]),
            "status": claim["status"],
            "submitted_on": claim["submitted_on"]
        }
        # Only include decided_by if it has a value
        if claim["decided_by"]:
            claim_data["decided_by"] = claim["decided_by"]
        result.append(claim_data)
    
    return json.dumps(result, ensure_ascii=False)
