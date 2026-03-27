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
    
    Parameters:
        filepath (str): Full path to the uploaded file
    
    Returns:
        str: Extracted text from the file
    """
    # Get the file extension (lowercase)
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
    pdfplumber is good at extracting text while preserving layout.
    
    Parameters:
        filepath (str): Path to the PDF file
    
    Returns:
        str: Extracted text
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
        return text.strip()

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
            return text.strip()
        except ImportError:
            raise ImportError("Install pdfplumber or PyPDF2: pip install pdfplumber")


def extract_from_docx(filepath):
    """
    Extract text from DOC/DOCX files.
    - For .docx: Uses python-docx library
    - For .doc: Converts to .docx first using subprocess, then extracts
    
    Parameters:
        filepath (str): Path to the DOC/DOCX file
    
    Returns:
        str: Extracted text
    """
    extension = filepath.rsplit('.', 1)[1].lower()

    # If it's a .doc file (old format), convert to .docx first
    if extension == 'doc':
        filepath = convert_doc_to_docx(filepath)

    try:
        from docx import Document

        # Open the docx file
        doc = Document(filepath)

        text = ""
        # Extract text from each paragraph
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text += paragraph.text + "\n"

        # Also extract text from tables (if any)
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text += cell.text + "\n"

        return text.strip()

    except ImportError:
        raise ImportError("Install python-docx: pip install python-docx")


def convert_doc_to_docx(filepath):
    """
    Convert a .doc file to .docx using LibreOffice (if available).
    Falls back to returning the original path if conversion fails.
    
    Parameters:
        filepath (str): Path to the .doc file
    
    Returns:
        str: Path to the converted .docx file
    """
    import subprocess

    # Output directory is the same as the input file
    output_dir = os.path.dirname(filepath)

    try:
        # Use LibreOffice command line to convert
        subprocess.run([
            'libreoffice', '--headless', '--convert-to', 'docx',
            '--outdir', output_dir, filepath
        ], timeout=30, check=True)

        # The converted file will have .docx extension
        new_filepath = filepath.rsplit('.', 1)[0] + '.docx'
        if os.path.exists(new_filepath):
            return new_filepath

    except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.CalledProcessError):
        pass

    # If conversion fails, raise an error
    raise ValueError("Cannot convert .doc file. Please upload as .docx, PDF, or image instead.")


def extract_from_image(filepath):
    """
    Extract text from an image using OCR (Optical Character Recognition).
    Uses pytesseract which wraps Google's Tesseract OCR engine.
    
    Parameters:
        filepath (str): Path to the image file (JPG/PNG)
    
    Returns:
        str: Extracted text from the image
    """
    try:
        import pytesseract
        from PIL import Image

        # Open the image
        image = Image.open(filepath)

        # Use pytesseract to extract text
        # config '--oem 3 --psm 6' means:
        #   oem 3 = Use the best OCR engine available
        #   psm 6 = Assume the image is a single block of text
        text = pytesseract.image_to_string(image, config='--oem 3 --psm 6')

        return text.strip()

    except ImportError:
        raise ImportError("Install pytesseract and Pillow: pip install pytesseract Pillow")
    except Exception as e:
        raise ValueError(f"OCR failed: {str(e)}. Make sure Tesseract is installed on your system.")