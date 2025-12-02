#!/usr/bin/env python3
"""
Startup script for the Drug Barcode Lookup Web Application
"""

import os
import sys
import subprocess
import webbrowser
import time
from pathlib import Path

def check_dependencies():
    """Check if all required dependencies are installed"""
    print("Checking dependencies...")
    
    try:
        import flask
        import cv2
        import pyzbar
        import pytesseract
        from PIL import Image
        import numpy as np
        print("✓ All Python dependencies are installed")
        return True
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def check_system_dependencies():
    """Check if system dependencies are available"""
    print("Checking system dependencies...")
    
    # Check Tesseract
    try:
        result = subprocess.run(['tesseract', '--version'], 
                              capture_output=True, text=True, check=True)
        print("✓ Tesseract OCR is installed")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("✗ Tesseract OCR not found!")
        print("Please install Tesseract OCR:")
        print("  - macOS: brew install tesseract")
        print("  - Ubuntu/Debian: sudo apt-get install tesseract-ocr")
        return False
    
    # Check zbar
    try:
        result = subprocess.run(['zbarimg', '--version'], 
                              capture_output=True, text=True, check=True)
        print("✓ ZBar library is installed")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("✗ ZBar library not found!")
        print("Please install ZBar:")
        print("  - macOS: brew install zbar")
        print("  - Ubuntu/Debian: sudo apt-get install libzbar0")
        return False
    
    return True

def check_database():
    """Check if database file exists"""
    print("Checking database...")
    
    if os.path.exists('barcode_text_results.json'):
        print("✓ Database file found")
        return True
    else:
        print("✗ Database file not found!")
        print("Please run the barcode scanner first:")
        print("  python barcode_scanner.py")
        return False

def start_web_app():
    """Start the Flask web application"""
    print("\n" + "="*50)
    print("Starting Drug Barcode Lookup Web Application")
    print("="*50)
    
    # Start Flask app
    try:
        from app import app
        print("Web application is starting...")
        print("Open your browser and go to: http://localhost:5000")
        print("Press Ctrl+C to stop the server")
        print("\n" + "="*50)
        
        # Open browser automatically
        time.sleep(2)
        webbrowser.open('http://localhost:5000')
        
        # Run Flask app
        app.run(debug=True, host='0.0.0.0', port=5000)
        
    except Exception as e:
        print(f"Error starting web application: {e}")
        return False

def main():
    """Main function"""
    print("Drug Barcode Lookup Web Application")
    print("="*40)
    
    # Check all dependencies
    if not check_dependencies():
        return False
    
    if not check_system_dependencies():
        return False
    
    if not check_database():
        return False
    
    print("\n✓ All checks passed!")
    
    # Start the web application
    start_web_app()

if __name__ == "__main__":
    main()

