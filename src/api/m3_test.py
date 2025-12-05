# src/api/m3_test.py
from src.ingestion.pdf_parser import extract_text
from src.preprocessing.cleaner import clean_text
from src.preprocessing.splitter import split_into_clauses
from src.extraction.rules_extractor import extract_interest, extract_amounts, extract_prepayment_clause
from src.risk_detection.risk_rules import detect_risks
from src.llm.prompts import build_contract_prompt
import os, json, sys

def main(pdf='sample.pdf'):
    if len(sys.argv) > 1:
        pdf = sys.argv[1]
    assert os.path.exists(pdf), f"Put sample PDF at: {pdf}"
    raw = extract_text(pdf)
    clean = clean_text(raw)
    clauses = split_into_clauses(clean)
    extracted = {
        "interest": extract_interest(clean),
        "amounts": extract_amounts(clean),
        "prepayment_clause": extract_prepayment_clause(clean),
        "clauses_text": " ".join(clauses[:10])
    }
    flags = detect_risks(extracted)
    print("\n=== EXTRACTED FIELDS ===")
    print(json.dumps(extracted, indent=2))
    print("\n=== RISK FLAGS ===")
    print(json.dumps(flags, indent=2))

    prompt = build_contract_prompt(extracted, flags)
    print("\n=== LLM PROMPT PREVIEW (first 1000 chars) ===\n")
    print(prompt[:1000])

if __name__ == '__main__':
    main()
