"""
CSV Storage Module - Fallback when MySQL is unavailable
Stores registration and payment data in CSV files
"""

import csv
import os
from datetime import datetime
from typing import Dict, List, Optional
import json

class CSVStorage:
    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        self.registrations_file = os.path.join(data_dir, 'registrations.csv')
        self.payments_file = os.path.join(data_dir, 'payments.csv')
        
        # Create data directory if not exists
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
        
        # Initialize CSV files with headers if they don't exist
        self._init_files()
    
    def _init_files(self):
        """Initialize CSV files with headers"""
        # Registrations file
        if not os.path.exists(self.registrations_file):
            with open(self.registrations_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'registration_id', 'team_name', 'lead_name', 'lead_email', 
                    'team_size', 'team_members_json', 'payment_amount', 
                    'payment_status', 'registration_date'
                ])
        
        # Payments file
        if not os.path.exists(self.payments_file):
            with open(self.payments_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'payment_id', 'registration_id', 'transaction_id', 
                    'amount', 'screenshot_path', 'verification_status', 
                    'verification_confidence', 'extracted_amount', 
                    'payment_date', 'verified_by', 'notes'
                ])
    
    def save_registration(self, data: Dict) -> str:
        """Save registration to CSV and return registration_id"""
        try:
            # Check for duplicate email
            if self.email_exists(data['leadEmail']):
                raise ValueError(f"Email {data['leadEmail']} is already registered")
            
            # Generate registration ID
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            reg_id = f"REG{timestamp}{data['teamName'][:3].upper()}"
            
            # Prepare row data
            row = [
                reg_id,
                data['teamName'],
                data['leadName'],
                data['leadEmail'],
                data['teamSize'],
                json.dumps(data['teamMembers']),  # Store as JSON string
                data.get('paymentAmount', 0),
                data.get('paymentStatus', 'pending'),
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ]
            
            # Append to CSV
            with open(self.registrations_file, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(row)
            
            return reg_id
            
        except Exception as e:
            print(f"Error saving registration to CSV: {e}")
            raise
    
    def save_payment(self, payment_data: Dict) -> bool:
        """Save payment verification to CSV"""
        try:
            # Check for duplicate transaction ID (if provided and not empty)
            transaction_id = payment_data.get('transaction_id', '')
            if transaction_id and transaction_id not in ['PENDING', 'AUTO_VERIFIED']:
                if self.transaction_exists(transaction_id):
                    raise ValueError(f"Transaction ID {transaction_id} already exists")
            
            row = [
                f"PAY{datetime.now().strftime('%Y%m%d%H%M%S')}",
                payment_data['registration_id'],
                transaction_id,
                payment_data.get('amount', 0),
                payment_data.get('screenshot_path', ''),
                payment_data.get('verification_status', 'pending'),
                payment_data.get('verification_confidence', 0),
                payment_data.get('extracted_amount', 0),
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                payment_data.get('verified_by', 'OCR'),
                payment_data.get('notes', '')
            ]
            
            # Append to CSV
            with open(self.payments_file, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(row)
            
            return True
            
        except Exception as e:
            print(f"Error saving payment to CSV: {e}")
            raise
    
    def get_registration(self, registration_id: str) -> Optional[Dict]:
        """Get registration by ID"""
        try:
            with open(self.registrations_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row['registration_id'] == registration_id:
                        # Parse team_members JSON
                        row['team_members'] = json.loads(row['team_members_json'])
                        return row
            return None
        except Exception as e:
            print(f"Error reading registration from CSV: {e}")
            return None
    
    def get_all_registrations(self) -> List[Dict]:
        """Get all registrations"""
        try:
            registrations = []
            with open(self.registrations_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    row['team_members'] = json.loads(row['team_members_json'])
                    registrations.append(row)
            return registrations
        except Exception as e:
            print(f"Error reading registrations from CSV: {e}")
            return []
    
    def update_payment_status(self, registration_id: str, status: str) -> bool:
        """Update payment status for a registration"""
        try:
            rows = []
            updated = False
            
            # Read all rows
            with open(self.registrations_file, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                headers = next(reader)
                rows.append(headers)
                
                for row in reader:
                    if row[0] == registration_id:  # registration_id is first column
                        row[7] = status  # payment_status is 8th column
                        updated = True
                    rows.append(row)
            
            # Write back all rows
            if updated:
                with open(self.registrations_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerows(rows)
            
            return updated
            
        except Exception as e:
            print(f"Error updating payment status in CSV: {e}")
            return False
    
    def get_stats(self) -> Dict:
        """Get registration statistics"""
        try:
            registrations = self.get_all_registrations()
            
            total = len(registrations)
            verified = sum(1 for r in registrations if r['payment_status'] == 'verified')
            pending = sum(1 for r in registrations if r['payment_status'] == 'pending')
            
            return {
                'total_registrations': total,
                'verified_payments': verified,
                'pending_payments': pending
            }
        except Exception as e:
            print(f"Error getting stats from CSV: {e}")
            return {
                'total_registrations': 0,
                'verified_payments': 0,
                'pending_payments': 0
            }
    
    def get_pending_payments(self) -> List[Dict]:
        """Get all registrations with pending payments"""
        try:
            registrations = self.get_all_registrations()
            return [r for r in registrations if r['payment_status'] == 'pending']
        except Exception as e:
            print(f"Error getting pending payments from CSV: {e}")
            return []
    
    def email_exists(self, email: str) -> bool:
        """Check if email already exists in registrations"""
        try:
            with open(self.registrations_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row['lead_email'].lower() == email.lower():
                        return True
            return False
        except Exception as e:
            print(f"Error checking email in CSV: {e}")
            return False
    
    def get_registration_by_email(self, email: str) -> Optional[Dict]:
        """Get registration by email"""
        try:
            with open(self.registrations_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row['lead_email'].lower() == email.lower():
                        row['team_members'] = json.loads(row['team_members_json'])
                        return row
            return None
        except Exception as e:
            print(f"Error getting registration by email from CSV: {e}")
            return None
    
    def transaction_exists(self, transaction_id: str) -> bool:
        """Check if transaction ID already exists in payments"""
        try:
            if not os.path.exists(self.payments_file):
                return False
            
            with open(self.payments_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row['transaction_id'] == transaction_id:
                        return True
            return False
        except Exception as e:
            print(f"Error checking transaction ID in CSV: {e}")
            return False
