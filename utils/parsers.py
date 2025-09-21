import os
from PyPDF2 import PdfReader
from pptx import Presentation

def extract_text_from_file(filepath: str) -> str:
    ext = os.path.splitext(filepath)[-1].lower()
    if ext == ".pdf":
        return extract_text_from_pdf(filepath)
    elif ext == ".pptx":
        return extract_text_from_pptx(filepath)
    elif ext in [".txt", ".md"]:
        return extract_text_from_text(filepath)
    else:
        return extract_text_from_text(filepath)

def extract_text_from_pdf(filepath: str) -> str:
    text = ""
    reader = PdfReader(filepath)
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

def extract_text_from_pptx(filepath: str) -> str:
    text = ""
    prs = Presentation(filepath)
    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text += shape.text + "\n"
    return text

def extract_text_from_text(filepath: str) -> str:
    with open(filepath, 'r', errors='ignore') as f:
        return f.read()
