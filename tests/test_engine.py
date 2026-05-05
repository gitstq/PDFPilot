"""Tests for PDFPilot engine module."""

import os
import sys
import tempfile
import unittest

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from pdfpilot.engine import PDFEngine, parse_page_ranges, format_size


class TestParsePageRanges(unittest.TestCase):
    """Test page range parsing."""

    def test_all_pages(self):
        result = parse_page_ranges('all', 10)
        self.assertEqual(result, list(range(10)))

    def test_single_page(self):
        result = parse_page_ranges('5', 10)
        self.assertEqual(result, [4])

    def test_range(self):
        result = parse_page_ranges('2-5', 10)
        self.assertEqual(result, [1, 2, 3, 4])

    def test_mixed(self):
        result = parse_page_ranges('1-3,5,7-9', 10)
        self.assertEqual(result, [0, 1, 2, 4, 6, 7, 8])

    def test_out_of_range(self):
        result = parse_page_ranges('1-100', 5)
        self.assertEqual(result, [0, 1, 2, 3, 4])

    def test_duplicate_removal(self):
        result = parse_page_ranges('1,1,2,2,3', 10)
        self.assertEqual(result, [0, 1, 2])


class TestFormatSize(unittest.TestCase):
    """Test file size formatting."""

    def test_bytes(self):
        self.assertEqual(format_size(500), "500.0 B")

    def test_kilobytes(self):
        self.assertEqual(format_size(2048), "2.0 KB")

    def test_megabytes(self):
        self.assertEqual(format_size(1048576), "1.0 MB")

    def test_gigabytes(self):
        self.assertEqual(format_size(1073741824), "1.0 GB")


class TestPDFEngine(unittest.TestCase):
    """Test PDF engine initialization."""

    def test_engine_creation(self):
        engine = PDFEngine()
        self.assertIsNotNone(engine)

    def test_backend_detection(self):
        engine = PDFEngine()
        backend = engine.backend
        self.assertIn(backend, ['PyMuPDF', 'PurePython'])

    def test_create_document(self):
        engine = PDFEngine()
        doc = engine.create()
        self.assertIsNotNone(doc)
        doc.close()


class TestPDFDocument(unittest.TestCase):
    """Test PDF document operations."""

    def setUp(self):
        """Create a test PDF file."""
        self.engine = PDFEngine()
        self.test_dir = tempfile.mkdtemp()

        # Create a minimal valid PDF
        self.test_pdf = os.path.join(self.test_dir, 'test.pdf')
        pdf_content = b"""%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>
endobj
4 0 obj
<< /Length 44 >>
stream
BT /F1 12 Tf 100 700 Td (Hello World) Tj ET
endstream
endobj
5 0 obj
<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>
endobj
xref
0 6
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000266 00000 n 
0000000360 00000 n 
trailer
<< /Size 6 /Root 1 0 R /Info << /Title (Test PDF) /Author (PDFPilot) >> >>
startxref
441
%%EOF"""
        with open(self.test_pdf, 'wb') as f:
            f.write(pdf_content)

    def tearDown(self):
        """Clean up test files."""
        import shutil
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_open_pdf(self):
        """Test opening a PDF file."""
        with self.engine.open(self.test_pdf) as doc:
            self.assertGreater(doc.page_count, 0)

    def test_get_metadata(self):
        """Test getting PDF metadata."""
        with self.engine.open(self.test_pdf) as doc:
            meta = doc.get_metadata()
            self.assertIn('page_count', meta)
            self.assertGreater(meta['page_count'], 0)

    def test_get_text(self):
        """Test text extraction."""
        with self.engine.open(self.test_pdf) as doc:
            text = doc.get_page_text(0)
            # Text extraction may or may not work depending on backend
            self.assertIsInstance(text, str)

    def test_save_pdf(self):
        """Test saving a PDF file."""
        output_path = os.path.join(self.test_dir, 'output.pdf')
        with self.engine.open(self.test_pdf) as doc:
            doc.save(output_path)
        self.assertTrue(os.path.exists(output_path))
        self.assertGreater(os.path.getsize(output_path), 0)


if __name__ == '__main__':
    unittest.main()
