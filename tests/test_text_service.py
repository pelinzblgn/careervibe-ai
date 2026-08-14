from io import BytesIO
import pytest
from docx import Document
from src.services.text_service import TextExtractionError,extract_text_from_bytes
def test_txt_extraction():
    assert "Python" in extract_text_from_bytes("cv.txt",("Python developer "*20).encode())
def test_docx_extraction():
    d=Document(); d.add_paragraph("Python SQL Machine Learning Docker Git developer with project experience. "*5)
    b=BytesIO(); d.save(b)
    assert "Machine Learning" in extract_text_from_bytes("cv.docx",b.getvalue())
def test_unsupported_extension():
    with pytest.raises(TextExtractionError): extract_text_from_bytes("cv.exe",b"x"*100)
