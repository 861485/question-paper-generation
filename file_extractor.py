"""
============================================================
FILE EXTRACTOR UTILITY
============================================================
This module handles text extraction from different file types:
  - PDF files → using pdfplumber
  - DOC/DOCX files → using python-docx (and subprocess for .doc)
  - JPG/PNG Images → using pytesseract OCR
============================================================
"""

import os


def extract_text_from_file(filepath):
    """
    Main function: Detects file type and calls the correct extraction method.
    """
    extension = filepath.rsplit('.', 1)[1].lower()

    if extension == 'pdf':
        return extract_from_pdf(filepath)
    elif extension in ('doc', 'docx'):
        return extract_from_docx(filepath)
    elif extension in ('jpg', 'jpeg', 'png'):
        return extract_from_image(filepath)
    else:
        raise ValueError(f"Unsupported file type: {extension}")

def extract_from_pdf(filepath):
    """
    Extract text from a PDF file using pdfplumber.
    If text extraction fails (scanned PDF), uses OCR via pdf2image + pytesseract.
    """
    try:
        import pdfplumber

        text = ""
        # Open the PDF and iterate through each page
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                # Extract text from each page
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        
        # Check if extracted text is meaningful
        if text and len(text.strip()) > 10:
            return text.strip()
        
        # If no text or very little text, assume scanned PDF - use OCR
        return extract_from_scanned_pdf(filepath)

    except ImportError:
        # If pdfplumber is not installed, try PyPDF2 as backup
        try:
            import PyPDF2
            text = ""
            with open(filepath, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            # Check if extracted text is meaningful
            if text and len(text.strip()) > 10:
                return text.strip()
            
            # If no text, use OCR
            return extract_from_scanned_pdf(filepath)
            
        except ImportError:
            raise ImportError("Install pdfplumber or PyPDF2: pip install pdfplumber")


def extract_from_scanned_pdf(filepath):
    """
    Extract text from a scanned (image-based) PDF using OCR.
    Converts each PDF page to an image, then applies pytesseract.
    """
    try:
        from pdf2image import convert_from_path
        import pytesseract
        
        # Convert PDF to list of images (one per page)
        # poppler_path is auto-detected on Linux/Mac, specify for Windows if needed
        try:
            images = convert_from_path(filepath, dpi=300)
        except Exception:
            # Try with explicit poppler path for Windows
            import os
            poppler_path = os.environ.get('POPPLER_PATH')
            if poppler_path:
                images = convert_from_path(filepath, dpi=300, poppler_path=poppler_path)
            else:
                images = convert_from_path(filepath, dpi=300)
        
        # Extract text from each page image using OCR
        text = ""
        for i, image in enumerate(images):
            page_text = pytesseract.image_to_string(image, config='--oem 3 --psm 6')
            if page_text:
                text += page_text + "\n"
        
        return text.strip()
        
    except ImportError:
        raise ImportError("Install pdf2image and pytesseract: pip install pdf2image pytesseract Pillow")
    except Exception as e:
        raise ValueError(f"OCR failed on scanned PDF: {str(e)}. Ensure Tesseract and Poppler are installed.")

def extract_from_docx(filepath):
    """Extract text from DOC/DOCX files."""
    extension = filepath.rsplit('.', 1)[1].lower()
    if extension == 'doc':
        filepath = convert_doc_to_docx(filepath)
    try:
        from docx import Document
        doc = Document(filepath)
        text = ""
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text += paragraph.text + "\n"
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text += cell.text + "\n"
        return text.strip()
    except ImportError:
        raise ImportError("Install python-docx: pip install python-docx")


def convert_doc_to_docx(filepath):
    """Convert .doc to .docx using LibreOffice."""
    import subprocess
    output_dir = os.path.dirname(filepath)
    try:
        subprocess.run([
            'libreoffice', '--headless', '--convert-to', 'docx',
            '--outdir', output_dir, filepath
        ], timeout=30, check=True)
        new_filepath = filepath.rsplit('.', 1)[0] + '.docx'
        if os.path.exists(new_filepath):
            return new_filepath
    except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.CalledProcessError):
        pass
    raise ValueError("Cannot convert .doc. Please upload as .docx, PDF, or image.")


def extract_from_image(filepath):
    """Extract text from image using OCR (pytesseract)."""
    try:
        import pytesseract
        from PIL import Image
        image = Image.open(filepath)
        text = pytesseract.image_to_string(image, config='--oem 3 --psm 6')
        return text.strip()
    except ImportError:
        raise ImportError("Install pytesseract and Pillow: pip install pytesseract Pillow")
    except Exception as e:
        raise ValueError(f"OCR failed: {str(e)}")