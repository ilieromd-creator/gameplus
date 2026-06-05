import os
import ftplib

FTP_HOST = "159.65.112.236"
FTP_USER = "gameplus1@indungi.pro"
FTP_PASS = "Gameplus2026!"

EXCLUDE_DIRS = {'.git', '.venv', '__pycache__', '.pytest_cache', 'instance', 'node_modules'}
EXCLUDE_FILES = {'.env', 'ftp_upload.py', 'db_location.txt'}

def ftp_mkdirs(ftp, path):
    """Create directory structure on FTP server."""
    if path == '.' or path == '':
        return
    
    parts = path.split('/')
    current = ""
    for part in parts:
        if not part:
            continue
        if current:
            current = f"{current}/{part}"
        else:
            current = part
            
        try:
            ftp.mkd(current)
            print(f"Created directory: {current}")
        except ftplib.error_perm as e:
            # 550 means directory already exists
            if not str(e).startswith('550'):
                print(f"Failed to create {current}: {e}")

def upload_directory():
    print("Connecting to FTP...")
    try:
        ftp = ftplib.FTP(FTP_HOST, FTP_USER, FTP_PASS)
        print("Logged in successfully.")
    except Exception as e:
        print(f"Failed to connect: {e}")
        return

    local_base = os.getcwd()

    for root, dirs, files in os.walk(local_base):
        # Modify dirs in-place to skip excluded directories
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        
        # Calculate relative path
        rel_path = os.path.relpath(root, local_base)
        if rel_path == '.':
            rel_path = ''
            
        rel_path_ftp = rel_path.replace('\\', '/')
        
        # Create directories on FTP
        if rel_path_ftp:
            ftp_mkdirs(ftp, rel_path_ftp)
            
        # Upload files
        for file in files:
            if file in EXCLUDE_FILES or file.endswith('.pyc'):
                continue
                
            local_file_path = os.path.join(root, file)
            ftp_file_path = f"{rel_path_ftp}/{file}" if rel_path_ftp else file
            
            print(f"Uploading {ftp_file_path}...")
            try:
                with open(local_file_path, 'rb') as f:
                    ftp.storbinary(f'STOR {ftp_file_path}', f)
            except Exception as e:
                print(f"Error uploading {file}: {e}")

    ftp.quit()
    print("Upload complete!")

if __name__ == "__main__":
    upload_directory()
