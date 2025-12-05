# src/preprocessing/splitter.py
import re
from typing import List

def split_into_clauses(text: str) -> List[str]:
    text = text.replace('\r\n', '\n').replace('\r', '\n')

    # split on headings like "Clause 1", "Section 2", "ARTICLE III", or numbered paragraphs "1."
    heading_re = re.compile(r'(?m)^\s*(Clause|Section|Article|ARTICLE|\d+\.)\s*[:.]?\s*\w*', flags=re.IGNORECASE)

    lines = text.splitlines()
    clauses = []
    cur = []
    for ln in lines:
        if heading_re.match(ln) and cur:
            clauses.append("\n".join(cur).strip())
            cur = [ln]
        else:
            cur.append(ln)
    if cur:
        clauses.append("\n".join(cur).strip())

    # fallback: split by double newline if only one clause found
    if len(clauses) == 1:
        pieces = [p.strip() for p in text.split('\n\n') if p.strip()]
        if len(pieces) > 1:
            return pieces

    return [c for c in clauses if c]
