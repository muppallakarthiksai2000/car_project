# src/preprocessing/cleaner.py
import re

def normalize_currency(text: str) -> str:
    """
    Replace common currency symbols with 'INR' and remove commas inside numbers.
    Also handle cases where the rupee glyph was rendered oddly (e.g. 'n 5,50,000').
    """
    # common symbols -> token
    text = text.replace("₹", " INR ").replace("Rs.", " INR ").replace("Rs", " INR ").replace("INR", " INR ")
    # handle odd rupee-like single chars often seen from PDFs (e.g., 'n 5,50,000' from exported pdfs)
    # Replace patterns like: 'n 5,50,000', 'N 5,50,000' -> ' INR 5,50,000'
    text = re.sub(r'\b[nN]\s+([0-9]\d{0,2}(?:,[0-9]{2,3})*(?:\.\d+)?)', r' INR \1', text)

    # remove commas in grouped numbers: 1,23,456 or 123,456 -> 123456
    def rm_commas(m):
        return m.group(0).replace(",", "")
    text = re.sub(r"\d{1,3}(?:,\d{2,3})+(?:\.\d+)?", rm_commas, text)
    return text

def clean_text(text: str) -> str:
    # remove simple page numbers "Page 1"
    text = re.sub(r'Page\s*\d+', '', text, flags=re.IGNORECASE)

    # normalize currency tokens and numbers
    text = normalize_currency(text)

    # collapse many whitespace/newlines into single space
    text = re.sub(r'\s+', ' ', text)

    return text.strip()
