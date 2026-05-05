"""
PDFPilot - Lightweight PDF Intelligent Processing Engine CLI

A zero-dependency (core) PDF processing toolkit for merge, split, compress,
text extraction, watermark, encryption, and more. Optional PyMuPDF backend
for enhanced performance.
"""

import argparse
import sys
import os

# Add src to path for development
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


def main():
    """Main entry point for PDFPilot CLI."""
    parser = argparse.ArgumentParser(
        prog='pdfpilot',
        description='📄 PDFPilot - Lightweight PDF Intelligent Processing Engine CLI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  pdfpilot merge output.pdf file1.pdf file2.pdf
  pdfpilot split input.pdf --pages 1-3,5,7-10
  pdfpilot compress input.pdf -o compressed.pdf
  pdfpilot extract-text input.pdf
  pdfpilot watermark input.pdf --text "CONFIDENTIAL" -o watermarked.pdf
  pdfpilot encrypt input.pdf --password secret123
  pdfpilot info input.pdf
  pdfpilot serve --port 8080
        """
    )

    parser.add_argument('-v', '--version', action='version', version=f'%(prog)s 1.0.0')

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Merge command
    merge_parser = subparsers.add_parser('merge', help='🔀 Merge multiple PDFs into one')
    merge_parser.add_argument('output', help='Output PDF file path')
    merge_parser.add_argument('inputs', nargs='+', help='Input PDF files to merge')

    # Split command
    split_parser = subparsers.add_parser('split', help='✂️ Split a PDF by pages')
    split_parser.add_argument('input', help='Input PDF file path')
    split_parser.add_argument('--pages', '-p', default='all',
                              help='Pages to extract (e.g., "1-3,5,7-10" or "all")')
    split_parser.add_argument('--output-dir', '-d', default=None,
                              help='Output directory for split files')

    # Compress command
    compress_parser = subparsers.add_parser('compress', help='📦 Compress a PDF file')
    compress_parser.add_argument('input', help='Input PDF file path')
    compress_parser.add_argument('-o', '--output', default=None, help='Output file path')
    compress_parser.add_argument('--quality', '-q', choices=['low', 'medium', 'high'],
                                 default='medium', help='Compression quality')

    # Rotate command
    rotate_parser = subparsers.add_parser('rotate', help='🔄 Rotate PDF pages')
    rotate_parser.add_argument('input', help='Input PDF file path')
    rotate_parser.add_argument('--angle', '-a', type=int, default=90,
                               choices=[0, 90, 180, 270], help='Rotation angle in degrees')
    rotate_parser.add_argument('--pages', '-p', default='all',
                               help='Pages to rotate (e.g., "1-3,5" or "all")')
    rotate_parser.add_argument('-o', '--output', default=None, help='Output file path')

    # Extract text command
    extract_text_parser = subparsers.add_parser('extract-text', help='📝 Extract text from PDF')
    extract_text_parser.add_argument('input', help='Input PDF file path')
    extract_text_parser.add_argument('--pages', '-p', default='all',
                                     help='Pages to extract from')
    extract_text_parser.add_argument('-o', '--output', default=None,
                                     help='Output text file path')

    # Extract images command
    extract_img_parser = subparsers.add_parser('extract-images', help='🖼️ Extract images from PDF')
    extract_img_parser.add_argument('input', help='Input PDF file path')
    extract_img_parser.add_argument('--output-dir', '-d', default=None,
                                    help='Output directory for images')

    # Watermark command
    watermark_parser = subparsers.add_parser('watermark', help='💧 Add watermark to PDF')
    watermark_parser.add_argument('input', help='Input PDF file path')
    watermark_parser.add_argument('--text', '-t', default='WATERMARK',
                                  help='Watermark text')
    watermark_parser.add_argument('--opacity', type=float, default=0.3,
                                  help='Watermark opacity (0.0-1.0)')
    watermark_parser.add_argument('--font-size', type=int, default=48,
                                  help='Watermark font size')
    watermark_parser.add_argument('--angle', type=int, default=45,
                                  help='Watermark rotation angle')
    watermark_parser.add_argument('-o', '--output', default=None, help='Output file path')

    # Encrypt command
    encrypt_parser = subparsers.add_parser('encrypt', help='🔒 Encrypt a PDF with password')
    encrypt_parser.add_argument('input', help='Input PDF file path')
    encrypt_parser.add_argument('--password', '-p', required=True, help='Encryption password')
    encrypt_parser.add_argument('-o', '--output', default=None, help='Output file path')

    # Decrypt command
    decrypt_parser = subparsers.add_parser('decrypt', help='🔓 Decrypt a password-protected PDF')
    decrypt_parser.add_argument('input', help='Input PDF file path')
    decrypt_parser.add_argument('--password', '-p', required=True, help='Decryption password')
    decrypt_parser.add_argument('-o', '--output', default=None, help='Output file path')

    # Delete pages command
    delete_parser = subparsers.add_parser('delete-pages', help='🗑️ Delete pages from PDF')
    delete_parser.add_argument('input', help='Input PDF file path')
    delete_parser.add_argument('--pages', '-p', required=True,
                               help='Pages to delete (e.g., "1-3,5")')
    delete_parser.add_argument('-o', '--output', default=None, help='Output file path')

    # Info command
    info_parser = subparsers.add_parser('info', help='ℹ️ Display PDF information')
    info_parser.add_argument('input', help='Input PDF file path')

    # Convert to images command
    convert_parser = subparsers.add_parser('to-images', help='🖼️ Convert PDF pages to images')
    convert_parser.add_argument('input', help='Input PDF file path')
    convert_parser.add_argument('--output-dir', '-d', default=None,
                                help='Output directory for images')
    convert_parser.add_argument('--dpi', type=int, default=150,
                                help='Output image DPI')
    convert_parser.add_argument('--format', '-f', default='png',
                                choices=['png', 'jpg', 'jpeg'],
                                help='Output image format')

    # Serve command (Web API)
    serve_parser = subparsers.add_parser('serve', help='🌐 Start Web API server')
    serve_parser.add_argument('--host', default='0.0.0.0', help='Server host')
    serve_parser.add_argument('--port', '-p', type=int, default=8765, help='Server port')
    serve_parser.add_argument('--debug', action='store_true', help='Enable debug mode')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    # Import command handlers
    from pdfpilot.commands import (
        cmd_merge, cmd_split, cmd_compress, cmd_rotate,
        cmd_extract_text, cmd_extract_images, cmd_watermark,
        cmd_encrypt, cmd_decrypt, cmd_delete_pages,
        cmd_info, cmd_to_images, cmd_serve
    )

    commands = {
        'merge': cmd_merge,
        'split': cmd_split,
        'compress': cmd_compress,
        'rotate': cmd_rotate,
        'extract-text': cmd_extract_text,
        'extract-images': cmd_extract_images,
        'watermark': cmd_watermark,
        'encrypt': cmd_encrypt,
        'decrypt': cmd_decrypt,
        'delete-pages': cmd_delete_pages,
        'info': cmd_info,
        'to-images': cmd_to_images,
        'serve': cmd_serve,
    }

    handler = commands.get(args.command)
    if handler:
        try:
            handler(args)
        except Exception as e:
            print(f"\n❌ Error: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()
