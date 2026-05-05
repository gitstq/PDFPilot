"""
PDFPilot Web API Server
Lightweight REST API for PDF processing operations.
"""

import os
import io
import json
import tempfile
import traceback
from datetime import datetime

try:
    from flask import Flask, request, jsonify, send_file, Response
    HAS_FLASK = True
except ImportError:
    HAS_FLASK = False


def create_app(engine=None):
    """Create and configure the Flask application."""
    if not HAS_FLASK:
        raise ImportError("Flask is required for web server mode")

    if engine is None:
        from .engine import PDFEngine
        engine = PDFEngine()

    app = Flask(__name__)
    app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max

    # ─── Health Check ───────────────────────────────────────────
    @app.route('/health', methods=['GET'])
    def health_check():
        """Health check endpoint."""
        return jsonify({
            'status': 'ok',
            'service': 'PDFPilot',
            'version': '1.0.0',
            'backend': engine.backend,
            'timestamp': datetime.now().isoformat()
        })

    # ─── PDF Info ───────────────────────────────────────────────
    @app.route('/api/info', methods=['POST'])
    def api_info():
        """Get PDF metadata and information."""
        try:
            if 'file' not in request.files:
                return jsonify({'error': 'No file provided'}), 400

            file = request.files['file']
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                file.save(tmp.name)
                tmp_path = tmp.name

            try:
                with engine.open(tmp_path) as doc:
                    info = doc.get_metadata()
                return jsonify({'success': True, 'data': info})
            finally:
                os.unlink(tmp_path)
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    # ─── Merge PDFs ─────────────────────────────────────────────
    @app.route('/api/merge', methods=['POST'])
    def api_merge():
        """Merge multiple PDF files into one."""
        try:
            files = request.files.getlist('files')
            if len(files) < 2:
                return jsonify({'error': 'At least 2 files required'}), 400

            if not engine._use_pymupdf:
                return jsonify({'error': 'Merge requires PyMuPDF backend'}), 400

            temp_files = []
            for f in files:
                tmp = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
                f.save(tmp.name)
                temp_files.append(tmp.name)

            try:
                doc = engine.open(temp_files[0])
                for path in temp_files[1:]:
                    with engine.open(path) as other:
                        doc.insert_pdf(other)

                output = io.BytesIO()
                doc.save(output)
                doc.close()

                output.seek(0)
                return send_file(
                    output,
                    mimetype='application/pdf',
                    as_attachment=True,
                    download_name='merged.pdf'
                )
            finally:
                for path in temp_files:
                    if os.path.exists(path):
                        os.unlink(path)
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    # ─── Split PDF ──────────────────────────────────────────────
    @app.route('/api/split', methods=['POST'])
    def api_split():
        """Split a PDF by page ranges."""
        try:
            if 'file' not in request.files:
                return jsonify({'error': 'No file provided'}), 400

            file = request.files['file']
            pages = request.form.get('pages', 'all')

            if not engine._use_pymupdf:
                return jsonify({'error': 'Split requires PyMuPDF backend'}), 400

            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                file.save(tmp.name)
                tmp_path = tmp.name

            try:
                with engine.open(tmp_path) as doc:
                    total = doc.page_count
                    if pages == 'all':
                        page_list = list(range(total))
                    else:
                        from .engine import parse_page_ranges
                        page_list = parse_page_ranges(pages, total)

                    new_doc = engine.create()
                    for p in page_list:
                        new_doc.insert_pdf(doc, from_page=p, to_page=p)

                    output = io.BytesIO()
                    new_doc.save(output)
                    new_doc.close()

                    output.seek(0)
                    return send_file(
                        output,
                        mimetype='application/pdf',
                        as_attachment=True,
                        download_name='split.pdf'
                    )
            finally:
                os.unlink(tmp_path)
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    # ─── Compress PDF ───────────────────────────────────────────
    @app.route('/api/compress', methods=['POST'])
    def api_compress():
        """Compress a PDF file."""
        try:
            if 'file' not in request.files:
                return jsonify({'error': 'No file provided'}), 400

            file = request.files['file']
            quality = request.form.get('quality', 'medium')

            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                file.save(tmp.name)
                tmp_path = tmp.name

            try:
                original_size = os.path.getsize(tmp_path)

                if engine._use_pymupdf:
                    import shutil
                    out_path = tmp_path + '.compressed'
                    shutil.copy2(tmp_path, out_path)

                    with engine.open(out_path) as doc:
                        doc.compress(quality)

                    new_size = os.path.getsize(out_path)
                    saved = original_size - new_size

                    with open(out_path, 'rb') as f:
                        output = io.BytesIO(f.read())

                    os.unlink(out_path)
                else:
                    with engine.open(tmp_path) as doc:
                        doc.compress(quality)
                        output = io.BytesIO()
                        doc.save(output)
                    output.seek(0)
                    new_size = len(output.getvalue())
                    saved = original_size - new_size

                output.seek(0)
                resp = send_file(
                    output,
                    mimetype='application/pdf',
                    as_attachment=True,
                    download_name='compressed.pdf'
                )
                resp.headers['X-Original-Size'] = str(original_size)
                resp.headers['X-Compressed-Size'] = str(new_size)
                resp.headers['X-Saved'] = str(saved)
                return resp
            finally:
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    # ─── Watermark PDF ──────────────────────────────────────────
    @app.route('/api/watermark', methods=['POST'])
    def api_watermark():
        """Add watermark to a PDF."""
        try:
            if 'file' not in request.files:
                return jsonify({'error': 'No file provided'}), 400

            if not engine._use_pymupdf:
                return jsonify({'error': 'Watermark requires PyMuPDF backend'}), 400

            file = request.files['file']
            text = request.form.get('text', 'WATERMARK')
            opacity = float(request.form.get('opacity', 0.3))
            font_size = int(request.form.get('font_size', 48))
            angle = int(request.form.get('angle', 45))

            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                file.save(tmp.name)
                tmp_path = tmp.name

            try:
                with engine.open(tmp_path) as doc:
                    doc.add_watermark(
                        text=text,
                        opacity=opacity,
                        font_size=font_size,
                        angle=angle
                    )
                    output = io.BytesIO()
                    doc.save(output)

                output.seek(0)
                return send_file(
                    output,
                    mimetype='application/pdf',
                    as_attachment=True,
                    download_name='watermarked.pdf'
                )
            finally:
                os.unlink(tmp_path)
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    # ─── Encrypt PDF ────────────────────────────────────────────
    @app.route('/api/encrypt', methods=['POST'])
    def api_encrypt():
        """Encrypt a PDF with password."""
        try:
            if 'file' not in request.files:
                return jsonify({'error': 'No file provided'}), 400

            if not engine._use_pymupdf:
                return jsonify({'error': 'Encryption requires PyMuPDF backend'}), 400

            file = request.files['file']
            password = request.form.get('password', '')
            if not password:
                return jsonify({'error': 'Password is required'}), 400

            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                file.save(tmp.name)
                tmp_path = tmp.name

            try:
                with engine.open(tmp_path) as doc:
                    doc.set_encryption(password)

                with open(tmp_path, 'rb') as f:
                    output = io.BytesIO(f.read())

                output.seek(0)
                return send_file(
                    output,
                    mimetype='application/pdf',
                    as_attachment=True,
                    download_name='encrypted.pdf'
                )
            finally:
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    # ─── Extract Text ───────────────────────────────────────────
    @app.route('/api/extract-text', methods=['POST'])
    def api_extract_text():
        """Extract text from a PDF."""
        try:
            if 'file' not in request.files:
                return jsonify({'error': 'No file provided'}), 400

            file = request.files['file']
            pages = request.form.get('pages', 'all')

            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                file.save(tmp.name)
                tmp_path = tmp.name

            try:
                with engine.open(tmp_path) as doc:
                    if pages == 'all':
                        text = doc.get_all_text()
                    else:
                        from .engine import parse_page_ranges
                        page_list = parse_page_ranges(pages, doc.page_count)
                        text = doc.get_all_text(page_list)

                return jsonify({
                    'success': True,
                    'data': {
                        'text': text,
                        'char_count': len(text),
                        'word_count': len(text.split()),
                        'page_count': doc.page_count
                    }
                })
            finally:
                os.unlink(tmp_path)
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    # ─── Error Handlers ─────────────────────────────────────────
    @app.errorhandler(413)
    def request_entity_too_large(error):
        return jsonify({'error': 'File too large (max 100MB)'}), 413

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Endpoint not found'}), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error'}), 500

    # ─── API Documentation ──────────────────────────────────────
    @app.route('/docs', methods=['GET'])
    def api_docs():
        """Return API documentation."""
        docs = {
            'service': 'PDFPilot Web API',
            'version': '1.0.0',
            'backend': engine.backend,
            'endpoints': {
                'GET /health': 'Health check',
                'POST /api/info': {
                    'description': 'Get PDF metadata',
                    'params': {'file': 'PDF file (multipart)'},
                },
                'POST /api/merge': {
                    'description': 'Merge multiple PDFs',
                    'params': {'files': 'PDF files (multipart, 2+)'},
                },
                'POST /api/split': {
                    'description': 'Split PDF by pages',
                    'params': {
                        'file': 'PDF file (multipart)',
                        'pages': 'Page range (e.g., "1-3,5" or "all")',
                    },
                },
                'POST /api/compress': {
                    'description': 'Compress PDF',
                    'params': {
                        'file': 'PDF file (multipart)',
                        'quality': 'low/medium/high (default: medium)',
                    },
                },
                'POST /api/watermark': {
                    'description': 'Add watermark',
                    'params': {
                        'file': 'PDF file (multipart)',
                        'text': 'Watermark text (default: WATERMARK)',
                        'opacity': '0.0-1.0 (default: 0.3)',
                        'font_size': 'Font size (default: 48)',
                        'angle': 'Rotation angle (default: 45)',
                    },
                },
                'POST /api/encrypt': {
                    'description': 'Encrypt PDF',
                    'params': {
                        'file': 'PDF file (multipart)',
                        'password': 'Encryption password (required)',
                    },
                },
                'POST /api/extract-text': {
                    'description': 'Extract text from PDF',
                    'params': {
                        'file': 'PDF file (multipart)',
                        'pages': 'Page range (default: all)',
                    },
                },
            }
        }
        return jsonify(docs)

    return app
