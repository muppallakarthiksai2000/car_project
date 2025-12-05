import pdfplumber

def extract_text(path: str) -> str:
    """
    Simple extractor using pdfplumber (works if the PDF has selectable text).
    """
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"
    return text
