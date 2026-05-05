"""
Command handlers for PDFPilot CLI.
Each function handles a specific CLI command.
"""

import os
import sys
import json
import time
from datetime import datetime

from .engine import PDFEngine, parse_page_ranges, format_size


def _get_output_path(input_path: str, output_path: str, suffix: str = '') -> str:
    """Generate output path if not specified."""
    if output_path:
        return output_path
    base, ext = os.path.splitext(input_path)
    return f"{base}{suffix}{ext}"


def _print_success(message: str):
    """Print a success message."""
    print(f"  ✅ {message}")


def _print_info(message: str):
    """Print an info message."""
    print(f"  ℹ️  {message}")


def _print_header(title: str):
    """Print a section header."""
    print(f"\n{'='*50}")
    print(f"  {title}")
    print(f"{'='*50}")


def cmd_merge(args):
    """Handle the merge command."""
    _print_header("🔀 PDF Merge")

    engine = PDFEngine()
    _print_info(f"Backend: {engine.backend}")

    if len(args.inputs) < 2:
        print("  ⚠️  At least 2 input files are required for merging")
        sys.exit(1)

    # Validate all input files exist
    for f in args.inputs:
        if not os.path.exists(f):
            print(f"  ❌ File not found: {f}")
            sys.exit(1)

    total_pages = 0

    if engine._use_pymupdf:
        doc = engine.open(args.inputs[0])
        total_pages += doc.page_count
        _print_info(f"Opened: {args.inputs[0]} ({doc.page_count} pages)")

        for i, input_file in enumerate(args.inputs[1:], 1):
            with engine.open(input_file) as other:
                doc.insert_pdf(other)
                total_pages += other.page_count
                _print_info(f"Merged: {input_file} ({other.page_count} pages)")

        doc.save(args.output)
        doc.close()
    else:
        # Pure Python merge
        with engine.open(args.inputs[0]) as doc:
            total_pages += doc.page_count
            doc.merge_with(args.inputs[1:], args.output)

        # Recount pages from merged file
        with engine.open(args.output) as merged:
            total_pages = merged.page_count

    output_size = os.path.getsize(args.output)
    _print_success(f"Merged {len(args.inputs)} files → {args.output}")
    _print_info(f"Total pages: {total_pages}")
    _print_info(f"Output size: {format_size(output_size)}")


def cmd_split(args):
    """Handle the split command."""
    _print_header("✂️ PDF Split")

    engine = PDFEngine()
    _print_info(f"Backend: {engine.backend}")

    if not os.path.exists(args.input):
        print(f"  ❌ File not found: {args.input}")
        sys.exit(1)

    output_dir = args.output_dir or os.path.splitext(args.input)[0] + "_split"
    os.makedirs(output_dir, exist_ok=True)

    with engine.open(args.input) as doc:
        total_pages = doc.page_count
        _print_info(f"Total pages: {total_pages}")

        if args.pages == 'all':
            # Split each page into separate file
            if engine._use_pymupdf:
                for i in range(total_pages):
                    new_doc = engine.create()
                    new_doc.insert_pdf(doc, from_page=i, to_page=i)
                    output_path = os.path.join(output_dir, f"page_{i+1:04d}.pdf")
                    new_doc.save(output_path)
                    new_doc.close()
                    _print_info(f"Created: page_{i+1:04d}.pdf")
            else:
                _print_info("Full page splitting requires PyMuPDF backend")
                _print_info("Install with: pip install PyMuPDF")
                sys.exit(1)
        else:
            pages = parse_page_ranges(args.pages, total_pages)
            if engine._use_pymupdf:
                new_doc = engine.create()
                for p in pages:
                    new_doc.insert_pdf(doc, from_page=p, to_page=p)
                output_path = os.path.join(output_dir, f"pages_{'_'.join(str(p+1) for p in pages)}.pdf")
                new_doc.save(output_path)
                new_doc.close()
            else:
                _print_info("Page range splitting requires PyMuPDF backend")
                sys.exit(1)

    _print_success(f"Split files saved to: {output_dir}")


def cmd_compress(args):
    """Handle the compress command."""
    _print_header("📦 PDF Compress")

    engine = PDFEngine()
    _print_info(f"Backend: {engine.backend}")

    if not os.path.exists(args.input):
        print(f"  ❌ File not found: {args.input}")
        sys.exit(1)

    output_path = _get_output_path(args.input, args.output, '_compressed')
    original_size = os.path.getsize(args.input)
    _print_info(f"Original size: {format_size(original_size)}")
    _print_info(f"Quality: {args.quality}")

    if engine._use_pymupdf:
        import shutil
        shutil.copy2(args.input, output_path)

        with engine.open(output_path) as doc:
            saved = doc.compress(args.quality)

        new_size = os.path.getsize(output_path)
        ratio = (saved / original_size * 100) if original_size > 0 else 0

        _print_success(f"Compressed: {args.input} → {output_path}")
        _print_info(f"New size: {format_size(new_size)}")
        _print_info(f"Saved: {format_size(saved)} ({ratio:.1f}%)")
    else:
        with engine.open(args.input) as doc:
            saved = doc.compress(args.quality)
            doc.save(output_path)

        new_size = os.path.getsize(output_path)
        ratio = (saved / original_size * 100) if original_size > 0 else 0

        _print_success(f"Compressed: {args.input} → {output_path}")
        _print_info(f"New size: {format_size(new_size)}")
        _print_info(f"Saved: {format_size(saved)} ({ratio:.1f}%)")


def cmd_rotate(args):
    """Handle the rotate command."""
    _print_header("🔄 PDF Rotate")

    engine = PDFEngine()
    _print_info(f"Backend: {engine.backend}")

    if not os.path.exists(args.input):
        print(f"  ❌ File not found: {args.input}")
        sys.exit(1)

    if not engine._use_pymupdf:
        print("  ⚠️  Rotate requires PyMuPDF backend")
        print("  Install with: pip install PyMuPDF")
        sys.exit(1)

    output_path = _get_output_path(args.input, args.output, f'_rotated_{args.angle}')

    with engine.open(args.input) as doc:
        total_pages = doc.page_count

        if args.pages == 'all':
            pages = list(range(total_pages))
        else:
            pages = parse_page_ranges(args.pages, total_pages)

        for p in pages:
            current_rotation = doc.doc[p].rotation
            doc.rotate_page(p, current_rotation + args.angle)

        doc.save(output_path)

    _print_success(f"Rotated {len(pages)} pages by {args.angle}°")
    _print_info(f"Output: {output_path}")


def cmd_extract_text(args):
    """Handle the extract-text command."""
    _print_header("📝 Extract Text")

    engine = PDFEngine()
    _print_info(f"Backend: {engine.backend}")

    if not os.path.exists(args.input):
        print(f"  ❌ File not found: {args.input}")
        sys.exit(1)

    with engine.open(args.input) as doc:
        total_pages = doc.page_count
        _print_info(f"Total pages: {total_pages}")

        if args.pages == 'all':
            text = doc.get_all_text()
        else:
            pages = parse_page_ranges(args.pages, total_pages)
            text = doc.get_all_text(pages)

    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(text)
        _print_success(f"Text saved to: {args.output}")
    else:
        print(f"\n{'─'*50}")
        print(text)
        print(f"{'─'*50}")

    char_count = len(text)
    word_count = len(text.split())
    _print_info(f"Characters: {char_count} | Words: {word_count}")


def cmd_extract_images(args):
    """Handle the extract-images command."""
    _print_header("🖼️ Extract Images")

    engine = PDFEngine()

    if not engine._use_pymupdf:
        print("  ⚠️  Image extraction requires PyMuPDF backend")
        print("  Install with: pip install PyMuPDF")
        sys.exit(1)

    if not os.path.exists(args.input):
        print(f"  ❌ File not found: {args.input}")
        sys.exit(1)

    output_dir = args.output_dir or os.path.splitext(args.input)[0] + "_images"
    os.makedirs(output_dir, exist_ok=True)

    total_images = 0
    with engine.open(args.input) as doc:
        for page_num in range(doc.page_count):
            images = doc.get_page_images(page_num)
            for idx, (img_bytes, ext) in enumerate(images):
                filename = f"page{page_num+1}_img{idx+1}.{ext}"
                filepath = os.path.join(output_dir, filename)
                with open(filepath, 'wb') as f:
                    f.write(img_bytes)
                total_images += 1
                _print_info(f"Extracted: {filename} ({format_size(len(img_bytes))})")

    _print_success(f"Total images extracted: {total_images}")
    _print_info(f"Saved to: {output_dir}")


def cmd_watermark(args):
    """Handle the watermark command."""
    _print_header("💧 Add Watermark")

    engine = PDFEngine()

    if not engine._use_pymupdf:
        print("  ⚠️  Watermark requires PyMuPDF backend")
        print("  Install with: pip install PyMuPDF")
        sys.exit(1)

    if not os.path.exists(args.input):
        print(f"  ❌ File not found: {args.input}")
        sys.exit(1)

    if args.angle not in (0, 90, 180, 270):
        print("  ⚠️  Angle must be one of: 0, 90, 180, 270")
        sys.exit(1)

    output_path = _get_output_path(args.input, args.output, '_watermarked')

    with engine.open(args.input) as doc:
        doc.add_watermark(
            text=args.text,
            opacity=args.opacity,
            font_size=args.font_size,
            angle=args.angle
        )
        doc.save(output_path)

    _print_success(f"Watermark added: {args.input} → {output_path}")
    _print_info(f"Text: \"{args.text}\" | Opacity: {args.opacity} | Angle: {args.angle}°")


def cmd_encrypt(args):
    """Handle the encrypt command."""
    _print_header("🔒 Encrypt PDF")

    engine = PDFEngine()

    if not engine._use_pymupdf:
        print("  ⚠️  Encryption requires PyMuPDF backend")
        print("  Install with: pip install PyMuPDF")
        sys.exit(1)

    if not os.path.exists(args.input):
        print(f"  ❌ File not found: {args.input}")
        sys.exit(1)

    output_path = _get_output_path(args.input, args.output, '_encrypted')

    with engine.open(args.input) as doc:
        doc.set_encryption(args.password, output_path=output_path)

    _print_success(f"PDF encrypted: {output_path}")
    _print_info(f"Algorithm: AES-256")


def cmd_decrypt(args):
    """Handle the decrypt command."""
    _print_header("🔓 Decrypt PDF")

    engine = PDFEngine()

    if not engine._use_pymupdf:
        print("  ⚠️  Decryption requires PyMuPDF backend")
        print("  Install with: pip install PyMuPDF")
        sys.exit(1)

    if not os.path.exists(args.input):
        print(f"  ❌ File not found: {args.input}")
        sys.exit(1)

    output_path = _get_output_path(args.input, args.output, '_decrypted')

    try:
        with engine.open(args.input) as doc:
            if doc.doc.is_encrypted:
                doc.doc.authenticate(args.password)
            doc.save(output_path)
        _print_success(f"PDF decrypted: {output_path}")
    except Exception as e:
        print(f"  ❌ Decryption failed: {e}")
        print("  Check if the password is correct")
        sys.exit(1)


def cmd_delete_pages(args):
    """Handle the delete-pages command."""
    _print_header("🗑️ Delete Pages")

    engine = PDFEngine()

    if not engine._use_pymupdf:
        print("  ⚠️  Page deletion requires PyMuPDF backend")
        print("  Install with: pip install PyMuPDF")
        sys.exit(1)

    if not os.path.exists(args.input):
        print(f"  ❌ File not found: {args.input}")
        sys.exit(1)

    output_path = _get_output_path(args.input, args.output, '_trimmed')

    with engine.open(args.input) as doc:
        total_pages = doc.page_count
        pages_to_delete = parse_page_ranges(args.pages, total_pages)
        _print_info(f"Original pages: {total_pages}")
        _print_info(f"Pages to delete: {[p+1 for p in pages_to_delete]}")

        doc.delete_pages(pages_to_delete)
        doc.save(output_path)

    new_page_count = total_pages - len(pages_to_delete)
    _print_success(f"Deleted {len(pages_to_delete)} pages")
    _print_info(f"New page count: {new_page_count}")
    _print_info(f"Output: {output_path}")


def cmd_info(args):
    """Handle the info command."""
    _print_header("ℹ️ PDF Information")

    engine = PDFEngine()
    _print_info(f"Backend: {engine.backend}")

    if not os.path.exists(args.input):
        print(f"  ❌ File not found: {args.input}")
        sys.exit(1)

    with engine.open(args.input) as doc:
        meta = doc.get_metadata()

    print(f"\n  📄 File: {os.path.basename(args.input)}")
    print(f"  📁 Path: {os.path.abspath(args.input)}")
    print(f"  📏 Size: {format_size(meta.get('file_size', 0))}")
    print(f"  📃 Pages: {meta.get('page_count', 'N/A')}")
    print(f"  📝 Title: {meta.get('title', 'N/A') or 'N/A'}")
    print(f"  ✍️  Author: {meta.get('author', 'N/A') or 'N/A'}")
    print(f"  📋 Subject: {meta.get('subject', 'N/A') or 'N/A'}")
    print(f"  🏷️  Creator: {meta.get('creator', 'N/A') or 'N/A'}")
    print(f"  🔧 Producer: {meta.get('producer', 'N/A') or 'N/A'}")
    print(f"  📅 Created: {meta.get('creation_date', 'N/A') or 'N/A'}")
    print(f"  🔄 Modified: {meta.get('modification_date', 'N/A') or 'N/A'}")
    print(f"  🔒 Encrypted: {'Yes' if meta.get('encrypted') else 'No'}")
    print(f"  ⚙️  Engine: {engine.backend}")


def cmd_to_images(args):
    """Handle the to-images command."""
    _print_header("🖼️ Convert PDF to Images")

    engine = PDFEngine()

    if not engine._use_pymupdf:
        print("  ⚠️  PDF to image conversion requires PyMuPDF backend")
        print("  Install with: pip install PyMuPDF")
        sys.exit(1)

    if not os.path.exists(args.input):
        print(f"  ❌ File not found: {args.input}")
        sys.exit(1)

    output_dir = args.output_dir or os.path.splitext(args.input)[0] + "_images"
    os.makedirs(output_dir, exist_ok=True)

    total_converted = 0
    with engine.open(args.input) as doc:
        total_pages = doc.page_count
        _print_info(f"Total pages: {total_pages}")
        _print_info(f"DPI: {args.dpi} | Format: {args.format}")

        for i in range(total_pages):
            img_bytes = doc.get_page_pixmap(i, dpi=args.dpi, format=args.format)
            if img_bytes:
                ext = args.format if args.format != 'jpeg' else 'jpg'
                filename = f"page_{i+1:04d}.{ext}"
                filepath = os.path.join(output_dir, filename)
                with open(filepath, 'wb') as f:
                    f.write(img_bytes)
                total_converted += 1
                _print_info(f"Converted: {filename} ({format_size(len(img_bytes))})")

    _print_success(f"Converted {total_converted} pages to images")
    _print_info(f"Saved to: {output_dir}")


def cmd_serve(args):
    """Handle the serve command - start Web API server."""
    _print_header("🌐 PDFPilot Web API Server")

    engine = PDFEngine()
    _print_info(f"Backend: {engine.backend}")
    _print_info(f"Starting server on {args.host}:{args.port}")

    try:
        from .web import create_app
        app = create_app(engine)
        print(f"\n  🚀 PDFPilot API Server running!")
        print(f"  📍 http://{args.host}:{args.port}")
        print(f"  📖 API Docs: http://{args.host}:{args.port}/docs")
        print(f"\n  Available endpoints:")
        print(f"    POST /api/merge       - Merge PDFs")
        print(f"    POST /api/split       - Split PDF")
        print(f"    POST /api/compress    - Compress PDF")
        print(f"    POST /api/watermark   - Add watermark")
        print(f"    POST /api/encrypt     - Encrypt PDF")
        print(f"    POST /api/extract-text - Extract text")
        print(f"    GET  /api/info        - PDF information")
        print(f"\n  Press Ctrl+C to stop\n")

        app.run(host=args.host, port=args.port, debug=args.debug)
    except ImportError:
        print("  ⚠️  Web server requires Flask")
        print("  Install with: pip install flask")
        sys.exit(1)
