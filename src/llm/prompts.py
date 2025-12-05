# src/llm/prompts.py
from typing import Dict, Any

SYSTEM_PROMPT = (
    "You are a legal-assistant AI that writes concise, practical negotiation points for car loan/lease contracts. "
    "Output must be valid JSON with fields: 'summary' (string), 'risks' (list), 'negotiation_bullets' (list), and 'email_template' (string). "
    "Use plain language for a non-lawyer. Be conservative: only suggest negotiation points for flagged or low-certainty items."
)

def build_contract_prompt(extraction_json: Dict[str, Any], risk_flags: Dict[str, Any]) -> str:
    """
    Build a clear user prompt (text) to send to an LLM.
    We'll pass both the extracted fields and risk flags so the LLM can produce negotiation points.
    """
    user_instructions = (
        "Here is the extracted contract data (JSON):\n"
        f"{extraction_json}\n\n"
        f"Risk flags: {risk_flags}\n\n"
        "Please do the following and return valid JSON exactly matching the schema in the system prompt:\n"
        "1) Provide a 1-2 line plain-language summary of the contract.\n"
        "2) List the top risks (as a JSON array) with a one-line rationale for each.\n"
        "3) For each risk, provide 1-2 specific negotiation bullets the user can ask the lender.\n"
        "4) Provide a short polite email template (2-6 lines) to the lender requesting changes.\n"
        "Only include items supported by the extracted data or risk flags. If something is uncertain, mention that in the rationale."
    )
    return user_instructions

