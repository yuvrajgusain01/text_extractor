import io
import pymupdf
import pytesseract
from PIL import Image
from docx import Document
from pptx import Presentation


pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

def extract_text(content: bytes, file_type: str) -> str:

    # PDF text extraction
    if file_type == "application/pdf":
        pdf_document = pymupdf.open(
            stream=content,
            filetype="pdf"
        )
        extracted_text = ""
        for page in pdf_document:
            extracted_text += page.get_text()
        pdf_document.close()
        return extracted_text.strip()

    # Image OCR
    elif file_type in ["image/png", "image/jpeg"]:

        image = Image.open(io.BytesIO(content))

        extracted_text = pytesseract.image_to_string(image)

        return extracted_text.strip()

    #DOCX text extraction

    elif file_type in  ["application/msword","application/vnd.openxmlformats-officedocument.wordprocessingml.document"]:

        docx_file=Document(io.BytesIO(content))
        extracted_text=""
        for paragraph in docx_file.paragraphs:
            extracted_text += paragraph.text+ "\n"

        return extracted_text.strip()

    #PPTX text extraction
    elif file_type == "application/vnd.openxmlformats-officedocument.presentationml.presentation":

        pptx_file=Presentation(io.BytesIO(content))
        extracted_text=""
        for slide in pptx_file.slides:
            for shape in slide.shapes:
                if shape.has_text_frame:
                    extracted_text += shape.text +"\n"

        return extracted_text.strip()

    else:
        raise ValueError("Unsupported file type")
