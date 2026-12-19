"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: lower case, strip, collapse internal spaces to one."""
    return re.sub(r"\s+", " ", (vendor or "").strip()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Parse and prepare data
    grade = claim["grade"]
    amount = float(claim["amount"])
    vendor = claim["vendor"]
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Build duplicate set once for O(1) lookup
    duplicate_set = {
        (_normalize_vendor(c["vendor"]), c["expense_date"])
        for c in earlier_claims
    }
    
    # FIN-001: Meal limit check
    meal_limit = rules["meal_limit"].get(grade)
    if meal_limit is not None:
        fin001_passed = amount <= meal_limit
        fin001_checked = f"₹{amount:,.2f} against limit ₹{meal_limit:,.2f} for grade {grade}"
    else:
        fin001_passed = False
        fin001_checked = f"grade '{grade}' not found in meal limits"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # FIN-003: Deadline check (30 days passes, 31 fails)
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    fin003_checked = f"{age_days} days old (expense date {expense_date.isoformat()}, max {max_age} days)"
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Within deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # FIN-008: Duplicate check
    normalized_vendor = _normalize_vendor(vendor)
    expense_date_str = claim["expense_date"]
    is_duplicate = (normalized_vendor, expense_date_str) in duplicate_set
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        fin008_checked = f"duplicate found: vendor '{vendor}' on {expense_date_str}"
    else:
        fin008_checked = f"no duplicate: vendor '{vendor}' on {expense_date_str}"
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Determine decision and decided_by based on rule outcomes
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Apply rules in order: FIN-008 (duplicate) first, then FIN-003 (deadline), then overall
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and fin008_passed:
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # FIN-001 failed or any other unclear case
        decision = "manager_review"
        decided_by = ""
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }

