import os
import shutil
from datetime import datetime

# Source directory
source_dir = os.path.dirname(os.path.abspath(__file__))

# Backup directory
backup_dir = os.path.join(source_dir, 'AUTH')

# Files to backup
auth_files = [
    'new_auth_system.py',
    'test_auth.py',
    'setup_auth.py',
    'AUTH_README.md',
    'requirements.txt'
]

def backup_auth_files():
    # Create backup directory if it doesn't exist
    os.makedirs(backup_dir, exist_ok=True)
    
    # Copy each file
    for file in auth_files:
        source_path = os.path.join(source_dir, file)
        dest_path = os.path.join(backup_dir, file)
        
        if os.path.exists(source_path):
            shutil.copy2(source_path, dest_path)
            print(f"✅ Copied: {file}")
        else:
            print(f"⚠️  File not found: {file}")
    
    # Create a backup info file
    backup_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(os.path.join(backup_dir, 'BACKUP_INFO.txt'), 'w', encoding='utf-8') as f:
        f.write(f"Authentication System Backup\n")
        f.write(f"Backup created at: {backup_time}\n")
        f.write("\nFiles included:\n")
        for file in auth_files:
            f.write(f"- {file}\n")
    
    print("\n✅ Backup completed successfully!")
    print(f"Backup location: {backup_dir}")

if __name__ == "__main__":
    print("Starting authentication system backup...")
    backup_auth_files()
