"""
PDFPilot - Lightweight PDF Intelligent Processing Engine CLI

A zero-dependency (core) PDF processing toolkit with merge, split, compress,
extract, watermark, encrypt, and web API capabilities.
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="pdfpilot",
    version="1.0.0",
    author="PDFPilot Team",
    description="Lightweight PDF Intelligent Processing Engine CLI",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/gitstq/PDFPilot",
    license="MIT",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.8",
    install_requires=[],
    extras_require={
        'full': [
            'PyMuPDF>=1.23.0',
            'flask>=3.0.0',
        ],
        'pymupdf': [
            'PyMuPDF>=1.23.0',
        ],
        'web': [
            'flask>=3.0.0',
        ],
    },
    entry_points={
        'console_scripts': [
            'pdfpilot=pdfpilot.__main__:main',
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Utilities",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Environment :: Console",
        "Operating System :: OS Independent",
    ],
    keywords=["pdf", "merge", "split", "compress", "watermark", "encrypt", "cli", "pdf-processing"],
)
