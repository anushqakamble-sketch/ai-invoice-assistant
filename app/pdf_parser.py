import os
from pathlib import Path

import pdfplumber
import pytesseract

tesseract_command = os.getenv("TESSERACT_CMD")
windows_default = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
if tesseract_command:
    pytesseract.pytesseract.tesseract_cmd = tesseract_command
elif os.name == "nt" and windows_default.is_file():
    pytesseract.pytesseract.tesseract_cmd = str(windows_default)

def extract_text(
    file_path: str,
    preserve_layout: bool = True
) -> str:

    text = []

    with pdfplumber.open(file_path) as pdf:

        for page in pdf.pages:

            page_text = page.extract_text(
                layout=preserve_layout
            )

            # Fall back to OCR if no readable text exists
            if not page_text or not page_text.strip():

                print(f"Running OCR on page {page.page_number}")

                image = page.to_image(resolution=300).original

                page_text = pytesseract.image_to_string(image)

            if page_text and page_text.strip():
                text.append(page_text)

    return "\n".join(text)
