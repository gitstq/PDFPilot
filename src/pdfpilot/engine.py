"""
PDF engine module - Core PDF processing backend.

Uses PyMuPDF (fitz) when available for enhanced performance,
with a pure-Python fallback using basic PDF structure parsing.
"""

import os
import sys
import struct
import zlib
import re
import io
import hashlib
from datetime import datetime
from typing import List, Dict, Optional, Tuple, Any, Generator


class PDFEngine:
    """Core PDF processing engine with optional PyMuPDF acceleration."""

    def __init__(self):
        self._use_pymupdf = False
        self._fitz = None
        self._init_backend()

    def _init_backend(self):
        """Initialize the best available PDF backend."""
        try:
            import fitz  # PyMuPDF
            self._fitz = fitz
            self._use_pymupdf = True
        except ImportError:
            self._use_pymupdf = False

    @property
    def backend(self) -> str:
        """Return the name of the active backend."""
        return "PyMuPDF" if self._use_pymupdf else "PurePython"

    def open(self, filepath: str) -> 'PDFDocument':
        """Open a PDF file and return a PDFDocument instance."""
        if self._use_pymupdf:
            return PyMuPDFDocument(filepath, self._fitz)
        else:
            return PurePDFDocument(filepath)

    def create(self) -> 'PDFDocument':
        """Create a new empty PDF document."""
        if self._use_pymupdf:
            return PyMuPDFDocument(None, self._fitz, new=True)
        else:
            return PurePDFDocument(None, new=True)


class PDFDocument:
    """Abstract base class for PDF document operations."""

    def __init__(self, filepath: Optional[str] = None, new: bool = False):
        self.filepath = filepath
        self._is_new = new

    @property
    def page_count(self) -> int:
        raise NotImplementedError

    def get_page_text(self, page_num: int) -> str:
        raise NotImplementedError

    def get_page_images(self, page_num: int) -> List[bytes]:
        raise NotImplementedError

    def get_metadata(self) -> Dict[str, Any]:
        raise NotImplementedError

    def save(self, filepath: str):
        raise NotImplementedError

    def close(self):
        raise NotImplementedError

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


class PyMuPDFDocument(PDFDocument):
    """PDF document implementation using PyMuPDF (fitz)."""

    def __init__(self, filepath: Optional[str], fitz_module, new: bool = False):
        super().__init__(filepath, new)
        self._fitz = fitz_module
        if new:
            self._doc = self._fitz.open()
        elif filepath:
            self._doc = self._fitz.open(filepath)
        else:
            raise ValueError("Either filepath or new=True must be specified")

    @property
    def page_count(self) -> int:
        return self._doc.page_count

    @property
    def doc(self):
        return self._doc

    def get_page_text(self, page_num: int) -> str:
        if 0 <= page_num < self.page_count:
            page = self._doc[page_num]
            return page.get_text()
        return ""

    def get_all_text(self, pages: Optional[List[int]] = None) -> str:
        """Extract text from specified pages or all pages."""
        if pages is None:
            pages = range(self.page_count)
        texts = []
        for p in pages:
            if 0 <= p < self.page_count:
                texts.append(self.get_page_text(p))
        return "\n\n".join(texts)

    def get_page_images(self, page_num: int) -> List[Tuple[bytes, str]]:
        """Extract images from a page as (image_bytes, extension) tuples."""
        images = []
        if 0 <= page_num < self.page_count:
            page = self._doc[page_num]
            image_list = page.get_images(full=True)
            for img_index, img_info in enumerate(image_list):
                try:
                    xref = img_info[0]
                    base_image = self._doc.extract_image(xref)
                    if base_image:
                        images.append((base_image["image"], base_image.get("ext", "png")))
                except Exception:
                    continue
        return images

    def get_metadata(self) -> Dict[str, Any]:
        meta = self._doc.metadata or {}
        return {
            'title': meta.get('title', '') or '',
            'author': meta.get('author', '') or '',
            'subject': meta.get('subject', '') or '',
            'keywords': meta.get('keywords', '') or '',
            'creator': meta.get('creator', '') or '',
            'producer': meta.get('producer', '') or '',
            'creation_date': meta.get('creationDate', '') or '',
            'modification_date': meta.get('modDate', '') or '',
            'page_count': self.page_count,
            'file_size': os.path.getsize(self.filepath) if self.filepath and os.path.exists(self.filepath) else 0,
            'format': 'PDF',
            'encrypted': self._doc.is_encrypted,
        }

    def save(self, filepath: str, garbage: bool = True, deflate: bool = True):
        """Save document to file."""
        self._doc.save(filepath, garbage=garbage, deflate=deflate)

    def close(self):
        if hasattr(self, '_doc') and self._doc:
            self._doc.close()

    def insert_pdf(self, other_doc: 'PyMuPDFDocument', from_page: int = 0,
                   to_page: int = -1, start_at: int = -1):
        """Insert pages from another PDF document."""
        self._doc.insert_pdf(other_doc._doc, from_page=from_page,
                             to_page=to_page, start_at=start_at)

    def delete_pages(self, pages: List[int]):
        """Delete specified pages (0-indexed)."""
        for p in sorted(pages, reverse=True):
            if 0 <= p < self.page_count:
                self._doc.delete_page(p)

    def rotate_page(self, page_num: int, angle: int):
        """Rotate a page by the specified angle."""
        if 0 <= page_num < self.page_count:
            self._doc[page_num].set_rotation(angle)

    def add_watermark(self, text: str, opacity: float = 0.3,
                      font_size: int = 48, angle: int = 45,
                      pages: Optional[List[int]] = None):
        """Add text watermark to specified pages."""
        if pages is None:
            pages = range(self.page_count)
        for p in pages:
            if 0 <= p < self.page_count:
                page = self._doc[p]
                rect = page.rect
                color = (0.5, 0.5, 0.5)
                # Use insert_text with rotation
                page.insert_text(
                    self._fitz.Point(rect.width / 2, rect.height / 2),
                    text,
                    fontsize=font_size,
                    fontname="helv",
                    color=color,
                    rotate=angle,
                )

    def set_encryption(self, password: str, owner_password: Optional[str] = None,
                       output_path: Optional[str] = None):
        """Set PDF encryption with password."""
        owner = owner_password or password
        out = output_path or (self.filepath + '.encrypted')
        self._doc.save(
            out,
            encryption=self._fitz.PDF_ENCRYPT_AES_256,
            user_pw=password,
            owner_pw=owner,
        )

    def get_page_pixmap(self, page_num: int, dpi: int = 150,
                        format: str = 'png') -> Optional[bytes]:
        """Render a page to image bytes."""
        if 0 <= page_num < self.page_count:
            page = self._doc[page_num]
            mat = self._fitz.Matrix(dpi / 72, dpi / 72)
            pix = page.get_pixmap(matrix=mat)
            return pix.tobytes(format)
        return None

    def compress(self, quality: str = 'medium') -> int:
        """Compress the PDF and return size reduction in bytes."""
        original_size = os.path.getsize(self.filepath) if self.filepath and os.path.exists(self.filepath) else 0

        # Quality settings
        if quality == 'low':
            garbage = True
            deflate = True
            clean = True
        elif quality == 'high':
            garbage = False
            deflate = False
            clean = False
        else:  # medium
            garbage = True
            deflate = True
            clean = False

        # Save with compression to a temp file
        temp_path = self.filepath + '.tmp' if self.filepath else 'compressed.tmp.pdf'
        self._doc.save(temp_path, garbage=garbage, deflate=deflate, clean=clean)

        if self.filepath and os.path.exists(temp_path):
            new_size = os.path.getsize(temp_path)
            # Reload from temp file
            self._doc.close()
            self._doc = self._fitz.open(temp_path)
            os.unlink(temp_path)
            return original_size - new_size
        return 0


class PurePDFDocument(PDFDocument):
    """Pure Python PDF document implementation using basic PDF structure parsing.
    Supports basic operations without external dependencies."""

    HEADER = b'%PDF-1.4'
    EOF = b'%%EOF'

    def __init__(self, filepath: Optional[str] = None, new: bool = False):
        super().__init__(filepath, new)
        self._pages = []
        self._metadata = {}
        self._raw_data = b''

        if new:
            self._raw_data = self._create_empty_pdf()
        elif filepath:
            self._load(filepath)

    def _create_empty_pdf(self) -> bytes:
        """Create a minimal valid empty PDF."""
        return b"""%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [] /Count 0 >>
endobj
xref
0 3
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
trailer
<< /Size 3 /Root 1 0 R >>
startxref
110
%%EOF"""

    def _load(self, filepath: str):
        """Load and parse a PDF file."""
        with open(filepath, 'rb') as f:
            self._raw_data = f.read()

        # Parse page count
        self._parse_page_count()
        # Parse metadata
        self._parse_metadata()

    def _parse_page_count(self):
        """Parse the number of pages from PDF structure."""
        text = self._raw_data.decode('latin-1', errors='ignore')

        # Try /Count pattern
        count_match = re.search(r'/Count\s+(\d+)', text)
        if count_match:
            self._page_count = int(count_match.group(1))
        else:
            # Try counting Page objects
            pages = re.findall(r'/Type\s*/Page[^s]', text)
            self._page_count = len(pages) if pages else 1

    def _parse_metadata(self):
        """Parse PDF metadata."""
        text = self._raw_data.decode('latin-1', errors='ignore')

        patterns = {
            'title': r'/Title\s*\(([^)]*)\)',
            'author': r'/Author\s*\(([^)]*)\)',
            'subject': r'/Subject\s*\(([^)]*)\)',
            'creator': r'/Creator\s*\(([^)]*)\)',
            'producer': r'/Producer\s*\(([^)]*)\)',
        }

        for key, pattern in patterns.items():
            match = re.search(pattern, text)
            self._metadata[key] = match.group(1) if match else ''

        self._metadata['page_count'] = self._page_count
        if self.filepath and os.path.exists(self.filepath):
            self._metadata['file_size'] = os.path.getsize(self.filepath)
        self._metadata['format'] = 'PDF'

    @property
    def page_count(self) -> int:
        return getattr(self, '_page_count', 0)

    def get_page_text(self, page_num: int) -> str:
        """Extract text from a page using basic PDF text parsing."""
        text = self._raw_data.decode('latin-1', errors='ignore')

        # Find text streams between BT and ET markers
        text_streams = re.findall(r'BT\s*(.*?)\s*ET', text, re.DOTALL)

        # Extract text from Tj and TJ operators
        all_text = []
        for stream in text_streams:
            # Tj operator: (text) Tj
            tj_matches = re.findall(r'\(([^)]*)\)\s*Tj', stream)
            all_text.extend(tj_matches)

            # TJ operator: [(text) num (text)] TJ
            tj_array_matches = re.findall(r'\[(.*?)\]\s*TJ', stream, re.DOTALL)
            for arr in tj_array_matches:
                parts = re.findall(r'\(([^)]*)\)', arr)
                all_text.extend(parts)

        return ' '.join(all_text) if all_text else ""

    def get_all_text(self, pages: Optional[List[int]] = None) -> str:
        """Extract text from all pages."""
        return self.get_page_text(0)  # Pure Python mode extracts all text at once

    def get_page_images(self, page_num: int) -> List[Tuple[bytes, str]]:
        """Pure Python image extraction - limited functionality."""
        # Basic image extraction from PDF streams
        images = []
        text = self._raw_data.decode('latin-1', errors='ignore')

        # Find image XObjects
        img_patterns = re.findall(
            r'/Subtype\s*/Image.*?/Width\s+(\d+).*?/Height\s+(\d+).*?/Filter\s*/(\w+)',
            text, re.DOTALL
        )

        for width, height, filter_type in img_patterns:
            # Signal that enhanced backend is needed
            pass

        return images

    def get_metadata(self) -> Dict[str, Any]:
        return self._metadata

    def save(self, filepath: str, **kwargs):
        """Save PDF to file."""
        with open(filepath, 'wb') as f:
            f.write(self._raw_data)

    def close(self):
        self._raw_data = b''

    def merge_with(self, other_paths: List[str], output_path: str):
        """Merge multiple PDF files into one using basic PDF concatenation."""
        all_data = [self._raw_data]

        for path in other_paths:
            with open(path, 'rb') as f:
                data = f.read()
            # Strip the original EOF and trailer
            eof_pos = data.rfind(b'%%EOF')
            if eof_pos > 0:
                # Find startxref
                startxref_pos = data.rfind(b'startxref')
                if startxref_pos > 0:
                    body = data[:startxref_pos]
                    all_data.append(body)

        # For pure Python, use a simple concatenation approach
        # This is a simplified merge that works for basic PDFs
        combined = b'\n'.join(all_data)
        with open(output_path, 'wb') as f:
            f.write(combined)

    def compress(self, quality: str = 'medium') -> int:
        """Basic compression - remove extra whitespace and comments."""
        original_size = len(self._raw_data)

        # Remove PDF comments
        text = self._raw_data.decode('latin-1', errors='ignore')
        text = re.sub(r'%[^\n]*\n', '\n', text)

        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)

        self._raw_data = text.encode('latin-1')
        return original_size - len(self._raw_data)


def parse_page_ranges(range_str: str, max_page: int) -> List[int]:
    """Parse page range string like '1-3,5,7-10' into list of 0-indexed page numbers."""
    pages = []
    range_str = range_str.strip().lower()

    if range_str == 'all':
        return list(range(max_page))

    parts = range_str.split(',')
    for part in parts:
        part = part.strip()
        if '-' in part:
            start, end = part.split('-', 1)
            start = int(start.strip()) - 1  # Convert to 0-indexed
            end = int(end.strip())  # Keep as-is, will subtract 1 in range
            pages.extend(range(max(0, start), min(max_page, end)))
        else:
            page = int(part) - 1  # Convert to 0-indexed
            if 0 <= page < max_page:
                pages.append(page)

    return sorted(set(pages))


def format_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"
