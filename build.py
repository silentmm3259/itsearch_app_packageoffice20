import os
import shutil
import sys
import subprocess
from pathlib import Path

def install_requirements():
    """Install required packages"""
    print("Installing required packages...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

def clean_build():
    """Clean up build directories"""
    print("Cleaning up previous builds...")
    build_dirs = ["build", "dist", "__pycache__"]
    for dir_name in build_dirs:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name, ignore_errors=True)

def copy_assets():
    """Copy required assets to the build directory"""
    print("Copying assets...")
    assets = ["db", "photos", "LOG", "*.ttf", "*.md"]
    
    # Create necessary directories in dist
    os.makedirs("dist/itsearch", exist_ok=True)
    os.makedirs("dist/itsearch/LOG", exist_ok=True)
    
    for asset in assets:
        if os.path.isdir(asset):
            # Skip LOG directory as we'll create it manually
            if asset == "LOG":
                continue
            shutil.copytree(asset, os.path.join("dist", "itsearch", asset), dirs_exist_ok=True)
        else:
            for file in Path(".").glob(asset):
                if file.is_file():
                    shutil.copy2(file, "dist/itsearch")
    
    # Create an empty secure.log file
    with open("dist/itsearch/LOG/secure.log", 'w') as f:
        f.write("")
    with open("dist/itsearch/LOG/error.log", 'w') as f:
        f.write("")

def build_executable():
    """Build the executable using PyInstaller"""
    print("Building executable...")
    pyinstaller_cmd = [
        "pyinstaller",
        "--name=ITSearch",
        "--onefile",
        "--windowed",
        "--icon=icon.ico",  # Make sure to have an icon file
        "--add-data=db;db",
        "--add-data=photos;photos",
        "--add-data=LOG;LOG",
        "--add-data=*.ttf;.",
        "--hidden-import=reportlab",
        "--hidden-import=PIL",
        "--hidden-import=sqlite3",
        "--clean",
        "itsearch.py"
    ]
    
    subprocess.check_call(pyinstaller_cmd)

def main():
    try:
        # Create necessary directories
        os.makedirs("dist/itsearch", exist_ok=True)
        
        # Install requirements
        install_requirements()
        
        # Clean previous builds
        clean_build()
        
        # Build the executable
        build_executable()
        
        # Copy additional files
        copy_assets()
        
        print("\nBuild completed successfully!")
        print("The executable is located in the 'dist' folder.")
        
    except Exception as e:
        print(f"An error occurred: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
