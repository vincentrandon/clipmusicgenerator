#!/usr/bin/env python3
"""
Setup script for Clip Generator

This script helps you set up the environment and dependencies for the Clip Generator.
"""

import subprocess
import sys
import os
from pathlib import Path


def install_requirements():
    """Install Python requirements."""
    print("📦 Installing Python requirements...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Python requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install requirements: {e}")
        return False


def check_ffmpeg():
    """Check if FFmpeg is installed."""
    print("🔍 Checking for FFmpeg...")
    try:
        subprocess.check_call(["ffmpeg", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("✅ FFmpeg is installed")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ FFmpeg not found")
        print("📋 Please install FFmpeg:")
        print("   macOS: brew install ffmpeg")
        print("   Ubuntu/Debian: sudo apt install ffmpeg")
        print("   Windows: Download from https://ffmpeg.org/download.html")
        return False


def create_env_file():
    """Create a .env file if it doesn't exist."""
    env_file = Path(".env")
    if env_file.exists():
        print("✅ .env file already exists")
        return True
    
    print("📝 Creating .env file...")
    env_content = """# Luma Labs API Configuration
LUMA_API_KEY=your_luma_api_key_here

# File paths (optional, defaults will be used if not set)
MUSIC_FOLDER=./music
VIDEO_FOLDER=./videos
OUTPUT_FOLDER=./output
"""
    
    try:
        with open(".env", "w") as f:
            f.write(env_content)
        print("✅ .env file created")
        print("⚠️  Remember to add your Luma Labs API key to the .env file")
        return True
    except Exception as e:
        print(f"❌ Failed to create .env file: {e}")
        return False


def create_directories():
    """Create necessary directories."""
    print("📁 Creating directories...")
    directories = ["music", "videos", "output"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created/verified directory: {directory}")
    
    return True


def main():
    """Main setup function."""
    print("🚀 Setting up Clip Generator...")
    print("=" * 40)
    
    success = True
    
    # Check Python version
    if sys.version_info < (3, 7):
        print("❌ Python 3.7 or higher is required")
        success = False
    else:
        print(f"✅ Python {sys.version.split()[0]} detected")
    
    # Install requirements
    if not install_requirements():
        success = False
    
    # Check FFmpeg
    if not check_ffmpeg():
        success = False
    
    # Create .env file
    if not create_env_file():
        success = False
    
    # Create directories
    if not create_directories():
        success = False
    
    print("\n" + "=" * 40)
    
    if success:
        print("🎉 Setup completed successfully!")
        print("\n📋 Next steps:")
        print("1. Add your Luma Labs API key to the .env file")
        print("2. Add music files to the 'music' folder")
        print("3. Run: python main.py --interactive")
    else:
        print("❌ Setup completed with errors")
        print("Please resolve the issues above before using Clip Generator")
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
