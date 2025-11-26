"""
Automated Payment Screenshot Verification using OCR
Extracts amount and transaction ID from UPI payment screenshots
"""

import re
import cv2
import numpy as np
from PIL import Image
import os

# Try to import pytesseract
try:
    import pytesseract
    TESSERACT_AVAILABLE = True
    # Set Tesseract path (update this if needed)
    # For Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    
    # Test if tesseract is actually installed
    try:
        pytesseract.get_tesseract_version()
    except Exception:
        TESSERACT_AVAILABLE = False
        print("⚠️  WARNING: Tesseract OCR is not installed. OCR-based payment verification will be disabled.")
        print("   To enable OCR verification, install Tesseract from:")
        print("   https://github.com/UB-Mannheim/tesseract/wiki")
except ImportError:
    TESSERACT_AVAILABLE = False
    print("⚠️  WARNING: pytesseract library not available. OCR verification disabled.")

class PaymentVerifier:
    """Verify UPI payment screenshots automatically"""
    
    def __init__(self):
        self.ocr_available = TESSERACT_AVAILABLE
        self.amount_patterns = [
            r'₹\s*([\d,]+(?:\.\d{2})?)',        # ₹250 or ₹2,500.00
            r'Rs\.?\s*([\d,]+(?:\.\d{2})?)',   # Rs.250 or Rs 2,500.00
            r'INR\s*([\d,]+(?:\.\d{2})?)',     # INR 250 or INR 2,500.00
            r'Amount[:\s]+₹?\s*([\d,]+(?:\.\d{2})?)',  # Amount: ₹250 or Amount 250.00
            r'Paid[:\s]+₹?\s*([\d,]+(?:\.\d{2})?)',     # Paid: ₹250 or Paid 250.00
            r'Total[:\s]+₹?\s*([\d,]+(?:\.\d{2})?)',    # Total: 250.00
            r'([\d,]+)\.00',                  # 250.00 or 2,500.00
        ]
        
        self.transaction_patterns = [
            r'UPI\s*(?:ID|Ref)[:\s]+(\d{12,})',        # UPI ID: 123456789012
            r'Transaction\s*(?:ID|No)[:\s]+(\d{12,})', # Transaction ID: 123456789012
            r'Ref(?:erence)?\s*No\.?[:\s]+(\d{12,})',  # Ref No: 123456789012
            r'UTR[:\s]+(\d{12,})',                      # UTR: 123456789012
            r'Order\s*ID[:\s]+(\d{12,})',              # Order ID: 123456789012
            r'(\d{12,16})',                              # Any 12-16 digit number
        ]
    
    def preprocess_image(self, image_path):
        """Preprocess image for better OCR accuracy"""
        try:
            # Check if file exists
            if not os.path.exists(image_path):
                print(f"Image file not found: {image_path}")
                return None
            
            # Read image
            img = cv2.imread(image_path)
            if img is None:
                print(f"Failed to read image: {image_path}")
                return None
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Apply thresholding to get binary image
            _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Denoise
            denoised = cv2.fastNlMeansDenoising(thresh, None, 10, 7, 21)
            
            # Increase contrast
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            enhanced = clahe.apply(denoised)
            
            return enhanced
            
        except Exception as e:
            print(f"Error preprocessing image: {e}")
            return None
    
    def extract_text(self, image_path):
        """Extract text from image using OCR"""
        if not self.ocr_available:
            print("⚠️  OCR not available - Tesseract not installed")
            return ""
        
        if not os.path.exists(image_path):
            print(f"Image file not found: {image_path}")
            return ""
        
        try:
            # Preprocess image
            processed_img = self.preprocess_image(image_path)
            
            if processed_img is not None:
                # Try with preprocessed image first
                text = pytesseract.image_to_string(processed_img, lang='eng', config='--psm 6')
                if text and len(text.strip()) >= 10:
                    return text
            
            # Fallback: Try with original image using PIL
            try:
                pil_img = Image.open(image_path)
                text = pytesseract.image_to_string(pil_img, lang='eng')
                if text:
                    return text
            except Exception as pil_error:
                print(f"PIL fallback failed: {pil_error}")
            
            # Final fallback: Direct cv2 read
            img = cv2.imread(image_path)
            if img is not None:
                text = pytesseract.image_to_string(img, lang='eng')
                return text if text else ""
            
            return ""
            
        except Exception as e:
            print(f"Error extracting text: {e}")
            import traceback
            traceback.print_exc()
            return ""
    
    def extract_amount(self, text):
        """Extract payment amount from text"""
        amounts = []
        
        for pattern in self.amount_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    # Remove commas and handle decimals
                    cleaned = match.replace(',', '').strip()
                    # Convert to float first, then int (to handle .00)
                    amount = int(float(cleaned))
                    if 300 <= amount <= 1200:  # Valid range: ₹300 to ₹1,200 (1-4 members)
                        amounts.append(amount)
                except (ValueError, AttributeError):
                    continue
        
        # Return most common amount or first found
        if amounts:
            return max(set(amounts), key=amounts.count)
        return None
    
    def extract_transaction_id(self, text):
        """Extract UPI transaction ID from text"""
        for pattern in self.transaction_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0]
        return None
    
    def verify_payment(self, image_path, expected_amount, provided_transaction_id=None):
        """
        Verify payment screenshot
        
        Args:
            image_path: Path to payment screenshot
            expected_amount: Expected payment amount (e.g., 750 for 3 members)
            provided_transaction_id: Transaction ID entered by user (optional)
        
        Returns:
            dict: Verification result with status and details
        """
        result = {
            'verified': False,
            'confidence': 0,
            'extracted_amount': None,
            'extracted_transaction_id': None,
            'amount_match': False,
            'transaction_match': False,
            'message': '',
            'ocr_text': '',
            'ocr_available': self.ocr_available
        }
        
        # Validate inputs
        if not image_path or not os.path.exists(image_path):
            result['message'] = f'Invalid or missing image file: {image_path}'
            return result
        
        if not expected_amount or expected_amount <= 0:
            result['message'] = 'Invalid expected amount'
            return result
        
        # Check if OCR is available
        if not self.ocr_available:
            result['message'] = 'OCR verification not available - manual review required'
            result['confidence'] = 0
            return result
        
        try:
            # Extract text from image
            text = self.extract_text(image_path)
            result['ocr_text'] = text[:500]  # Store first 500 chars for debugging
            
            if not text or len(text.strip()) < 10:
                result['message'] = 'Unable to read screenshot. Please ensure image is clear.'
                return result
            
            # Extract amount
            extracted_amount = self.extract_amount(text)
            result['extracted_amount'] = extracted_amount
            
            # Extract transaction ID
            extracted_txn_id = self.extract_transaction_id(text)
            result['extracted_transaction_id'] = extracted_txn_id
            
            # Verify amount
            if extracted_amount:
                # Allow 10 rupee tolerance for rounding
                if abs(extracted_amount - expected_amount) <= 10:
                    result['amount_match'] = True
                    result['confidence'] += 50
                else:
                    result['message'] = f'Amount mismatch: Found ₹{extracted_amount}, expected ₹{expected_amount}'
            else:
                result['message'] = 'Could not detect amount in screenshot'
            
            # Verify transaction ID if provided
            if provided_transaction_id:
                if extracted_txn_id:
                    if extracted_txn_id == provided_transaction_id:
                        result['transaction_match'] = True
                        result['confidence'] += 30
                    else:
                        result['message'] = f'Transaction ID mismatch: Found {extracted_txn_id}, expected {provided_transaction_id}'
                else:
                    # If we can't extract transaction ID but user provided one, give partial credit
                    result['confidence'] += 20
            else:
                # If transaction ID found, give credit
                if extracted_txn_id:
                    result['confidence'] += 20
            
            # Check if UPI-related keywords present
            upi_keywords = ['upi', 'paid', 'success', 'completed', 'transaction']
            text_lower = text.lower()
            if any(keyword in text_lower for keyword in upi_keywords):
                result['confidence'] += 20
            
            # Determine if verified
            if result['confidence'] >= 70 and result['amount_match']:
                result['verified'] = True
                result['message'] = 'Payment verified successfully via automated OCR'
            elif result['confidence'] >= 50:
                result['verified'] = False
                result['message'] = 'Partial verification - requires manual review'
            else:
                result['verified'] = False
                if not result['message']:
                    result['message'] = 'Verification failed - please ensure screenshot is clear and complete'
            
            return result
            
        except Exception as e:
            result['message'] = f'Verification error: {str(e)}'
            return result
    
    def quick_verify(self, image_path, expected_amount):
        """Quick verification - just check if amount matches"""
        try:
            text = self.extract_text(image_path)
            amount = self.extract_amount(text)
            
            if amount and abs(amount - expected_amount) <= 10:
                return True
            return False
        except:
            return False


def verify_payment_screenshot(image_path, expected_amount, transaction_id=None):
    """
    Convenience function for payment verification
    
    Usage:
        result = verify_payment_screenshot('screenshot.jpg', 750, '123456789012')
        if result['verified']:
            print('Payment verified!')
    """
    verifier = PaymentVerifier()
    return verifier.verify_payment(image_path, expected_amount, transaction_id)


# Example usage
if __name__ == '__main__':
    # Test the verification
    test_image = 'test_screenshot.jpg'
    expected_amount = 900  # 3 members × ₹300
    transaction_id = '123456789012'
    
    if os.path.exists(test_image):
        result = verify_payment_screenshot(test_image, expected_amount, transaction_id)
        print(f"Verification Result: {result}")
    else:
        print(f"Test image not found: {test_image}")
