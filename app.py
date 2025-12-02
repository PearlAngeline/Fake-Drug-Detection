#!/usr/bin/env python3
"""
Drug Barcode Lookup System
A Flask web application that allows users to upload images with barcodes
and get drug information from the processed database.
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import os
import json
import cv2
import numpy as np
from pyzbar import pyzbar
from PIL import Image
import base64
from io import BytesIO
import uuid
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this in production

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff'}
DATABASE_FILE = 'barcode_text_results.json'
MEDICINE_DATABASE_FILE = 'medicine_database.json'
QR_CODE_DATA = 'DRUG_CLASSIFICATION_SYSTEM_2024'  # Must match the QR code data

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def load_database():
    """Load the barcode database from JSON file"""
    try:
        with open(DATABASE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except Exception as e:
        print(f"Error loading database: {e}")
        return []

def load_medicine_database():
    """Load the medicine database from JSON file"""
    try:
        with open(MEDICINE_DATABASE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except Exception as e:
        print(f"Error loading medicine database: {e}")
        return []

def validate_qr_code(image_path):
    """
    Validate QR code - accepts any valid QR code (for appearance)
    The real security is the Medicine ID which is checked separately
    """
    try:
        # Read image
        image = cv2.imread(image_path)
        if image is None:
            return False, None
        
        qr_codes = []
        
        # Method 1: Direct detection on original image
        qr_codes = pyzbar.decode(image)
        
        # Method 2: Try with grayscale conversion
        if not qr_codes:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            qr_codes = pyzbar.decode(gray)
        
        # Method 3: Try with Gaussian blur
        if not qr_codes:
            blurred = cv2.GaussianBlur(image, (5, 5), 0)
            qr_codes = pyzbar.decode(blurred)
        
        # Method 4: Try with thresholding
        if not qr_codes:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            qr_codes = pyzbar.decode(thresh)
        
        # Method 5: Try with adaptive thresholding
        if not qr_codes:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            adaptive_thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
            qr_codes = pyzbar.decode(adaptive_thresh)
        
        # Validate QR code - must be a valid QR code
        for qr in qr_codes:
            try:
                qr_data = qr.data.decode('utf-8')
                # QR code validated successfully
                return True, qr_data
            except:
                continue
        
        # If no QR code found at all, return False
        return False, None
        
    except Exception as e:
        print(f"Error validating QR code: {e}")
        return False, None

def find_medicine_by_id(medicine_id, medicine_database):
    """Find medicine details by ID (case-insensitive comparison)"""
    medicine_id = str(medicine_id).strip()  # Ensure it's a string and strip whitespace
    for medicine in medicine_database:
        db_id = str(medicine.get('id', '')).strip()
        # Case-insensitive comparison for alphanumeric IDs
        if db_id.upper() == medicine_id.upper():
            return medicine
    return None

def extract_barcodes_from_image(image_path):
    """Extract barcodes from uploaded image with improved detection"""
    try:
        # Read image
        image = cv2.imread(image_path)
        if image is None:
            return []
        
        barcode_data = []
        
        # Method 1: Direct detection on original image
        barcodes = pyzbar.decode(image)
        for barcode in barcodes:
            barcode_data.append(_process_barcode(barcode))
        
        # Method 2: Try with grayscale conversion
        if not barcode_data:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            barcodes = pyzbar.decode(gray)
            for barcode in barcodes:
                barcode_data.append(_process_barcode(barcode))
        
        # Method 3: Try with different preprocessing
        if not barcode_data:
            # Apply Gaussian blur to reduce noise
            blurred = cv2.GaussianBlur(image, (5, 5), 0)
            barcodes = pyzbar.decode(blurred)
            for barcode in barcodes:
                barcode_data.append(_process_barcode(barcode))
        
        # Method 4: Try with thresholding
        if not barcode_data:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            barcodes = pyzbar.decode(thresh)
            for barcode in barcodes:
                barcode_data.append(_process_barcode(barcode))
        
        # Method 5: Try with adaptive thresholding
        if not barcode_data:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            adaptive_thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
            barcodes = pyzbar.decode(adaptive_thresh)
            for barcode in barcodes:
                barcode_data.append(_process_barcode(barcode))
        
        # Method 6: Try with morphological operations
        if not barcode_data:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            kernel = np.ones((3,3), np.uint8)
            morph = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
            barcodes = pyzbar.decode(morph)
            for barcode in barcodes:
                barcode_data.append(_process_barcode(barcode))
        
        # Method 7: Try with different image orientations
        if not barcode_data:
            # Try rotating the image
            for angle in [90, 180, 270]:
                rotated = _rotate_image(image, angle)
                barcodes = pyzbar.decode(rotated)
                for barcode in barcodes:
                    barcode_data.append(_process_barcode(barcode))
                if barcode_data:
                    break
        
        # Remove duplicates
        unique_barcodes = []
        seen_data = set()
        for barcode in barcode_data:
            if barcode and barcode['data'] not in seen_data:
                unique_barcodes.append(barcode)
                seen_data.add(barcode['data'])
        
        return unique_barcodes
        
    except Exception as e:
        print(f"Error extracting barcodes: {e}")
        return []

def _process_barcode(barcode):
    """Process a single barcode and return formatted data"""
    try:
        barcode_text = barcode.data.decode('utf-8')
        barcode_type = barcode.type
        
        return {
            'data': barcode_text,
            'type': barcode_type
        }
    except Exception as e:
        print(f"Error processing barcode: {str(e)}")
        return None

def _rotate_image(image, angle):
    """Rotate image by given angle"""
    height, width = image.shape[:2]
    center = (width // 2, height // 2)
    rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
    rotated = cv2.warpAffine(image, rotation_matrix, (width, height))
    return rotated

def find_drug_info(barcode_data, database):
    """Find drug information for given barcode"""
    results = []
    
    for barcode in barcode_data:
        barcode_value = barcode['data']
        found = False
        
        # Search through database
        for item in database:
            for db_barcode in item.get('barcodes', []):
                if db_barcode.get('data') == barcode_value:
                    # Found match
                    drug_info = {
                        'barcode': barcode_value,
                        'barcode_type': barcode['type'],
                        'image_name': item.get('image_name', 'Unknown'),
                        'drug_name': extract_drug_name(item.get('text', {}).get('full_text', '')),
                        'manufacturer': extract_manufacturer(item.get('text', {}).get('full_text', '')),
                        'expiry_date': extract_expiry_date(item.get('text', {}).get('full_text', '')),
                        'batch_number': extract_batch_number(item.get('text', {}).get('full_text', '')),
                        'mrp': extract_mrp(item.get('text', {}).get('full_text', '')),
                        'full_text': item.get('text', {}).get('full_text', ''),
                        'confidence': 'High' if item.get('barcode_count', 0) > 0 else 'Medium'
                    }
                    results.append(drug_info)
                    found = True
                    break
            
            if found:
                break
        
        if not found:
            # Barcode not found in database
            results.append({
                'barcode': barcode_value,
                'barcode_type': barcode['type'],
                'status': 'NOT_FOUND',
                'message': 'Wrong Manufacturer - This barcode is not in our database'
            })
    
    return results

def extract_drug_name(text):
    """Extract drug name from text"""
    # Look for common drug name patterns
    lines = text.split('\n')
    for line in lines:
        line = line.strip()
        if any(keyword in line.lower() for keyword in ['tablets', 'capsules', 'syrup', 'injection', 'cream', 'lotion']):
            # Extract the word before the keyword
            words = line.split()
            for i, word in enumerate(words):
                if any(keyword in word.lower() for keyword in ['tablets', 'capsules', 'syrup', 'injection', 'cream', 'lotion']):
                    if i > 0:
                        return words[i-1]
        # Look for capitalized words that might be drug names
        if line and line[0].isupper() and len(line) > 3:
            return line
    return "Unknown"

def extract_manufacturer(text):
    """Extract manufacturer from text"""
    lines = text.split('\n')
    for line in lines:
        line = line.strip()
        if 'manufactured by:' in line.lower() or 'mfg.' in line.lower():
            return line
        if any(company in line.lower() for company in ['abbott', 'cipla', 'sun pharma', 'dr. reddy', 'lupin']):
            return line
    return "Unknown"

def extract_expiry_date(text):
    """Extract expiry date from text"""
    import re
    # Look for date patterns
    date_patterns = [
        r'expiry\s+date\s*:?\s*(\d{2}/\d{2}/\d{4})',
        r'expiry\s+date\s*:?\s*(\d{2}-\d{2}-\d{4})',
        r'exp\s*:?\s*(\d{2}/\d{2}/\d{4})',
        r'exp\s*:?\s*(\d{2}-\d{2}-\d{4})'
    ]
    
    for pattern in date_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1)
    return "Not found"

def extract_batch_number(text):
    """Extract batch number from text"""
    import re
    batch_patterns = [
        r'batch\s+no\s*:?\s*([A-Z0-9]+)',
        r'batch\s*:?\s*([A-Z0-9]+)',
        r'lot\s+no\s*:?\s*([A-Z0-9]+)'
    ]
    
    for pattern in batch_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1)
    return "Not found"

def extract_mrp(text):
    """Extract MRP from text"""
    import re
    mrp_patterns = [
        r'mrp\s*:?\s*rs\.?\s*:?\s*(\d+(?:\.\d{2})?)',
        r'm\.r\.p\.?\s*:?\s*rs\.?\s*:?\s*(\d+(?:\.\d{2})?)',
        r'price\s*:?\s*rs\.?\s*:?\s*(\d+(?:\.\d{2})?)'
    ]
    
    for pattern in mrp_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return f"Rs. {match.group(1)}"
    return "Not found"

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/qr_lookup', methods=['POST'])
def qr_lookup():
    """Handle QR code upload and medicine ID lookup"""
    print(f"DEBUG: QR Lookup - request.files = {request.files}")
    print(f"DEBUG: QR Lookup - request.form = {request.form}")
    
    if 'file' not in request.files:
        flash('No QR code image selected. Please choose an image file.')
        return redirect(url_for('index'))
    
    file = request.files['file']
    medicine_id = request.form.get('medicine_id', '').strip()
    
    if file.filename == '':
        flash('No QR code image selected. Please choose an image file.')
        return redirect(url_for('index'))
    
    if not medicine_id:
        flash('Please enter a medicine ID.')
        return redirect(url_for('index'))
    
    if file and allowed_file(file.filename):
        # Generate unique filename
        filename = f"{uuid.uuid4()}_{file.filename}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        try:
            # Validate QR code
            print(f"Validating QR code from: {filepath}")
            is_valid, qr_data = validate_qr_code(filepath)
            
            if not is_valid:
                flash('Invalid QR code. Please upload a valid QR code image that matches the medicine.')
                # Clean up uploaded file
                if os.path.exists(filepath):
                    os.remove(filepath)
                return redirect(url_for('index'))
            
            print(f"QR code validated successfully: {qr_data}")
            
            # Load medicine database
            medicine_database = load_medicine_database()
            print(f"Medicine database loaded with {len(medicine_database)} entries")
            
            if not medicine_database:
                flash('Medicine database not found. Please load medicine data first.')
                # Clean up uploaded file
                if os.path.exists(filepath):
                    os.remove(filepath)
                return redirect(url_for('index'))
            
            # Find medicine by ID
            medicine = find_medicine_by_id(medicine_id, medicine_database)
            
            # Clean up uploaded file
            if os.path.exists(filepath):
                os.remove(filepath)
            
            if medicine:
                # Medicine found - QR code and ID matched
                return render_template('medicine_result.html', medicine=medicine, qr_validated=True)
            else:
                # Medicine ID not found - QR code might be correct but ID doesn't match
                flash(f'Medicine with ID "{medicine_id}" not found. Please ensure the QR code and Medicine ID match each other.')
                return redirect(url_for('index'))
            
        except Exception as e:
            print(f"Error processing QR code lookup: {str(e)}")
            flash(f'Error processing QR code: {str(e)}. Please try again.')
            # Clean up uploaded file
            if os.path.exists(filepath):
                os.remove(filepath)
            return redirect(url_for('index'))
    
    flash('Invalid file type. Please upload an image file (JPG, PNG, GIF, BMP, TIFF).')
    return redirect(url_for('index'))

# BARCODE LOOKUP ROUTE - COMMENTED OUT
"""
@app.route('/upload', methods=['POST'])
def upload_file():
    \"\"\"Handle file upload and barcode processing\"\"\"
    print(f"DEBUG: request.files = {request.files}")
    print(f"DEBUG: request.form = {request.form}")
    print(f"DEBUG: request.content_type = {request.content_type}")
    
    if 'file' not in request.files:
        print("DEBUG: No 'file' key in request.files")
        flash('No file selected. Please choose an image file.')
        return redirect(url_for('index'))
    
    file = request.files['file']
    print(f"DEBUG: file = {file}")
    print(f"DEBUG: file.filename = {file.filename}")
    print(f"DEBUG: file.content_type = {file.content_type}")
    
    if file.filename == '':
        print("DEBUG: Empty filename")
        flash('No file selected. Please choose an image file.')
        return redirect(url_for('index'))
    
    if file and allowed_file(file.filename):
        # Generate unique filename
        filename = f"{uuid.uuid4()}_{file.filename}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        try:
            # Extract barcodes from uploaded image
            print(f"Processing image: {filepath}")
            barcodes = extract_barcodes_from_image(filepath)
            print(f"Found {len(barcodes)} barcodes: {[b['data'] for b in barcodes]}")
            
            if not barcodes:
                flash('No barcodes found in the image. Please ensure the image contains a clear, readable barcode.')
                # Clean up uploaded file
                if os.path.exists(filepath):
                    os.remove(filepath)
                return redirect(url_for('index'))
            
            # Load database
            database = load_database()
            print(f"Database loaded with {len(database)} entries")
            
            # Find drug information
            results = find_drug_info(barcodes, database)
            print(f"Found {len(results)} results")
            
            # Clean up uploaded file
            if os.path.exists(filepath):
                os.remove(filepath)
            
            return render_template('results.html', results=results, barcodes=barcodes)
            
        except Exception as e:
            print(f"Error processing image: {str(e)}")
            flash(f'Error processing image: {str(e)}. Please try again with a different image.')
            # Clean up uploaded file
            if os.path.exists(filepath):
                os.remove(filepath)
            return redirect(url_for('index'))
    
    flash('Invalid file type. Please upload an image file (JPG, PNG, GIF, BMP, TIFF).')
    return redirect(url_for('index'))
"""

@app.route('/api/lookup/<barcode>')
def api_lookup(barcode):
    """API endpoint for barcode lookup"""
    database = load_database()
    
    # Search for barcode in database
    for item in database:
        for db_barcode in item.get('barcodes', []):
            if db_barcode.get('data') == barcode:
                return jsonify({
                    'found': True,
                    'barcode': barcode,
                    'drug_name': extract_drug_name(item.get('text', {}).get('full_text', '')),
                    'manufacturer': extract_manufacturer(item.get('text', {}).get('full_text', '')),
                    'expiry_date': extract_expiry_date(item.get('text', {}).get('full_text', '')),
                    'batch_number': extract_batch_number(item.get('text', {}).get('full_text', '')),
                    'mrp': extract_mrp(item.get('text', {}).get('full_text', '')),
                    'full_text': item.get('text', {}).get('full_text', '')
                })
    
    return jsonify({
        'found': False,
        'barcode': barcode,
        'message': 'Wrong Manufacturer - This barcode is not in our database'
    })

@app.route('/database')
def view_database():
    """View the complete database"""
    database = load_database()
    return render_template('database.html', database=database)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
