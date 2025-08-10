#!/usr/bin/env python3
"""
Installation script for YouTube & HLS Stream Downloader
Checks and installs required dependencies
"""

import sys
import subprocess
import platform
import os
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 7):
        print("❌ Python 3.7 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python {sys.version.split()[0]} detected")
    return True


def check_gstreamer():
    """Check if GStreamer is installed"""
    try:
        # Try to import PyGObject and GStreamer
        import gi
        gi.require_version('Gst', '1.0')
        from gi.repository import Gst
        Gst.init(None)
        print("✅ GStreamer is installed and working")
        return True
    except (ImportError, ValueError) as e:
        print(f"❌ GStreamer is not installed: {e}")
        return False


def install_gstreamer():
    """Install GStreamer based on the operating system"""
    system = platform.system().lower()
    
    print("\n📦 Installing GStreamer...")
    
    if system == "darwin":  # macOS
        print("Detected macOS")
        try:
            # Check if Homebrew is installed
            subprocess.run(['brew', '--version'], check=True, capture_output=True)
            print("Installing GStreamer via Homebrew...")
            
            # Install GStreamer and development libraries
            subprocess.run(['brew', 'install', 'gstreamer'], check=True)
            subprocess.run(['brew', 'install', 'gst-plugins-base'], check=True)
            subprocess.run(['brew', 'install', 'gst-plugins-good'], check=True)
            subprocess.run(['brew', 'install', 'gst-plugins-bad'], check=True)
            subprocess.run(['brew', 'install', 'gst-plugins-ugly'], check=True)
            subprocess.run(['brew', 'install', 'gst-libav'], check=True)
            
            print("✅ GStreamer installed successfully via Homebrew")
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("❌ Homebrew not found. Please install Homebrew first:")
            print("   /bin/bash -c \"$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\"")
            return False
    
    elif system == "linux":
        print("Detected Linux")
        try:
            # Try apt (Ubuntu/Debian)
            subprocess.run(['apt', '--version'], check=True, capture_output=True)
            print("Installing GStreamer via apt...")
            subprocess.run(['sudo', 'apt', 'update'], check=True)
            subprocess.run(['sudo', 'apt', 'install', '-y', 
                          'gstreamer1.0-tools',
                          'gstreamer1.0-plugins-base',
                          'gstreamer1.0-plugins-good',
                          'gstreamer1.0-plugins-bad',
                          'gstreamer1.0-plugins-ugly',
                          'gstreamer1.0-libav',
                          'libgstreamer1.0-dev',
                          'libgstreamer-plugins-base1.0-dev',
                          'python3-gi',
                          'python3-gi-cairo',
                          'gir1.2-gstreamer-1.0'], check=True)
            print("✅ GStreamer installed successfully via apt")
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            try:
                # Try yum (CentOS/RHEL)
                subprocess.run(['yum', '--version'], check=True, capture_output=True)
                print("Installing GStreamer via yum...")
                subprocess.run(['sudo', 'yum', 'install', '-y', 
                              'gstreamer1',
                              'gstreamer1-plugins-base',
                              'gstreamer1-plugins-good',
                              'gstreamer1-plugins-bad',
                              'gstreamer1-plugins-ugly',
                              'gstreamer1-libav',
                              'gstreamer1-devel',
                              'python3-gobject'], check=True)
                print("✅ GStreamer installed successfully via yum")
                return True
            except (subprocess.CalledProcessError, FileNotFoundError):
                print("❌ Package manager not found. Please install GStreamer manually:")
                print("   Visit: https://gstreamer.freedesktop.org/download/")
                return False
    
    elif system == "windows":
        print("Detected Windows")
        print("❌ Please install GStreamer manually:")
        print("   1. Download from https://gstreamer.freedesktop.org/download/")
        print("   2. Install the runtime and development packages")
        print("   3. Add GStreamer bin directory to your system PATH")
        return False
    
    else:
        print(f"❌ Unsupported operating system: {system}")
        return False


def check_python_packages():
    """Check if required Python packages are installed"""
    required_packages = ['PyQt5', 'yt_dlp', 'requests', 'PyGObject']
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'PyGObject':
                import gi
                gi.require_version('Gst', '1.0')
                from gi.repository import Gst
            else:
                __import__(package.replace('-', '_'))
            print(f"✅ {package} is installed")
        except ImportError:
            print(f"❌ {package} is not installed")
            missing_packages.append(package)
    
    return missing_packages


def install_python_packages(packages):
    """Install missing Python packages"""
    if not packages:
        return True
    
    print(f"\n📦 Installing Python packages: {', '.join(packages)}")
    
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install'] + packages, check=True)
        print("✅ Python packages installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install Python packages: {e}")
        return False


def create_requirements_file():
    """Create requirements.txt if it doesn't exist"""
    requirements_content = """PyQt5==5.15.9
yt-dlp==2023.12.30
requests==2.31.0
urllib3==2.0.7
PyGObject==3.44.1"""
    
    requirements_file = Path("requirements.txt")
    if not requirements_file.exists():
        print("📝 Creating requirements.txt...")
        requirements_file.write_text(requirements_content)
        print("✅ requirements.txt created")


def main():
    """Main installation function"""
    print("🚀 YouTube & HLS Stream Downloader - Installation (GStreamer)")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create requirements.txt
    create_requirements_file()
    
    # Check and install Python packages
    missing_packages = check_python_packages()
    if missing_packages:
        if not install_python_packages(missing_packages):
            sys.exit(1)
    
    # Check GStreamer
    if not check_gstreamer():
        install_choice = input("\nDo you want to install GStreamer now? (y/n): ").lower()
        if install_choice in ['y', 'yes']:
            if not install_gstreamer():
                print("\n⚠️  Please install GStreamer manually and run this script again")
                sys.exit(1)
        else:
            print("\n⚠️  GStreamer is required for HLS stream downloads")
            print("   You can install it later and run this script again")
    
    print("\n" + "=" * 60)
    print("✅ Installation completed successfully!")
    print("\nTo run the application:")
    print("   python main.py")
    print("\nFor help, see README.md")


if __name__ == "__main__":
    main() 