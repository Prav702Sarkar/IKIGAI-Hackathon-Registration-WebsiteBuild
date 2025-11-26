"""
Scheduled Backup Service - Runs automatic backups at regular intervals
Can be run as a background service or scheduled task
"""

import schedule
import time
from auto_backup import AutoBackup
from datetime import datetime
import sys


def run_scheduled_backup():
    """Run a scheduled backup"""
    print(f"\n⏰ [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Running scheduled backup...")
    
    backup_system = AutoBackup()
    success, filepath = backup_system.create_quick_backup('auto')
    
    if success:
        print(f"✅ Scheduled backup completed: {filepath}")
        # Cleanup old backups (keep last 7 days)
        backup_system.cleanup_old_backups(days=7)
    else:
        print("❌ Scheduled backup failed!")


def start_backup_scheduler(interval_hours=24):
    """Start the backup scheduler"""
    print("="*70)
    print("🤖 AUTOMATED BACKUP SCHEDULER")
    print("="*70)
    print(f"\n⏰ Backup interval: Every {interval_hours} hour(s)")
    print(f"📁 Backup location: backups/auto/")
    print(f"🔄 Old backups cleanup: 7 days retention")
    print("\n💡 Press Ctrl+C to stop the scheduler")
    print("="*70)
    
    # Run immediate backup on start
    print("\n🚀 Running initial backup...")
    run_scheduled_backup()
    
    # Schedule regular backups
    schedule.every(interval_hours).hours.do(run_scheduled_backup)
    
    print(f"\n✅ Scheduler started! Next backup in {interval_hours} hour(s)...")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    except KeyboardInterrupt:
        print("\n\n❌ Scheduler stopped by user.")
        sys.exit(0)


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Automated Database Backup Scheduler')
    parser.add_argument('--interval', type=int, default=24, help='Backup interval in hours (default: 24)')
    parser.add_argument('--once', action='store_true', help='Run backup once and exit')
    
    args = parser.parse_args()
    
    if args.once:
        print("🔄 Running one-time backup...")
        run_scheduled_backup()
    else:
        start_backup_scheduler(args.interval)
