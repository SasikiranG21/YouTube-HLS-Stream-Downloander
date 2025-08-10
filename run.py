#!/usr/bin/env python3
"""
Launcher script for YouTube & HLS Stream Downloader
Checks dependencies and launches the application
"""

import sys
import subprocess
import os
from pathlib import Path


def check_dependencies():
    """Check if all required dependencies are available"""
    missing = []
    
    # Check Python packages
    try:
        import PyQt5
    except ImportError:
        missing.append("PyQt5")
    
    try:
        import yt_dlp
    except ImportError:
        missing.append("yt-dlp")
    
    try:
        import requests
    except ImportError:
        missing.append("requests")
    
    # Check FFmpeg
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        missing.append("FFmpeg")
    
    return missing


def main():
    """Main launcher function"""
    print("🚀 Starting YouTube & HLS Stream Downloader...")
    
    # Check if main.py exists
    if not Path("main.py").exists():
        print("❌ main.py not found. Please run this script from the project directory.")
        sys.exit(1)
    
    # Check dependencies
    missing_deps = check_dependencies()
    
    if missing_deps:
        print("❌ Missing dependencies:")
        for dep in missing_deps:
            print(f"   - {dep}")
        print("\nPlease run the installation script first:")
        print("   python install.py")
        sys.exit(1)
    
    print("✅ All dependencies found. Launching application...")
    
    # Launch the main application
    try:
        subprocess.run([sys.executable, "main.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to launch application: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 Application closed by user")


if __name__ == "__main__":
    main() 