#!/usr/bin/env python3
"""
Demo script showing how to use the Drug Barcode Lookup System
"""

import json
import os
from app import extract_barcodes_from_image, find_drug_info, load_database

def demo_barcode_lookup():
    """Demonstrate barcode lookup functionality"""
    print("Drug Barcode Lookup System - Demo")
    print("=" * 40)
    
    # Load database
    print("Loading database...")
    database = load_database()
    print(f"✓ Loaded {len(database)} records from database")
    
    # Show some sample barcodes from database
    print("\nSample barcodes in database:")
    sample_barcodes = []
    for item in database:
        for barcode in item.get('barcodes', []):
            sample_barcodes.append(barcode['data'])
            if len(sample_barcodes) >= 5:
                break
        if len(sample_barcodes) >= 5:
            break
    
    for i, barcode in enumerate(sample_barcodes, 1):
        print(f"  {i}. {barcode}")
    
    # Test with known barcode
    print(f"\nTesting with known barcode: {sample_barcodes[0]}")
    test_barcodes = [{'data': sample_barcodes[0], 'type': 'EAN13'}]
    results = find_drug_info(test_barcodes, database)
    
    if results and results[0].get('status') != 'NOT_FOUND':
        result = results[0]
        print("✓ Barcode found in database!")
        print(f"  Drug Name: {result.get('drug_name', 'Unknown')}")
        print(f"  Manufacturer: {result.get('manufacturer', 'Unknown')}")
        print(f"  Batch Number: {result.get('batch_number', 'Unknown')}")
        print(f"  Expiry Date: {result.get('expiry_date', 'Unknown')}")
        print(f"  MRP: {result.get('mrp', 'Unknown')}")
    else:
        print("✗ Barcode not found")
    
    # Test with unknown barcode
    print(f"\nTesting with unknown barcode: 9999999999999")
    test_barcodes = [{'data': '9999999999999', 'type': 'EAN13'}]
    results = find_drug_info(test_barcodes, database)
    
    if results and results[0].get('status') == 'NOT_FOUND':
        print("✓ Correctly identified as unknown barcode")
        print(f"  Message: {results[0].get('message', 'Unknown')}")
    else:
        print("✗ Should have been identified as unknown")
    
    print("\n" + "=" * 40)
    print("Demo completed!")
    print("\nTo use the web interface:")
    print("1. Run: python app.py")
    print("2. Open: http://localhost:5000")
    print("3. Upload an image with a barcode")
    print("4. View the results!")

def demo_image_processing():
    """Demonstrate image processing with sample images"""
    print("\nImage Processing Demo")
    print("-" * 20)
    
    # Check if we have sample images
    images_folder = "images"
    if not os.path.exists(images_folder):
        print("No images folder found")
        return
    
    # Get first few images
    image_files = []
    for file in os.listdir(images_folder):
        if file.lower().endswith(('.jpg', '.jpeg', '.png')):
            image_files.append(os.path.join(images_folder, file))
            if len(image_files) >= 3:
                break
    
    if not image_files:
        print("No image files found in images folder")
        return
    
    print(f"Processing {len(image_files)} sample images...")
    
    for i, image_path in enumerate(image_files, 1):
        print(f"\n{i}. Processing: {os.path.basename(image_path)}")
        
        # Extract barcodes
        barcodes = extract_barcodes_from_image(image_path)
        print(f"   Found {len(barcodes)} barcode(s)")
        
        for barcode in barcodes:
            print(f"   - {barcode['type']}: {barcode['data']}")

def main():
    """Main demo function"""
    # Check if database exists
    if not os.path.exists('barcode_text_results.json'):
        print("✗ Database file not found!")
        print("Please run: python barcode_scanner.py first")
        return
    
    # Run demos
    demo_barcode_lookup()
    demo_image_processing()
    
    print("\n" + "=" * 50)
    print("SYSTEM READY!")
    print("=" * 50)
    print("Your Drug Barcode Lookup System is ready to use.")
    print("\nFeatures:")
    print("✓ Barcode detection from images")
    print("✓ Drug information lookup")
    print("✓ Counterfeit detection")
    print("✓ Web interface for easy use")
    print("\nNext steps:")
    print("1. Start web app: python app.py")
    print("2. Open browser: http://localhost:5000")
    print("3. Upload images and get drug information!")

if __name__ == "__main__":
    main()

