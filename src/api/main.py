from src.ingestion.pdf_parser import extract_text
from src.preprocessing.cleaner import clean_text
import os, sys

def main():
    pdf_path = sys.argv[1] if len(sys.argv) > 1 else "sample.pdf"

    if not os.path.exists(pdf_path):
        print(f"❌ PDF not found: {pdf_path}")
        print("Place a PDF named 'sample.pdf' inside the project folder.")
        return

    # Extract text
    raw = extract_text(pdf_path)
    print("\n=== RAW TEXT (first 500 chars) ===\n")
    print(raw[:500])

    # Clean text
    cleaned = clean_text(raw)
    print("\n=== CLEANED TEXT (first 500 chars) ===\n")
    print(cleaned[:500])

if __name__ == "__main__":
    main()
