"""
PDF text extraction utility.
"""

import logging
import PyPDF2

logger = logging.getLogger(__name__)


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text content from a PDF file.
    
    Args:
        pdf_path: Path to the PDF file
    
    Returns:
        str: Extracted text content
    
    Raises:
        Exception: If PDF extraction fails
    """
    text = ""
    
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            num_pages = len(pdf_reader.pages)
            logger.info(f"Extracting text from {num_pages} pages")
            
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                except Exception as e:
                    logger.warning(f"Failed to extract page {page_num}: {str(e)}")
                    continue
        
        # Clean up excessive whitespace
        text = ' '.join(text.split())
        
        logger.info(f"Successfully extracted {len(text)} characters")
        return text.strip()
    
    except FileNotFoundError:
        raise Exception(f"PDF file not found: {pdf_path}")
    except PyPDF2.errors.PdfReadError as e:
        raise Exception(f"Invalid or corrupted PDF file: {str(e)}")
    except Exception as e:
        raise Exception(f"Failed to extract PDF text: {str(e)}")


def extract_text_from_file_object(file_object) -> str:
    """
    Extract text from a file object (for in-memory files).
    
    Args:
        file_object: File-like object
    
    Returns:
        str: Extracted text content
    """
    text = ""
    
    try:
        pdf_reader = PyPDF2.PdfReader(file_object)
        
        for page in pdf_reader.pages:
            try:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            except Exception:
                continue
        
        return ' '.join(text.split()).strip()
    
    except Exception as e:
        raise Exception(f"Failed to extract PDF text: {str(e)}")
