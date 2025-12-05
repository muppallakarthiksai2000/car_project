# src/risk_detection/risk_rules.py
from typing import Dict, Any
import re

def _safe_float_percent(s: str):
    try:
        return float(str(s).replace('%','').strip())
    except Exception:
        return None

def detect_risks(extracted: Dict[str,Any]) -> Dict[str,Any]:
    flags = {}
    interest = extracted.get('interest')
    val = _safe_float_percent(interest)
    if val is not None:
        if val >= 20.0:
            flags['VERY_HIGH_INTEREST'] = {"value": interest, "severity": "CRITICAL", "reason": "Interest >= 20%"}
        elif val >= 15.0:
            flags['HIGH_INTEREST'] = {"value": interest, "severity": "HIGH", "reason": "Interest >= 15%"}
        elif val >= 12.0:
            flags['MEDIUM_INTEREST'] = {"value": interest, "severity": "MEDIUM", "reason": "Interest >= 12%"}
        else:
            flags['INTEREST_OK'] = {"value": interest, "severity":"LOW", "reason":"Interest below 12% threshold"}
    else:
        if interest:
            flags['UNCERTAIN_INTEREST'] = {"value": interest, "severity":"LOW", "reason":"Could not parse interest rate text"}

    # Prepayment penalty
    prep = extracted.get('prepayment_clause')
    if prep:
        # detect percent within clause
        m = re.search(r'(\d+(?:\.\d+)?)\s*%', prep)
        if m:
            pval = float(m.group(1))
            if pval >= 5.0:
                severity = "HIGH"
            else:
                severity = "MEDIUM"
            flags['PREPAYMENT_PENALTY'] = {"value": prep, "severity": severity, "reason": f"Prepayment penalty mentions {pval}%"}
        else:
            flags['PREPAYMENT_PENALTY'] = {"value": prep, "severity":"MEDIUM", "reason":"Prepayment penalty mentioned but percentage not found"}

    # Ambiguous fees (improved)
    clauses_text = (extracted.get('clauses_text') or "").lower()
    if 'fee' in clauses_text:
        # look for cap/limit/max words
        if not any(k in clauses_text for k in ['cap','limit','capped','maximum','max','not exceed']):
            flags['AMBIG_FEES'] = {"severity":"MEDIUM", "reason":"Fees are mentioned without explicit cap/limit"}

    # Late fee and grace period detection
    if 'late' in clauses_text or 'late payment' in clauses_text or 'late fee' in clauses_text:
        # try to find numeric amount or per day
        m = re.search(r'late.*?(\d+(?:,\d{2,3})*(?:\.\d+)?)(?:\s*per\s*(day|month|annum)?)?', clauses_text, flags=re.IGNORECASE)
        if m:
            flags['LATE_FEE'] = {"severity":"LOW", "reason": f"Late fee mentioned: {m.group(0)}"}
        else:
            flags['LATE_FEE'] = {"severity":"LOW", "reason":"Late fee mentioned (amount not found)"}

    # Balloon payment detection
    if 'balloon' in clauses_text:
        flags['BALLOON_PAYMENT'] = {"severity":"HIGH", "reason":"Balloon payment clause detected (large final payment)"}

    # Negative amortization / interest-only hints
    if any(x in clauses_text for x in ['interest only', 'negative amortiz', 'deferred interest']):
        flags['NEGATIVE_AMORTIZATION'] = {"severity":"HIGH", "reason":"Potential interest-only or negative amortization clause detected"}

    # Add summary count
    flags['_summary_count'] = len(flags)
    return flags
