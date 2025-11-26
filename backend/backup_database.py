"""
Database Backup Script - Creates a complete backup of the ikigai_hackathon database
Run this regularly to protect your data!
"""

import mysql.connector
from mysql.connector import Error
import os
from datetime import datetime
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

def create_backup_directory():
    """Create backups directory if it doesn't exist"""
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)
        print(f"📁 Created backup directory: {BACKUP_DIR}")
    return BACKUP_DIR

def backup_database():
    """Create a backup of the entire database using mysqldump"""
    try:
        backup_dir = create_backup_directory()
        
        # Generate backup filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = os.path.join(backup_dir, f'ikigai_backup_{timestamp}.sql')
        
        print("="*70)
        print("💾 IKIGAI Hackathon - Database Backup")
        print("="*70)
        print(f"\n📊 Database: {DATABASE_NAME}")
        print(f"📁 Backup location: {backup_file}")
        print("\n🔄 Creating backup...")
        
        # Build mysqldump command
        # Note: mysqldump must be in PATH or provide full path
        dump_cmd = (
            f'mysqldump -h {MYSQL_HOST} -P {MYSQL_PORT} '
            f'-u {MYSQL_USER} -p{MYSQL_PASSWORD} '
            f'--databases {DATABASE_NAME} '
            f'--result-file="{backup_file}" '
            f'--single-transaction --routines --triggers'
        )
        
        # Execute mysqldump
        result = os.system(dump_cmd)
        
        if result == 0:
            # Get file size
            file_size = os.path.getsize(backup_file)
            size_kb = file_size / 1024
            
            print(f"\n✅ Backup created successfully!")
            print(f"📦 File size: {size_kb:.2f} KB")
            print(f"📍 Location: {backup_file}")
            
            # Also create a JSON backup of registrations table
            backup_registrations_to_json(backup_dir, timestamp)
            
            print("\n" + "="*70)
            print("✅ Backup operation completed!")
            print("="*70)
            print("\n💡 To restore this backup:")
            print(f'   mysql -h {MYSQL_HOST} -u {MYSQL_USER} -p < "{backup_file}"')
            print("="*70)
            
            return True
        else:
            print(f"\n❌ Backup failed! Return code: {result}")
            print("\n⚠️  Make sure mysqldump is installed and in your PATH")
            print("   Or install MySQL client tools")
            return False
            
    except Exception as e:
        print(f"\n❌ Error during backup: {e}")
        return False

def backup_registrations_to_json(backup_dir, timestamp):
    """Create a JSON backup of registrations data for easy inspection"""
    try:
        import json
        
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
            cursor.execute("SELECT * FROM registrations")
            registrations = cursor.fetchall()
            
            # Convert datetime objects to strings
            for reg in registrations:
                for key, value in reg.items():
                    if isinstance(value, datetime):
                        reg[key] = value.isoformat()
            
            # Save to JSON file
            json_file = os.path.join(backup_dir, f'registrations_{timestamp}.json')
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(registrations, f, indent=2, ensure_ascii=False)
            
            json_size = os.path.getsize(json_file) / 1024
            print(f"📄 JSON backup: {json_file} ({json_size:.2f} KB)")
            print(f"   Contains {len(registrations)} registration(s)")
            
            cursor.close()
            connection.close()
            
    except Exception as e:
        print(f"⚠️  JSON backup failed: {e}")

def list_backups():
    """List all available backups"""
    try:
        if not os.path.exists(BACKUP_DIR):
            print("📁 No backups directory found.")
            return
        
        sql_backups = [f for f in os.listdir(BACKUP_DIR) if f.endswith('.sql')]
        json_backups = [f for f in os.listdir(BACKUP_DIR) if f.endswith('.json')]
        
        print("\n📚 Available Backups:")
        print("="*70)
        
        if sql_backups:
            print("\n💾 SQL Backups:")
            for backup in sorted(sql_backups, reverse=True):
                path = os.path.join(BACKUP_DIR, backup)
                size = os.path.getsize(path) / 1024
                mtime = datetime.fromtimestamp(os.path.getmtime(path))
                print(f"  • {backup:40} {size:8.2f} KB  {mtime.strftime('%Y-%m-%d %H:%M:%S')}")
        
        if json_backups:
            print("\n📄 JSON Backups:")
            for backup in sorted(json_backups, reverse=True):
                path = os.path.join(BACKUP_DIR, backup)
                size = os.path.getsize(path) / 1024
                mtime = datetime.fromtimestamp(os.path.getmtime(path))
                print(f"  • {backup:40} {size:8.2f} KB  {mtime.strftime('%Y-%m-%d %H:%M:%S')}")
        
        print("="*70)
        
    except Exception as e:
        print(f"❌ Error listing backups: {e}")

if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'list':
        list_backups()
    else:
        if backup_database():
            print("\n✅ Backup completed successfully!")
        else:
            print("\n❌ Backup failed!")
            exit(1)
