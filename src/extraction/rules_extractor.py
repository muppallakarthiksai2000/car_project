# src/extraction/rules_extractor.py
import re
from typing import Dict, Optional, List

def extract_interest(text: str) -> Optional[str]:
    patterns = [
        r'(\d+(?:\.\d+)?)\s*%\s*(?:pa|p\.a\.|per annum)?',
        r'interest (?:rate )?(?:of )?(\d+(?:\.\d+)?)\s*%?',
        r'(\d+(?:\.\d+)?)\s*percent'
    ]
    for p in patterns:
        m = re.search(p, text, flags=re.IGNORECASE)
        if m:
            return m.group(1).strip() + '%'
    return None

def extract_amounts(text: str) -> Dict[str,str]:
    out = {}
    # look for 'INR 550000' or 'INR 5,50,000' (cleaner removed commas)
    m = re.search(r'(?:INR)\s*([\d]+(?:\.\d+)?)', text, flags=re.IGNORECASE)
    if m:
        out['currency_amount'] = m.group(1)
    # fallback: any large number (>9999)
    m2 = re.search(r'\b(\d{4,}(?:\.\d+)?)\b', text)
    if m2:
        out.setdefault('first_large_number', m2.group(1))
    return out

def extract_dates(text: str) -> List[str]:
    dates = re.findall(r'\b\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4}\b', text)
    dates += re.findall(r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s*\d{0,4}\b', text, flags=re.IGNORECASE)
    return dates

def extract_prepayment_clause(text: str) -> Optional[str]:
    m = re.search(r'(.{0,200}pre-?payment.{0,200}(penalty|fee|charge).{0,200})', text, flags=re.IGNORECASE|re.DOTALL)
    if m:
        return m.group(0).strip()
    return None
