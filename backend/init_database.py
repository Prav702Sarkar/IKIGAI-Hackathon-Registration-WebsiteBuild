"""
Auto-initialization module for IKIGAI Hackathon database
This module ensures database and tables exist before any operation
"""

import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

load_dotenv()

# MySQL Configuration
MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))
MYSQL_USER = os.getenv('MYSQL_USER', 'root')
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '1234')
DATABASE_NAME = os.getenv('MYSQL_DATABASE', 'ikigai_hackathon')

def ensure_database_exists():
    """
    Ensures the database exists. Creates it if missing.
    Returns True if database is ready, False otherwise.
    """
    try:
        # Connect without specifying database
        connection = mysql.connector.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Check if database exists
            cursor.execute("SHOW DATABASES")
            databases = [db[0] for db in cursor.fetchall()]
            
            if DATABASE_NAME not in databases:
                print(f"⚠️  Database '{DATABASE_NAME}' not found. Creating...")
                cursor.execute(f"CREATE DATABASE {DATABASE_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
                print(f"✅ Database '{DATABASE_NAME}' created successfully!")
            
            cursor.close()
            connection.close()
            return True
            
    except Error as e:
        print(f"❌ Error ensuring database exists: {e}")
        return False

def ensure_registrations_table_exists():
    """
    Ensures the registrations table exists with correct schema.
    Creates it if missing.
    Returns True if table is ready, False otherwise.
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
            cursor = connection.cursor()
            
            # Check if table exists
            cursor.execute("SHOW TABLES LIKE 'registrations'")
            table_exists = cursor.fetchone() is not None
            
            if not table_exists:
                print(f"⚠️  Table 'registrations' not found. Creating...")
                
                # Create registrations table with exact schema
                cursor.execute('''
                    CREATE TABLE registrations (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        team_name VARCHAR(255) NOT NULL,
                        lead_name VARCHAR(255) NOT NULL,
                        lead_email VARCHAR(255) NOT NULL UNIQUE,
                        lead_github VARCHAR(500),
                        team_size INT NOT NULL DEFAULT 2,
                        member2_name VARCHAR(255),
                        member2_email VARCHAR(255),
                        member2_phone VARCHAR(20),
                        member2_github VARCHAR(500),
                        member3_name VARCHAR(255),
                        member3_email VARCHAR(255),
                        member3_phone VARCHAR(20),
                        member3_github VARCHAR(500),
                        member4_name VARCHAR(255),
                        member4_email VARCHAR(255),
                        member4_phone VARCHAR(20),
                        member4_github VARCHAR(500),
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
                        decline_reason TEXT,
                        registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        INDEX idx_email (lead_email),
                        INDEX idx_payment_status (payment_status),
                        INDEX idx_registration_date (registration_date),
                        INDEX idx_university (university)
                    ) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                ''')
                
                connection.commit()
                print(f"✅ Table 'registrations' created successfully with all 31 columns!")
            else:
                # Table exists - ensure AUTO_INCREMENT starts from correct value
                # This handles the case where table was recreated but sequence wasn't reset
                cursor.execute("SELECT MAX(id) FROM registrations")
                max_id = cursor.fetchone()[0]
                
                if max_id is None:
                    # Table is empty, reset to 1
                    cursor.execute("ALTER TABLE registrations AUTO_INCREMENT = 1")
                    connection.commit()
                    print(f"✅ Table 'registrations' auto-increment reset to 1 (table is empty)")
                else:
                    # Table has data, set next value to max_id + 1
                    next_id = max_id + 1
                    cursor.execute(f"ALTER TABLE registrations AUTO_INCREMENT = {next_id}")
                    connection.commit()
                    print(f"✅ Table 'registrations' auto-increment set to {next_id}")
            
            cursor.close()
            connection.close()
            return True
            
    except Error as e:
        print(f"❌ Error ensuring table exists: {e}")
        return False



def initialize_database():
    """
    Main initialization function.
    Call this before any database operation.
    Returns True if database is ready, False otherwise.
    """
    print("🔄 Checking database status...")
    
    # Step 1: Ensure database exists
    if not ensure_database_exists():
        return False
    
    # Step 2: Ensure registrations table exists
    if not ensure_registrations_table_exists():
        return False
    
    print("✅ Database is ready!")
    return True

if __name__ == '__main__':
    print("="*60)
    print("🔧 Database Auto-Initialization Test")
    print("="*60)
    
    if initialize_database():
        print("\n✅ Database initialization successful!")
    else:
        print("\n❌ Database initialization failed!")
