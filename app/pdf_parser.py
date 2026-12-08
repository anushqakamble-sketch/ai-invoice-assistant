import pdfplumber
import pytesseract


import pdfplumber
import pytesseract

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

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