#!/usr/bin/env python3
"""
Test script for YouTube & HLS Stream Downloader
Verifies that all components are working correctly
"""

import sys
import subprocess
import importlib
from pathlib import Path


def test_python_version():
    """Test Python version compatibility"""
    print("🐍 Testing Python version...")
    if sys.version_info >= (3, 7):
        print(f"✅ Python {sys.version.split()[0]} is compatible")
        return True
    else:
        print(f"❌ Python {sys.version.split()[0]} is too old. Need 3.7+")
        return False


def test_python_packages():
    """Test Python package imports"""
    print("\n📦 Testing Python packages...")
    packages = {
        'PyQt5': 'PyQt5',
        'yt-dlp': 'yt_dlp',
        'requests': 'requests',
        'urllib3': 'urllib3',
        'PyGObject': 'gi'
    }
    
    all_good = True
    for package_name, import_name in packages.items():
        try:
            if package_name == 'PyGObject':
                import gi
                gi.require_version('Gst', '1.0')
                from gi.repository import Gst
            else:
                importlib.import_module(import_name)
            print(f"✅ {package_name} imported successfully")
        except ImportError as e:
            print(f"❌ {package_name} import failed: {e}")
            all_good = False
    
    return all_good


def test_gstreamer():
    """Test GStreamer installation"""
    print("\n🎬 Testing GStreamer...")
    try:
        import gi
        gi.require_version('Gst', '1.0')
        from gi.repository import Gst
        
        # Initialize GStreamer
        Gst.init(None)
        
        # Test basic GStreamer functionality
        pipeline = Gst.parse_launch("fakesrc ! fakesink")
        if pipeline:
            print("✅ GStreamer is installed and working")
            return True
        else:
            print("❌ GStreamer pipeline creation failed")
            return False
    except Exception as e:
        print(f"❌ GStreamer not found: {e}")
        return False


def test_gui_import():
    """Test PyQt5 GUI components"""
    print("\n🖥️  Testing GUI components...")
    try:
        from PyQt5.QtWidgets import QApplication
        from PyQt5.QtCore import QThread, pyqtSignal
        from PyQt5.QtGui import QFont
        print("✅ PyQt5 GUI components imported successfully")
        return True
    except ImportError as e:
        print(f"❌ PyQt5 GUI import failed: {e}")
        return False


def test_yt_dlp_functionality():
    """Test yt-dlp basic functionality"""
    print("\n📺 Testing yt-dlp functionality...")
    try:
        import yt_dlp
        
        # Test basic yt-dlp functionality
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': True
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Try to extract info from a simple URL (this won't actually download)
            info = ydl.extract_info("https://www.youtube.com/watch?v=dQw4w9WgXcQ", download=False)
            if info:
                print("✅ yt-dlp can extract video information")
                return True
            else:
                print("❌ yt-dlp failed to extract video information")
                return False
    except Exception as e:
        print(f"❌ yt-dlp test failed: {e}")
        return False


def test_network_connectivity():
    """Test network connectivity"""
    print("\n🌐 Testing network connectivity...")
    try:
        import requests
        
        # Test basic HTTP request
        response = requests.get("https://httpbin.org/get", timeout=10)
        if response.status_code == 200:
            print("✅ Network connectivity test passed")
            return True
        else:
            print(f"❌ Network test failed with status code: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Network test failed: {e}")
        return False


def test_main_module():
    """Test main application module"""
    print("\n🔧 Testing main application module...")
    try:
        # Try to import the main module
        import main
        print("✅ Main application module imported successfully")
        return True
    except Exception as e:
        print(f"❌ Main module import failed: {e}")
        return False


def test_config_module():
    """Test configuration module"""
    print("\n⚙️  Testing configuration module...")
    try:
        import config
        print("✅ Configuration module imported successfully")
        
        # Test some config functions
        download_dir = config.get_download_dir()
        gstreamer_path = config.get_gstreamer_path()
        debug_mode = config.is_debug_mode()
        
        print(f"   Download directory: {download_dir}")
        print(f"   GStreamer path: {gstreamer_path}")
        print(f"   Debug mode: {debug_mode}")
        
        return True
    except Exception as e:
        print(f"❌ Configuration module test failed: {e}")
        return False


def test_gstreamer_pipeline():
    """Test GStreamer pipeline creation"""
    print("\n🔧 Testing GStreamer pipeline creation...")
    try:
        import gi
        gi.require_version('Gst', '1.0')
        from gi.repository import Gst
        import config
        
        Gst.init(None)
        
        # Test pipeline creation
        test_url = "https://example.com/test.m3u8"
        test_output = "/tmp/test.mp4"
        pipeline_str = config.get_gstreamer_pipeline("MP4", test_url, test_output)
        
        if pipeline_str and "uridecodebin" in pipeline_str:
            print("✅ GStreamer pipeline creation successful")
            return True
        else:
            print("❌ GStreamer pipeline creation failed")
            return False
    except Exception as e:
        print(f"❌ GStreamer pipeline test failed: {e}")
        return False


def run_all_tests():
    """Run all tests and provide summary"""
    print("🧪 YouTube & HLS Stream Downloader - Installation Test (GStreamer)")
    print("=" * 70)
    
    tests = [
        ("Python Version", test_python_version),
        ("Python Packages", test_python_packages),
        ("GStreamer", test_gstreamer),
        ("GUI Components", test_gui_import),
        ("yt-dlp Functionality", test_yt_dlp_functionality),
        ("Network Connectivity", test_network_connectivity),
        ("Main Module", test_main_module),
        ("Configuration Module", test_config_module),
        ("GStreamer Pipeline", test_gstreamer_pipeline),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Print summary
    print("\n" + "=" * 70)
    print("📊 Test Results Summary:")
    print("=" * 70)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The application should work correctly.")
        print("\nTo run the application:")
        print("   python main.py")
        print("   or")
        print("   python run.py")
    else:
        print("⚠️  Some tests failed. Please check the installation.")
        print("\nCommon solutions:")
        print("   - Run: python install.py")
        print("   - Install missing dependencies")
        print("   - Check GStreamer installation")
    
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1) 