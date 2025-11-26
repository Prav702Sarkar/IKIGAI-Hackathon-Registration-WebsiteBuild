"""
Automated Database Backup System with Recovery Support
- Creates automatic backups before critical operations
- Supports instant recovery from SQL and JSON backups
- Runs scheduled backups daily
"""

import mysql.connector
from mysql.connector import Error
import os
import json
import shutil
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# MySQL Configuration
MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))
MYSQL_USER = os.getenv('MYSQL_USER', 'root')
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '1234')
DATABASE_NAME = os.getenv('MYSQL_DATABASE', 'ikigai_hackathon')

# Backup directory
BACKUP_DIR = os.path.join(os.path.dirname(__file__), 'backups')
AUTO_BACKUP_DIR = os.path.join(BACKUP_DIR, 'auto')


class AutoBackup:
    """Automated backup and recovery system"""
    
    def __init__(self):
        self.ensure_backup_directories()
    
    def ensure_backup_directories(self):
        """Create backup directories if they don't exist"""
        os.makedirs(BACKUP_DIR, exist_ok=True)
        os.makedirs(AUTO_BACKUP_DIR, exist_ok=True)
    
    def create_quick_backup(self, backup_type='manual'):
        """
        Create a quick backup of all registrations data
        Returns: (success, backup_file_path)
        """
        try:
            connection = mysql.connector.connect(
                host=MYSQL_HOST,
                port=MYSQL_PORT,
                user=MYSQL_USER,
                password=MYSQL_PASSWORD,
                database=DATABASE_NAME
            )
            
            if connection.is_connected():
                cursor = connection.cursor(dictionary=True)
                
                # Get all registrations
                cursor.execute("SELECT * FROM registrations ORDER BY id")
                registrations = cursor.fetchall()
                
                # Generate backup filename
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                backup_dir = AUTO_BACKUP_DIR if backup_type == 'auto' else BACKUP_DIR
                backup_file = os.path.join(backup_dir, f'registrations_{backup_type}_{timestamp}.json')
                
                # Convert datetime objects to strings
                for reg in registrations:
                    for key, value in reg.items():
                        if isinstance(value, datetime):
                            reg[key] = value.isoformat()
                        elif isinstance(value, bytes):
                            reg[key] = value.decode('utf-8')
                        elif hasattr(value, '__float__'):  # Handle Decimal
                            reg[key] = float(value)
                
                # Create backup metadata
                backup_data = {
                    'backup_info': {
                        'timestamp': timestamp,
                        'backup_type': backup_type,
                        'database': DATABASE_NAME,
                        'total_records': len(registrations),
                        'created_at': datetime.now().isoformat()
                    },
                    'registrations': registrations
                }
                
                # Save to JSON file
                with open(backup_file, 'w', encoding='utf-8') as f:
                    json.dump(backup_data, f, indent=2, ensure_ascii=False)
                
                cursor.close()
                connection.close()
                
                file_size = os.path.getsize(backup_file) / 1024
                print(f"✅ Backup created: {os.path.basename(backup_file)} ({file_size:.2f} KB, {len(registrations)} records)")
                
                return True, backup_file
        
        except Exception as e:
            print(f"❌ Backup failed: {e}")
            return False, None
    
    def restore_from_backup(self, backup_file):
        """
        Restore data from a JSON backup file
        Returns: (success, restored_count)
        """
        try:
            # Validate backup file exists
            if not os.path.exists(backup_file):
                print(f"❌ Backup file not found: {backup_file}")
                return False, 0
            
            # Read backup file
            with open(backup_file, 'r', encoding='utf-8') as f:
                backup_data = json.load(f)
            
            registrations = backup_data.get('registrations', [])
            backup_info = backup_data.get('backup_info', {})
            
            print("="*70)
            print("🔄 RESTORING FROM BACKUP")
            print("="*70)
            print(f"📁 Backup file: {os.path.basename(backup_file)}")
            print(f"📅 Created: {backup_info.get('created_at', 'Unknown')}")
            print(f"📊 Records: {len(registrations)}")
            print("="*70)
            
            if not registrations:
                print("⚠️  No data to restore!")
                return False, 0
            
            # Connect to database
            connection = mysql.connector.connect(
                host=MYSQL_HOST,
                port=MYSQL_PORT,
                user=MYSQL_USER,
                password=MYSQL_PASSWORD,
                database=DATABASE_NAME
            )
            
            if connection.is_connected():
                cursor = connection.cursor()
                
                # Check if table exists
                cursor.execute("SHOW TABLES LIKE 'registrations'")
                if not cursor.fetchone():
                    print("⚠️  'registrations' table does not exist!")
                    print("🔧 Creating table structure...")
                    self.recreate_registrations_table(cursor)
                
                # Clear existing data (optional - ask user)
                print("\n⚠️  Current table will be cleared before restoration!")
                response = input("Continue? (yes/no): ").strip().lower()
                
                if response != 'yes':
                    print("❌ Restoration cancelled.")
                    cursor.close()
                    connection.close()
                    return False, 0
                
                # Disable foreign key checks
                cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
                
                # Truncate table
                cursor.execute("TRUNCATE TABLE registrations")
                print("🗑️  Cleared existing data")
                
                # Restore data
                restored_count = 0
                for reg in registrations:
                    try:
                        columns = list(reg.keys())
                        values = list(reg.values())
                        
                        # Convert ISO datetime strings back to datetime
                        for i, (col, val) in enumerate(zip(columns, values)):
                            if col in ['payment_date', 'registration_date'] and isinstance(val, str):
                                try:
                                    values[i] = datetime.fromisoformat(val)
                                except:
                                    values[i] = None
                        
                        placeholders = ', '.join(['%s'] * len(columns))
                        column_names = ', '.join(columns)
                        
                        query = f"INSERT INTO registrations ({column_names}) VALUES ({placeholders})"
                        cursor.execute(query, values)
                        restored_count += 1
                    
                    except Exception as e:
                        print(f"⚠️  Failed to restore record {reg.get('id', '?')}: {e}")
                
                # Re-enable foreign key checks
                cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
                
                connection.commit()
                cursor.close()
                connection.close()
                
                print(f"\n✅ Restored {restored_count} of {len(registrations)} records")
                print("="*70)
                
                return True, restored_count
        
        except Exception as e:
            print(f"❌ Restore failed: {e}")
            return False, 0
    
    def recreate_registrations_table(self, cursor):
        """Recreate the registrations table with complete schema"""
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS registrations (
                id INT AUTO_INCREMENT PRIMARY KEY,
                team_name VARCHAR(255) NOT NULL,
                lead_name VARCHAR(255) NOT NULL,
                lead_email VARCHAR(255) NOT NULL UNIQUE,
                team_size INT NOT NULL DEFAULT 2,
                team_members TEXT,
                contact_phone VARCHAR(20),
                university VARCHAR(255),
                category VARCHAR(50) DEFAULT 'student',
                idea_abstract TEXT,
                prototype_link VARCHAR(500),
                payment_amount DECIMAL(10, 2) DEFAULT 0.00,
                payment_status VARCHAR(50) DEFAULT 'pending',
                payment_id VARCHAR(255),
                payment_date DATETIME,
                payment_screenshot VARCHAR(500),
                manual_override BOOLEAN DEFAULT FALSE,
                exam_link_token VARCHAR(255),
                decline_reason TEXT,
                registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_email (lead_email),
                INDEX idx_payment_status (payment_status),
                INDEX idx_registration_date (registration_date),
                INDEX idx_university (university)
            ) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''')
        print("✅ Table structure created")
    
    def list_available_backups(self):
        """List all available backup files"""
        backups = []
        
        for root, dirs, files in os.walk(BACKUP_DIR):
            for file in files:
                if file.endswith('.json') and 'registrations' in file:
                    filepath = os.path.join(root, file)
                    size = os.path.getsize(filepath) / 1024
                    mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
                    
                    # Try to read record count
                    try:
                        with open(filepath, 'r') as f:
                            data = json.load(f)
                            record_count = len(data.get('registrations', []))
                    except:
                        record_count = '?'
                    
                    backups.append({
                        'file': file,
                        'path': filepath,
                        'size': size,
                        'modified': mtime,
                        'records': record_count
                    })
        
        # Sort by modification time (newest first)
        backups.sort(key=lambda x: x['modified'], reverse=True)
        
        return backups
    
    def cleanup_old_backups(self, days=7):
        """Delete backups older than specified days"""
        cutoff_date = datetime.now() - timedelta(days=days)
        deleted_count = 0
        
        for root, dirs, files in os.walk(AUTO_BACKUP_DIR):
            for file in files:
                filepath = os.path.join(root, file)
                mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
                
                if mtime < cutoff_date:
                    try:
                        os.remove(filepath)
                        deleted_count += 1
                        print(f"🗑️  Deleted old backup: {file}")
                    except Exception as e:
                        print(f"⚠️  Could not delete {file}: {e}")
        
        if deleted_count > 0:
            print(f"✅ Cleaned up {deleted_count} old backup(s)")
        
        return deleted_count


def interactive_restore():
    """Interactive backup restoration"""
    backup_system = AutoBackup()
    
    print("="*70)
    print("🔄 INTERACTIVE BACKUP RESTORATION")
    print("="*70)
    
    backups = backup_system.list_available_backups()
    
    if not backups:
        print("\n❌ No backups found!")
        print("💡 Create a backup first: python auto_backup.py --backup")
        return
    
    print(f"\n📚 Found {len(backups)} backup(s):\n")
    
    for i, backup in enumerate(backups, 1):
        print(f"{i}. {backup['file']}")
        print(f"   📅 {backup['modified'].strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   📊 {backup['records']} records, {backup['size']:.2f} KB")
        print()
    
    try:
        choice = input("Select backup number to restore (or 'q' to quit): ").strip()
        
        if choice.lower() == 'q':
            print("❌ Restoration cancelled.")
            return
        
        index = int(choice) - 1
        if 0 <= index < len(backups):
            selected_backup = backups[index]
            print(f"\n✅ Selected: {selected_backup['file']}")
            
            success, count = backup_system.restore_from_backup(selected_backup['path'])
            
            if success:
                print(f"\n🎉 Successfully restored {count} registration(s)!")
            else:
                print("\n❌ Restoration failed!")
        else:
            print("❌ Invalid selection!")
    
    except ValueError:
        print("❌ Invalid input!")
    except KeyboardInterrupt:
        print("\n❌ Restoration cancelled.")


if __name__ == '__main__':
    import sys
    
    backup_system = AutoBackup()
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == '--backup' or command == '-b':
            print("💾 Creating manual backup...")
            success, filepath = backup_system.create_quick_backup('manual')
            if success:
                print(f"✅ Backup saved: {filepath}")
            else:
                print("❌ Backup failed!")
        
        elif command == '--auto' or command == '-a':
            print("🤖 Creating automatic backup...")
            success, filepath = backup_system.create_quick_backup('auto')
            if success:
                print(f"✅ Auto-backup saved: {filepath}")
                # Cleanup old backups
                backup_system.cleanup_old_backups(days=7)
            else:
                print("❌ Auto-backup failed!")
        
        elif command == '--restore' or command == '-r':
            interactive_restore()
        
        elif command == '--list' or command == '-l':
            backups = backup_system.list_available_backups()
            print(f"\n📚 Available backups ({len(backups)}):\n")
            for backup in backups:
                print(f"• {backup['file']}")
                print(f"  📅 {backup['modified'].strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"  📊 {backup['records']} records, {backup['size']:.2f} KB\n")
        
        elif command == '--cleanup':
            days = int(sys.argv[2]) if len(sys.argv) > 2 else 7
            print(f"🗑️  Cleaning up backups older than {days} days...")
            count = backup_system.cleanup_old_backups(days)
            print(f"✅ Deleted {count} old backup(s)")
        
        else:
            print("❌ Unknown command!")
            print("\nUsage:")
            print("  python auto_backup.py --backup    Create manual backup")
            print("  python auto_backup.py --auto      Create auto backup")
            print("  python auto_backup.py --restore   Restore from backup")
            print("  python auto_backup.py --list      List all backups")
            print("  python auto_backup.py --cleanup   Delete old backups")
    else:
        print("\n💾 AUTOMATED BACKUP SYSTEM")
        print("="*70)
        print("\nCommands:")
        print("  --backup, -b     Create manual backup")
        print("  --auto, -a       Create automatic backup + cleanup")
        print("  --restore, -r    Restore from backup (interactive)")
        print("  --list, -l       List all available backups")
        print("  --cleanup [days] Delete backups older than N days (default: 7)")
        print("\nExamples:")
        print("  python auto_backup.py --backup")
        print("  python auto_backup.py --restore")
        print("  python auto_backup.py --cleanup 30")
        print("="*70)
