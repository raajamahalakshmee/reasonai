#!/usr/bin/env python3
"""
Install OCR dependencies for PDF processing
"""
import subprocess
import sys
import os

def install_packages():
    """Install required Python packages"""
    packages = [
        "pytesseract==0.3.10",
        "Pillow==10.0.1", 
        "pdf2image==1.16.3"
    ]
    
    for package in packages:
        try:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✓ {package} installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"✗ Failed to install {package}: {e}")

def check_tesseract():
    """Check if Tesseract OCR is installed"""
    try:
        import pytesseract
        pytesseract.get_tesseract_version()
        print("✓ Tesseract OCR is available")
        return True
    except Exception as e:
        print(f"✗ Tesseract OCR not found: {e}")
        print("\nTo install Tesseract OCR:")
        print("Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki")
        print("Mac: brew install tesseract")
        print("Linux: sudo apt-get install tesseract-ocr")
        return False

if __name__ == "__main__":
    print("Setting up OCR for PDF processing...")
    print("=" * 40)
    
    install_packages()
    print("\n" + "=" * 40)
    check_tesseract()
    
    print("\nOCR setup complete!")
    print("Note: If Tesseract is not installed, PDFs will use demo content.")