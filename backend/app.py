from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
from datetime import datetime
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
from payment_verification import PaymentVerifier
from csv_storage import CSVStorage
from email_service import EmailService, get_email_service
import secrets

# Import backup system
try:
    from auto_backup import AutoBackup
    BACKUP_ENABLED = True
except ImportError:
    BACKUP_ENABLED = False
    print("⚠️  Auto-backup module not found. Backup features disabled.")

# Import database initialization
try:
    from init_database import initialize_database
    DB_INIT_ENABLED = True
except ImportError:
    DB_INIT_ENABLED = False
    print("⚠️  Database auto-initialization module not found.")

# Load environment variables
load_dotenv()

CWD = os.path.abspath(os.path.dirname(__file__))
FRONTEND_DIR = os.path.abspath(os.path.join(CWD, '..', 'frontend'))
app = Flask(__name__, template_folder=FRONTEND_DIR, static_folder=FRONTEND_DIR, static_url_path='')
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'ikigai-hackathon-secret-key-2024')

# Upload folder configuration
app.config['UPLOAD_FOLDER'] = os.path.join(CWD, 'uploads', 'payment_screenshots')
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB max file size
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}

# Create upload directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

CORS(app)

# Initialize services
payment_verifier = PaymentVerifier()
csv_storage = CSVStorage()
email_service = EmailService()
backup_system = AutoBackup() if BACKUP_ENABLED else None

# Database mode flag
USE_CSV = False  # Will be set to True if MySQL fails

# Helper function to check allowed file extensions
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# MySQL Configuration
DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'port': int(os.getenv('MYSQL_PORT', 3306)),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', ''),
    'database': os.getenv('MYSQL_DATABASE', 'ikigai_hackathon'),
    'charset': 'utf8mb4',
    'use_unicode': True
}

def get_db_connection():
    """Create and return a MySQL database connection"""
    global USE_CSV
    
    # Initialize database and tables if they don't exist
    if DB_INIT_ENABLED:
        try:
            initialize_database()
        except Exception as e:
            print(f"⚠️  Database initialization check failed: {e}")
    
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        print("⚠️  Switching to CSV storage mode...")
        USE_CSV = True
        return None

# ============================================
# PAGE ROUTES
# ============================================

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/payment')
def payment_page():
    return render_template('payment.html')

@app.route('/thank-you')
def thank_you():
    return render_template('thank_you.html')

@app.route('/admin')
def admin():
    return render_template('admin.html')

# ============================================
# API ROUTES
# ============================================

@app.route('/api/register', methods=['POST'])
def register():
    """Handle team registration"""
    global USE_CSV
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['teamName', 'leadName', 'leadEmail', 'leadPhone', 'universityName', 'teamSize', 'teamMembers', 'abstract']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Validate abstract word count
        abstract = data.get('abstract', '')
        word_count = len(abstract.split())
        if word_count < 150:
            return jsonify({'error': f'Idea abstract is too short. Minimum 150 words required. Current: {word_count} words'}), 400
        
        # Debug: Log team members data
        print(f"\n📋 Registration Data:")
        print(f"  Team: {data.get('teamName')}")
        print(f"  Team Size: {data.get('teamSize')}")
        print(f"  Lead: {data.get('leadName')} ({data.get('leadEmail')})")
        print(f"  Team Members JSON: {data.get('teamMembers')[:200]}..." if len(data.get('teamMembers', '')) > 200 else f"  Team Members JSON: {data.get('teamMembers')}")
        
        # Try MySQL first, fallback to CSV
        conn = get_db_connection()
        
        if conn is None or USE_CSV:
            # Use CSV storage
            print("📁 Using CSV storage for registration")
            try:
                registration_id = csv_storage.save_registration(data)
                return jsonify({
                    'success': True,
                    'message': 'Registration successful! Please proceed to payment.',
                    'registration_id': registration_id,
                    'team_name': data.get('teamName'),
                    'payment_amount': data.get('paymentAmount', 0),
                    'redirect_url': '/payment.html'
                })
            except ValueError as ve:
                # Duplicate email error
                if 'already registered' in str(ve):
                    return jsonify({'error': 'This email is already registered. Please use a different email or contact support.'}), 400
                return jsonify({'error': str(ve)}), 400
            except Exception as e:
                print(f"CSV registration error: {e}")
                return jsonify({'error': f'Registration failed: {str(e)}'}), 500
        
        # Use MySQL
        cursor = conn.cursor(dictionary=True)
        
        try:
            # Parse team members from JSON
            import json
            team_members = json.loads(data.get('teamMembers', '[]'))
            
            # Extract lead's GitHub (member 1)
            lead_github = ''
            if len(team_members) > 0:
                lead_github = team_members[0].get('github', '')
            
            # Extract member data for members 2-4 (member 1 is the lead)
            member_data = {}
            for i in range(2, 5):  # Members 2, 3, 4
                member_idx = i - 1  # Array index (1, 2, 3)
                if member_idx < len(team_members):
                    member = team_members[member_idx]
                    member_data[f'member{i}_name'] = member.get('name', '')
                    member_data[f'member{i}_email'] = member.get('email', '')
                    member_data[f'member{i}_phone'] = member.get('contact', '')
                    member_data[f'member{i}_github'] = member.get('github', '')
                else:
                    member_data[f'member{i}_name'] = None
                    member_data[f'member{i}_email'] = None
                    member_data[f'member{i}_phone'] = None
                    member_data[f'member{i}_github'] = None
            
            # Insert registration
            cursor.execute('''
                INSERT INTO registrations (
                    team_name, lead_name, lead_email, lead_github, contact_phone, university, team_size,
                    member2_name, member2_email, member2_phone, member2_github,
                    member3_name, member3_email, member3_phone, member3_github,
                    member4_name, member4_email, member4_phone, member4_github,
                    category, idea_abstract, prototype_link,
                    payment_amount, payment_status
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (
                data.get('teamName'),
                data.get('leadName'),
                data.get('leadEmail'),
                lead_github,
                data.get('leadPhone'),
                data.get('universityName'),
                data.get('teamSize', 2),
                member_data['member2_name'], member_data['member2_email'], member_data['member2_phone'], member_data['member2_github'],
                member_data['member3_name'], member_data['member3_email'], member_data['member3_phone'], member_data['member3_github'],
                member_data['member4_name'], member_data['member4_email'], member_data['member4_phone'], member_data['member4_github'],
                data.get('category', 'student'),
                data.get('abstract', ''),
                '',
                data.get('paymentAmount', 0),
                'pending'
            ))
            
            conn.commit()
            registration_id = cursor.lastrowid
            
            cursor.close()
            conn.close()
            
            # Send registration confirmation email to lead
            try:
                team_name = data.get('teamName', 'Team')
                lead_email = data.get('leadEmail')
                exam_link = ""  # Will be sent manually later
                
                if lead_email:
                    email_service.send_registration_confirmation(
                        recipient_email=lead_email,
                        team_name=team_name,
                        exam_link=exam_link
                    )
                    print(f"✅ Registration confirmation email sent to {lead_email}")
            except Exception as email_error:
                print(f"⚠️  Email sending failed (non-critical): {email_error}")
                # Don't fail registration if email fails
            
            return jsonify({
                'success': True,
                'message': 'Registration successful! Please proceed to payment.',
                'registration_id': registration_id,
                'team_name': data.get('teamName'),
                'payment_amount': data.get('paymentAmount', 0),
                'redirect_url': '/payment.html'
            })
            
        except mysql.connector.IntegrityError as e:
            cursor.close()
            conn.close()
            if 'Duplicate entry' in str(e):
                return jsonify({'error': 'This email is already registered'}), 400
            return jsonify({'error': 'Registration failed'}), 500
            
    except Exception as e:
        print(f"Registration error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Registration failed: {str(e)}'}), 500

@app.route('/api/payment-success', methods=['POST'])
def payment_success():
    """Handle UPI payment verification with mandatory screenshot upload"""
    global USE_CSV
    try:
        # Get form data
        registration_id = request.form.get('registration_id')
        transaction_id = request.form.get('transaction_id')
        screenshot = request.files.get('screenshot')
        
        # Validate required fields
        if not registration_id or not transaction_id:
            return jsonify({'error': 'Registration ID and Transaction ID are required'}), 400
        
        # Screenshot is now MANDATORY
        if not screenshot or not screenshot.filename:
            return jsonify({'error': 'Payment screenshot is required for verification'}), 400
        
        # Validate file type
        if not allowed_file(screenshot.filename):
            return jsonify({'error': 'Invalid file type. Only JPEG, PNG, and PDF are allowed.'}), 400
        
        # Save screenshot with secure filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        file_ext = screenshot.filename.rsplit('.', 1)[1].lower()
        screenshot_filename = secure_filename(f"payment_{registration_id}_{transaction_id}_{timestamp}.{file_ext}")
        screenshot_path = os.path.join(app.config['UPLOAD_FOLDER'], screenshot_filename)
        screenshot.save(screenshot_path)
        
        # Get registration details - try MySQL first, fallback to CSV
        conn = get_db_connection()
        registration = None
        expected_amount = 0
        
        if conn is None or USE_CSV:
            # Use CSV storage
            print("📁 Using CSV storage for payment verification")
            registration = csv_storage.get_registration(registration_id)
            if not registration:
                return jsonify({'error': 'Invalid registration ID'}), 400
            expected_amount = int(registration.get('payment_amount', 0))
            
            # Save payment to CSV
            try:
                csv_storage.save_payment({
                    'registration_id': registration_id,
                    'transaction_id': transaction_id,
                    'amount': expected_amount,
                    'screenshot_path': screenshot_filename,
                    'verification_status': 'pending_review',
                    'verified_by': 'Pending',
                    'notes': 'Awaiting manual verification'
                })
                csv_storage.update_payment_status(registration_id, 'pending_review')
            except ValueError as ve:
                if 'already exists' in str(ve):
                    return jsonify({
                        'error': 'This transaction ID has already been used. Please check your payment history or contact support.',
                        'duplicate': True
                    }), 400
                raise
        else:
            # Use MySQL
            cursor = conn.cursor(dictionary=True)
            
            # Check if transaction ID already exists
            cursor.execute('SELECT id FROM registrations WHERE payment_id = %s', (transaction_id,))
            existing = cursor.fetchone()
            if existing:
                cursor.close()
                conn.close()
                return jsonify({
                    'error': 'This transaction ID has already been used. Please check your payment history or contact support.',
                    'duplicate': True
                }), 400
            
            cursor.execute('SELECT * FROM registrations WHERE id = %s', (registration_id,))
            registration = cursor.fetchone()
            
            if not registration:
                cursor.close()
                conn.close()
                return jsonify({'error': 'Invalid registration ID'}), 400
            
            expected_amount = int(registration['payment_amount'])
            
            # Update payment status with screenshot path
            cursor.execute('''
                UPDATE registrations 
                SET payment_status = %s,
                    payment_id = %s,
                    payment_date = %s,
                    payment_screenshot = %s
                WHERE id = %s
            ''', ('pending_review', transaction_id, datetime.now(), screenshot_filename, registration_id))
            conn.commit()
            
            # Get team details for email
            team_name = registration['team_name']
            lead_email = registration['lead_email']
            
            cursor.close()
            conn.close()
        
        # Send payment submission confirmation email
        try:
            if lead_email:
                email_service.send_payment_pending_email(
                    recipient_email=lead_email,
                    team_name=team_name,
                    transaction_id=transaction_id,
                    amount=expected_amount
                )
                print(f"✅ Payment pending verification email sent to {lead_email}")
        except Exception as email_error:
            print(f"⚠️  Email sending failed (non-critical): {email_error}")
            # Don't fail payment submission if email fails
        
        # Determine if screenshot was uploaded
        has_screenshot = screenshot_filename is not None
        
        return jsonify({
            'status': 'success',
            'message': 'Payment details submitted successfully! Your payment will be verified within 1-5 minutes.' if has_screenshot else 'Payment details submitted without screenshot. Manual verification required.',
            'verification_status': 'pending_review',
            'redirect_url': '/thank-you?payment=pending',
            'has_screenshot': has_screenshot,
            'manual_verification_required': not has_screenshot
        })
        
    except Exception as e:
        print(f"Payment processing error: {e}")
        return jsonify({'error': f'Payment processing failed: {str(e)}'}), 500

@app.route('/api/payment-screenshot/<path:filename>')
def serve_screenshot(filename):
    """Serve payment screenshot files"""
    try:
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    except Exception as e:
        return jsonify({'error': 'Screenshot not found'}), 404

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get registration statistics for payment page"""
    global USE_CSV
    try:
        conn = get_db_connection()
        
        if conn is None or USE_CSV:
            # Use CSV storage
            stats = csv_storage.get_stats()
            return jsonify(stats)
        
        # Use MySQL
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('SELECT COUNT(*) as count FROM registrations')
        result = cursor.fetchone()
        total_registrations = result['count'] if result else 0
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'total_registrations': total_registrations,
            'total_participants': total_registrations * 2  # Approximate
        })
    except Exception as e:
        print(f"Stats error: {e}")
        return jsonify({'total_registrations': 0, 'total_participants': 0})

@app.route('/api/admin/registrations', methods=['GET'])
def get_registrations():
    """Get all registrations for admin panel"""
    global USE_CSV
    try:
        conn = get_db_connection()
        
        if conn is None or USE_CSV:
            # Use CSV storage
            registrations = csv_storage.get_all_registrations()
            return jsonify({'registrations': registrations})
        
        # Use MySQL
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('''
            SELECT id, team_name, lead_name, lead_email, team_size, 
                   payment_status, payment_amount, payment_date, payment_screenshot,
                   payment_id, registration_date, contact_phone, category, university,
                   idea_abstract, prototype_link, decline_reason, manual_override,
                   member2_name, member2_email, member2_phone, member2_github,
                   member3_name, member3_email, member3_phone, member3_github,
                   member4_name, member4_email, member4_phone, member4_github
            FROM registrations 
            ORDER BY id ASC
        ''')
        registrations = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        # Convert datetime objects to strings
        for reg in registrations:
            if reg['payment_date']:
                reg['payment_date'] = reg['payment_date'].strftime('%Y-%m-%d %H:%M:%S')
            if reg['registration_date']:
                reg['registration_date'] = reg['registration_date'].strftime('%Y-%m-%d %H:%M:%S')
        
        return jsonify({'registrations': registrations})
        
    except Exception as e:
        print(f"Admin registrations error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/registration/<int:reg_id>', methods=['GET'])
def get_registration_details(reg_id):
    """Get detailed information about a specific registration"""
    global USE_CSV
    try:
        conn = get_db_connection()
        
        if conn is None or USE_CSV:
            # Use CSV storage
            registration = csv_storage.get_registration(str(reg_id))
            if not registration:
                return jsonify({'error': 'Registration not found'}), 404
            return jsonify(registration)
        
        # Use MySQL
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('SELECT * FROM registrations WHERE id = %s', (reg_id,))
        registration = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if not registration:
            return jsonify({'error': 'Registration not found'}), 404
        
        # Convert datetime objects to strings
        if registration['payment_date']:
            registration['payment_date'] = registration['payment_date'].strftime('%Y-%m-%d %H:%M:%S')
        if registration['registration_date']:
            registration['registration_date'] = registration['registration_date'].strftime('%Y-%m-%d %H:%M:%S')
        
        return jsonify({'registration': registration})
        
    except Exception as e:
        print(f"Registration details error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/storage-mode', methods=['GET'])
def get_storage_mode():
    """Get current storage mode (MySQL or CSV)"""
    global USE_CSV
    return jsonify({
        'mode': 'csv' if USE_CSV else 'mysql',
        'description': 'CSV Fallback Mode' if USE_CSV else 'MySQL Database'
    })

@app.route('/api/admin/dashboard-stats', methods=['GET'])
def get_dashboard_stats():
    """Get comprehensive dashboard statistics"""
    global USE_CSV
    try:
        conn = get_db_connection()
        
        if conn is None or USE_CSV:
            # Use CSV storage
            stats = csv_storage.get_stats()
            total_reg = stats.get('total_registrations', 0)
            paid_reg = stats.get('verified_payments', 0)
            pending_reg = total_reg - paid_reg
            total_rev = stats.get('total_revenue', 0)
            
            return jsonify({
                'total_registrations': total_reg,
                'paid_registrations': paid_reg,
                'pending_payments': pending_reg,
                'total_revenue': total_rev
            })
        
        # Use MySQL
        cursor = conn.cursor(dictionary=True)
        
        # Total registrations
        cursor.execute('SELECT COUNT(*) as count FROM registrations')
        total_reg = cursor.fetchone()['count']
        
        # Paid registrations
        cursor.execute("SELECT COUNT(*) as count FROM registrations WHERE payment_status = 'completed'")
        paid_reg = cursor.fetchone()['count']
        
        # Pending payments (excluding completed and failed)
        cursor.execute("SELECT COUNT(*) as count FROM registrations WHERE payment_status IN ('pending', 'pending_review')")
        pending_reg = cursor.fetchone()['count']
        
        # Total revenue
        cursor.execute("SELECT SUM(payment_amount) as total FROM registrations WHERE payment_status = 'completed'")
        revenue_result = cursor.fetchone()
        total_revenue = float(revenue_result['total'] or 0)
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'total_registrations': total_reg,
            'paid_registrations': paid_reg,
            'pending_payments': pending_reg,
            'total_revenue': total_revenue
        })
        
    except Exception as e:
        print(f"Dashboard stats error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/approve-payment/<int:reg_id>', methods=['POST'])
def approve_payment(reg_id):
    """Manually approve a pending payment"""
    global USE_CSV
    try:
        # Create backup before critical operation
        if backup_system:
            backup_system.create_quick_backup('auto')
        
        conn = get_db_connection()
        
        if conn is None or USE_CSV:
            # Use CSV storage
            success = csv_storage.update_payment_status(str(reg_id), 'completed')
            if success:
                return jsonify({'success': True, 'message': 'Payment approved successfully'})
            else:
                return jsonify({'error': 'Failed to approve payment'}), 500
        
        # Use MySQL
        cursor = conn.cursor(dictionary=True)
        
        # Get registration details before update
        cursor.execute('SELECT team_name, lead_email FROM registrations WHERE id = %s', (reg_id,))
        registration = cursor.fetchone()
        
        if not registration:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Registration not found'}), 404
        
        # Update payment status
        cursor.execute('''
            UPDATE registrations 
            SET payment_status = %s, manual_override = TRUE, payment_date = %s
            WHERE id = %s
        ''', ('completed', datetime.now(), reg_id))
        conn.commit()
        
        cursor.close()
        conn.close()
        
        # Send payment approval confirmation email
        try:
            team_name = registration['team_name']
            lead_email = registration['lead_email']
            
            if lead_email:
                email_service.send_payment_approval_email(
                    recipient_email=lead_email,
                    team_name=team_name
                )
                print(f"✅ Payment approval email sent to {lead_email}")
        except Exception as email_error:
            print(f"⚠️  Email sending failed (non-critical): {email_error}")
            # Don't fail approval if email fails
        
        return jsonify({'success': True, 'message': 'Payment approved successfully'})
        
    except Exception as e:
        print(f"Approve payment error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/decline-payment/<int:reg_id>', methods=['POST'])
def decline_payment(reg_id):
    """Decline a pending payment"""
    global USE_CSV
    try:
        # Create backup before critical operation
        if backup_system:
            backup_system.create_quick_backup('auto')
        
        data = request.get_json() or {}
        reason = data.get('reason', 'Payment declined by admin')
        
        conn = get_db_connection()
        
        if conn is None or USE_CSV:
            # Use CSV storage
            success = csv_storage.update_payment_status(str(reg_id), 'failed')
            if success:
                return jsonify({'success': True, 'message': 'Payment declined successfully'})
            else:
                return jsonify({'error': 'Failed to decline payment'}), 500
        
        # Use MySQL
        cursor = conn.cursor(dictionary=True)
        
        # Get registration details before update
        cursor.execute('SELECT * FROM registrations WHERE id = %s', (reg_id,))
        registration = cursor.fetchone()
        
        if not registration:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Registration not found'}), 404
        
        # Update payment status to failed and store decline reason
        cursor.execute('''
            UPDATE registrations 
            SET payment_status = %s, manual_override = TRUE, decline_reason = %s
            WHERE id = %s
        ''', ('failed', reason, reg_id))
        conn.commit()
        
        cursor.close()
        conn.close()
        
        # Send decline email notification
        try:
            email_service = get_email_service()
            email_service.send_payment_decline_email(
                registration['lead_email'],
                registration['team_name'],
                reason
            )
            print(f"✅ Payment decline email sent to {registration['lead_email']}")
        except Exception as email_error:
            print(f"⚠️ Failed to send decline email: {email_error}")
        
        return jsonify({
            'success': True, 
            'message': f'Payment declined: {reason}'
        })
        
    except Exception as e:
        print(f"Decline payment error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/reset-registration/<int:reg_id>', methods=['POST'])
def reset_registration(reg_id):
    """Reset a team's registration data so they can re-register"""
    global USE_CSV
    try:
        # Create backup before critical operation
        if backup_system:
            backup_system.create_quick_backup('auto')
        
        conn = get_db_connection()
        
        if conn is None or USE_CSV:
            # Use CSV storage
            success = csv_storage.delete_registration(str(reg_id))
            if success:
                return jsonify({'success': True, 'message': 'Registration reset successfully. Team can now re-register.'})
            else:
                return jsonify({'error': 'Failed to reset registration'}), 500
        
        # Use MySQL
        cursor = conn.cursor(dictionary=True)
        
        # Get registration details before deletion
        cursor.execute('SELECT team_name, lead_email FROM registrations WHERE id = %s', (reg_id,))
        registration = cursor.fetchone()
        
        if not registration:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Registration not found'}), 404
        
        team_name = registration['team_name']
        lead_email = registration['lead_email']
        
        # Delete the registration
        cursor.execute('DELETE FROM registrations WHERE id = %s', (reg_id,))
        conn.commit()
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': f'Registration for team "{team_name}" has been reset. They can now re-register with {lead_email}.'
        })
        
    except Exception as e:
        print(f"Reset registration error: {e}")
        return jsonify({'error': str(e)}), 500

# ============================================
# RUN SERVER
# ============================================

if __name__ == '__main__':
    # Create uploads directory
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Test database connection on startup
    print("\n" + "="*60)
    print("🚀 IKIGAI Hackathon Platform Started")
    print("="*60)
    
    # Check database connection
    try:
        conn = get_db_connection()
        if conn and not USE_CSV:
            print("✅ MySQL Database: Connected")
            conn.close()
        else:
            print("⚠️  MySQL Database: Not available")
            print("📁 Storage Mode: CSV Files (data/)")
            USE_CSV = True
    except:
        print("⚠️  MySQL Database: Connection failed")
        print("📁 Storage Mode: CSV Files (data/)")
        USE_CSV = True
    
    print("\n📋 Workflow:")
    print("  1. Register → http://localhost:5000/")
    print("  2. Payment → http://localhost:5000/payment")
    print("  3. Auto-verification (OCR)")
    print("  4. Thank You → http://localhost:5000/thank-you")
    print("\n👨‍💼 Admin Panel → http://localhost:5000/admin")
    print("\n" + "="*60 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
