import subprocess
import sys

def install_requirements():
    """Install required packages for the enhanced file protector"""
    requirements = [
        "reportlab>=3.6.0",
        "pywin32>=227"
    ]
    
    print("Installing required packages for File Protector with Logging...")
    
    for requirement in requirements:
        try:
            print(f"Installing {requirement}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", requirement])
            print(f"✓ {requirement} installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"✗ Failed to install {requirement}: {e}")
            return False
    
    print("\n✓ All dependencies installed successfully!")
    print("You can now run the enhanced file protector with logging capabilities.")
    return True

if __name__ == "__main__":
    install_requirements()
