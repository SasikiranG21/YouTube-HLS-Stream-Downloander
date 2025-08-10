#!/bin/bash
# Startup script for YouTube & HLS Stream Downloader (GStreamer)

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check if GStreamer is available
if ! python3 -c "import gi; gi.require_version('Gst', '1.0'); from gi.repository import Gst; Gst.init(None)" &> /dev/null; then
    echo "❌ GStreamer not found. Please install PyGObject and GStreamer."
    echo "   Run: python3 install.py"
    exit 1
fi

# Check if Python dependencies are installed
if ! python3 -c "import PyQt5, yt_dlp, requests" &> /dev/null; then
    echo "❌ Missing Python dependencies. Please run: python3 install.py"
    exit 1
fi

echo "🚀 Starting YouTube & HLS Stream Downloader (GStreamer)..."
echo "📁 Working directory: $SCRIPT_DIR"
echo "🎬 GStreamer backend: Active"

# Launch the application
python3 "$SCRIPT_DIR/main.py" 