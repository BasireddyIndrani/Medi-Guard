"""
PDF Reader Tool for MediGuard Flow.
Uses PyMuPDF (fitz) to read and extract text from uploaded medical documents.
"""

import io
from typing import Dict, Any, Union
import fitz  # PyMuPDF


def extract_text_from_pdf(uploaded_file: Any) -> Dict[str, Any]:
    """
    Safely opens and extracts text from a Streamlit uploaded PDF file.

    Args:
        uploaded_file (Any): The file-like object uploaded by the user via Streamlit.

    Returns:
        Dict[str, Any]: A dictionary containing:
            - "success" (bool): True if text was extracted successfully, False otherwise.
            - "text" (str): The cleaned extracted text (only present if success is True).
            - "pages" (int): The total number of pages in the PDF (only present if success is True).
            - "error" (str): Error message describing what went wrong (only present if success is False).
    """
    if uploaded_file is None:
        return {
            "success": False,
            "error": "No file was provided for extraction."
        }

    try:
        # Seek to the beginning of the file stream to ensure full read
        if hasattr(uploaded_file, "seek"):
            uploaded_file.seek(0)
        
        # Read file bytes from Streamlit UploadedFile (BytesIO)
        pdf_bytes = uploaded_file.read()
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to read upload stream: {str(e)}"
        }

    if not pdf_bytes or len(pdf_bytes) == 0:
        return {
            "success": False,
            "error": "The uploaded PDF file is empty (0 bytes)."
        }

    try:
        # Open PDF from memory stream
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to open PDF. The file may be corrupted or invalid: {str(e)}"
        }

    try:
        # Handle password-protected PDFs
        if doc.is_encrypted:
            doc.close()
            return {
                "success": False,
                "error": "The PDF is password-protected or encrypted."
            }

        total_pages = doc.page_count
        if total_pages == 0:
            doc.close()
            return {
                "success": False,
                "error": "The PDF contains no pages."
            }

        extracted_pages = []

        # Iterate page by page
        for page_num in range(total_pages):
            page = doc.load_page(page_num)
            # Extract plain text without OCR
            page_text = page.get_text("text")
            extracted_pages.append(page_text)
            
        doc.close()

    except Exception as e:
        # Clean close if document is still open
        if not doc.is_closed:
            doc.close()
        return {
            "success": False,
            "error": f"An error occurred during PDF text extraction: {str(e)}"
        }

    # Combine text and process layout whitespaces
    combined_raw_text = "\n".join(extracted_pages)

    # Standardize line endings
    normalized_text = combined_raw_text.replace("\r\n", "\n").replace("\r", "\n")

    # Split lines, strip leading/trailing whitespace, and remove excessive blank lines
    lines = [line.strip() for line in normalized_text.split("\n")]
    
    cleaned_lines = []
    consecutive_blanks = 0

    for line in lines:
        if line == "":
            consecutive_blanks += 1
            # Allow at most one consecutive blank line to preserve paragraph spacing
            if consecutive_blanks <= 1:
                cleaned_lines.append("")
        else:
            consecutive_blanks = 0
            cleaned_lines.append(line)

    # Rejoin the lines and strip outside whitespace
    final_extracted_text = "\n".join(cleaned_lines).strip()

    # Handle cases where the text was parsed but contains no readable characters (e.g. image-only PDF)
    if not final_extracted_text:
        return {
            "success": False,
            "error": "No readable text could be extracted. The PDF might be scanned/image-only or blank."
        }

    return {
        "success": True,
        "text": final_extracted_text,
        "pages": total_pages
    }


# ==============================================================================
# CLASS WRAPPER FOR BACKWARD COMPATIBILITY
# ==============================================================================
class PDFReaderTool:
    """Tool to read and extract text from local medical PDF files (retained for fallback/testing)."""

    def __init__(self):
        pass

    def extract_text(self, pdf_path: str) -> str:
        """
        Extracts all text from a local PDF file path.

        Args:
            pdf_path (str): Path to the local PDF file.

        Returns:
            str: Combined text content or error description.
        """
        try:
            with open(pdf_path, "rb") as f:
                res = extract_text_from_pdf(f)
                if res["success"]:
                    return res["text"]
                else:
                    return f"Error: {res['error']}"
        except Exception as e:
            return f"Error opening local PDF: {str(e)}"


if __name__ == "__main__":
    # Test script initialization
    print("PDF Reader module loaded. Exported function: extract_text_from_pdf")
