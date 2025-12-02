#!/usr/bin/env python3
"""
Barcode Scanner with OCR Text Extraction
This script processes images to extract barcodes and text, then associates them together.
"""

import cv2
import numpy as np
from pyzbar import pyzbar
import pytesseract
from PIL import Image
import os
import json
from datetime import datetime
import argparse

class BarcodeTextScanner:
    def __init__(self, images_folder="images", output_file="barcode_text_results.json"):
        self.images_folder = images_folder
        self.output_file = output_file
        self.results = []
        
    def preprocess_image(self, image_path):
        """Preprocess image for better barcode and text detection"""
        # Read image
        image = cv2.imread(image_path)
        if image is None:
            print(f"Warning: Could not read image {image_path}")
            return None
            
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Apply threshold to get binary image
        _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        return thresh, image
    
    def extract_barcodes(self, image_path):
        """Extract barcodes from image with improved detection"""
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                return []
            
            barcode_data = []
            
            # Method 1: Direct detection on original image
            barcodes = pyzbar.decode(image)
            for barcode in barcodes:
                barcode_data.append(self._process_barcode(barcode))
            
            # Method 2: Try with grayscale conversion
            if not barcode_data:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                barcodes = pyzbar.decode(gray)
                for barcode in barcodes:
                    barcode_data.append(self._process_barcode(barcode))
            
            # Method 3: Try with different preprocessing
            if not barcode_data:
                # Apply Gaussian blur to reduce noise
                blurred = cv2.GaussianBlur(image, (5, 5), 0)
                barcodes = pyzbar.decode(blurred)
                for barcode in barcodes:
                    barcode_data.append(self._process_barcode(barcode))
            
            # Method 4: Try with thresholding
            if not barcode_data:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                barcodes = pyzbar.decode(thresh)
                for barcode in barcodes:
                    barcode_data.append(self._process_barcode(barcode))
            
            # Method 5: Try with adaptive thresholding
            if not barcode_data:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                adaptive_thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
                barcodes = pyzbar.decode(adaptive_thresh)
                for barcode in barcodes:
                    barcode_data.append(self._process_barcode(barcode))
            
            # Method 6: Try with morphological operations
            if not barcode_data:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                kernel = np.ones((3,3), np.uint8)
                morph = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
                barcodes = pyzbar.decode(morph)
                for barcode in barcodes:
                    barcode_data.append(self._process_barcode(barcode))
            
            # Method 7: Try with different image orientations
            if not barcode_data:
                # Try rotating the image
                for angle in [90, 180, 270]:
                    rotated = self._rotate_image(image, angle)
                    barcodes = pyzbar.decode(rotated)
                    for barcode in barcodes:
                        barcode_data.append(self._process_barcode(barcode))
                    if barcode_data:
                        break
            
            # Remove duplicates
            unique_barcodes = []
            seen_data = set()
            for barcode in barcode_data:
                if barcode['data'] not in seen_data:
                    unique_barcodes.append(barcode)
                    seen_data.add(barcode['data'])
            
            return unique_barcodes
            
        except Exception as e:
            print(f"Error extracting barcodes from {image_path}: {str(e)}")
            return []
    
    def _process_barcode(self, barcode):
        """Process a single barcode and return formatted data"""
        try:
            barcode_text = barcode.data.decode('utf-8')
            barcode_type = barcode.type
            
            # Get barcode position
            rect = barcode.rect
            
            return {
                'data': barcode_text,
                'type': barcode_type,
                'position': {
                    'x': rect.left,
                    'y': rect.top,
                    'width': rect.width,
                    'height': rect.height
                }
            }
        except Exception as e:
            print(f"Error processing barcode: {str(e)}")
            return None
    
    def _rotate_image(self, image, angle):
        """Rotate image by given angle"""
        height, width = image.shape[:2]
        center = (width // 2, height // 2)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(image, rotation_matrix, (width, height))
        return rotated
    
    def extract_text(self, image_path):
        """Extract text from image using OCR"""
        try:
            # Read image with PIL
            image = Image.open(image_path)
            
            # Configure tesseract for better accuracy
            custom_config = r'--oem 3 --psm 6'
            
            # Extract text
            text = pytesseract.image_to_string(image, config=custom_config)
            
            # Clean up text
            text = text.strip()
            
            # Also try to get text with bounding boxes for more detailed info
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            # Extract words with their positions
            words = []
            for i in range(len(data['text'])):
                if int(data['conf'][i]) > 30:  # Confidence threshold
                    word_text = data['text'][i].strip()
                    if word_text:
                        words.append({
                            'text': word_text,
                            'confidence': int(data['conf'][i]),
                            'position': {
                                'x': data['left'][i],
                                'y': data['top'][i],
                                'width': data['width'][i],
                                'height': data['height'][i]
                            }
                        })
            
            return {
                'full_text': text,
                'words': words
            }
            
        except Exception as e:
            print(f"Error extracting text from {image_path}: {str(e)}")
            return {'full_text': '', 'words': []}
    
    def process_single_image(self, image_path):
        """Process a single image to extract barcodes and text"""
        print(f"Processing: {image_path}")
        
        # Extract barcodes
        barcodes = self.extract_barcodes(image_path)
        
        # Extract text
        text_data = self.extract_text(image_path)
        
        # Create result entry
        result = {
            'image_path': image_path,
            'image_name': os.path.basename(image_path),
            'timestamp': datetime.now().isoformat(),
            'barcodes': barcodes,
            'text': text_data,
            'barcode_count': len(barcodes),
            'has_text': bool(text_data['full_text'].strip())
        }
        
        return result
    
    def process_all_images(self):
        """Process all images in the images folder"""
        if not os.path.exists(self.images_folder):
            print(f"Error: Images folder '{self.images_folder}' not found")
            return
        
        # Get all image files
        image_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif')
        image_files = []
        
        for file in os.listdir(self.images_folder):
            if file.lower().endswith(image_extensions):
                image_files.append(os.path.join(self.images_folder, file))
        
        if not image_files:
            print(f"No image files found in '{self.images_folder}'")
            return
        
        print(f"Found {len(image_files)} images to process")
        
        # Process each image
        for image_path in image_files:
            try:
                result = self.process_single_image(image_path)
                self.results.append(result)
                
                # Print summary for this image
                print(f"  - Barcodes found: {result['barcode_count']}")
                print(f"  - Text extracted: {result['has_text']}")
                if result['barcodes']:
                    for barcode in result['barcodes']:
                        print(f"    Barcode: {barcode['data']} (Type: {barcode['type']})")
                print()
                
            except Exception as e:
                print(f"Error processing {image_path}: {str(e)}")
                continue
        
        # Save results
        self.save_results()
        
        # Print summary
        self.print_summary()
    
    def save_results(self):
        """Save results to JSON file"""
        try:
            with open(self.output_file, 'w', encoding='utf-8') as f:
                json.dump(self.results, f, indent=2, ensure_ascii=False)
            print(f"Results saved to: {self.output_file}")
        except Exception as e:
            print(f"Error saving results: {str(e)}")
    
    def print_summary(self):
        """Print processing summary"""
        total_images = len(self.results)
        images_with_barcodes = sum(1 for r in self.results if r['barcode_count'] > 0)
        images_with_text = sum(1 for r in self.results if r['has_text'])
        total_barcodes = sum(r['barcode_count'] for r in self.results)
        
        print("\n" + "="*50)
        print("PROCESSING SUMMARY")
        print("="*50)
        print(f"Total images processed: {total_images}")
        print(f"Images with barcodes: {images_with_barcodes}")
        print(f"Images with text: {images_with_text}")
        print(f"Total barcodes found: {total_barcodes}")
        print(f"Results saved to: {self.output_file}")
        print("="*50)
    
    def get_barcode_text_associations(self):
        """Get associations between barcodes and text for each image"""
        associations = []
        
        for result in self.results:
            if result['barcode_count'] > 0 and result['has_text']:
                association = {
                    'image_name': result['image_name'],
                    'image_path': result['image_path'],
                    'barcodes': result['barcodes'],
                    'extracted_text': result['text']['full_text'],
                    'text_words': result['text']['words']
                }
                associations.append(association)
        
        return associations

def main():
    parser = argparse.ArgumentParser(description='Barcode Scanner with OCR Text Extraction')
    parser.add_argument('--images', default='images', help='Path to images folder (default: images)')
    parser.add_argument('--output', default='barcode_text_results.json', help='Output JSON file (default: barcode_text_results.json)')
    parser.add_argument('--single', help='Process a single image file')
    
    args = parser.parse_args()
    
    # Initialize scanner
    scanner = BarcodeTextScanner(args.images, args.output)
    
    if args.single:
        # Process single image
        if os.path.exists(args.single):
            result = scanner.process_single_image(args.single)
            scanner.results = [result]
            scanner.save_results()
            scanner.print_summary()
        else:
            print(f"Error: File '{args.single}' not found")
    else:
        # Process all images
        scanner.process_all_images()
    
    # Show associations
    associations = scanner.get_barcode_text_associations()
    if associations:
        print(f"\nFound {len(associations)} images with both barcodes and text:")
        for assoc in associations:
            print(f"\nImage: {assoc['image_name']}")
            print(f"Barcodes: {[b['data'] for b in assoc['barcodes']]}")
            print(f"Text: {assoc['extracted_text'][:100]}...")

if __name__ == "__main__":
    main()

