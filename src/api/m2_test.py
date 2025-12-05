# src/api/m2_test.py
from src.ingestion.pdf_parser import extract_text
from src.preprocessing.cleaner import clean_text
from src.preprocessing.splitter import split_into_clauses
from src.extraction.rules_extractor import extract_interest, extract_amounts, extract_prepayment_clause, extract_dates
import os, sys, json

def main(pdf="sample.pdf"):
    if len(sys.argv) > 1:
        pdf = sys.argv[1]
    if not os.path.exists(pdf):
        print("Put sample PDF in repo root (sample.pdf) or pass path.")
        return

    raw = extract_text(pdf)
    clean = clean_text(raw)
    print("\n=== CLEAN PREVIEW ===\n", clean[:600], "\n")

    clauses = split_into_clauses(clean)
    print(f"Found {len(clauses)} clauses (showing first 3):")
    for i,c in enumerate(clauses[:3],1):
        print(f"\n-- Clause {i} --\n{c[:350]}")

    extracted = {
        "interest": extract_interest(clean),
        "amounts": extract_amounts(clean),
        "dates": extract_dates(clean)[:5],
        "prepayment_clause": extract_prepayment_clause(clean)
    }
    print("\nEXTRACTED FIELDS:\n", json.dumps(extracted, indent=2))

if __name__ == '__main__':
    main()
