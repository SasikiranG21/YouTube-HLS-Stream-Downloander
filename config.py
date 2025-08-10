"""
Configuration file for YouTube & HLS Stream Downloader
Users can modify these settings to customize the application behavior
"""

import os
from pathlib import Path

# Default download directory
DEFAULT_DOWNLOAD_DIR = str(Path.home() / "Downloads")

# Application settings
APP_NAME = "YouTube & HLS Stream Downloader (GStreamer)"
APP_VERSION = "1.0.0"
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
MIN_WINDOW_WIDTH = 700
MIN_WINDOW_HEIGHT = 500

# Download settings
DEFAULT_FORMAT = "MP4"
DEFAULT_QUALITY = "Best"
SUPPORTED_FORMATS = ["MP4", "MP3"]
SUPPORTED_QUALITIES = ["Best", "720p", "480p", "360p"]

# GStreamer settings
GSTREAMER_TIMEOUT = 300  # 5 minutes timeout for GStreamer operations
GSTREAMER_BUFFER_SIZE = 1024 * 1024  # 1MB buffer size
GSTREAMER_PLUGINS = [
    'uridecodebin',
    'videoconvert',
    'videorate',
    'x264enc',
    'audioconvert',
    'avenc_aac',
    'qtmux',
    'filesink'
]

# yt-dlp settings
YTDLP_TIMEOUT = 30  # 30 seconds timeout for yt-dlp operations
YTDLP_RETRIES = 3  # Number of retries for failed downloads

# GUI settings
LOG_MAX_LINES = 1000  # Maximum number of lines in log output
PROGRESS_UPDATE_INTERVAL = 100  # Progress update interval in milliseconds

# Network settings
REQUEST_TIMEOUT = 10  # Timeout for HTTP requests
MAX_REDIRECTS = 5  # Maximum number of redirects

# File naming patterns
HLS_OUTPUT_PATTERN = "hls_stream.%(ext)s"
YOUTUBE_OUTPUT_PATTERN = "%(title)s.%(ext)s"

# Quality mappings for yt-dlp
QUALITY_FORMATS = {
    "Best": "best[ext=mp4]/best",
    "720p": "best[height<=720][ext=mp4]/best[height<=720]",
    "480p": "best[height<=480][ext=mp4]/best[height<=480]",
    "360p": "best[height<=360][ext=mp4]/best[height<=360]"
}

# MP3 conversion settings
MP3_QUALITY = "192"  # MP3 bitrate in kbps
MP3_POSTPROCESSOR = {
    'key': 'FFmpegExtractAudio',
    'preferredcodec': 'mp3',
    'preferredquality': MP3_QUALITY,
}

# HLS detection patterns
HLS_CONTENT_TYPES = [
    'application/vnd.apple.mpegurl',
    'application/x-mpegurl',
    'application/mpegurl'
]

HLS_FILE_EXTENSIONS = ['.m3u8', '.m3u']

# GStreamer pipeline templates
GSTREAMER_PIPELINES = {
    'hls_mp4': """
        uridecodebin uri="{url}" name=decode !
        queue !
        videoconvert !
        videorate !
        video/x-raw,framerate=30/1 !
        x264enc tune=zerolatency !
        queue !
        audioconvert !
        audio/x-raw,rate=44100 !
        avenc_aac !
        queue !
        muxer.
        decode. !
        queue !
        audioconvert !
        audio/x-raw,rate=44100 !
        avenc_aac !
        queue !
        muxer.
        qtmux name=muxer !
        filesink location="{output}"
    """,
    'hls_ts': """
        uridecodebin uri="{url}" name=decode !
        queue !
        videoconvert !
        videorate !
        video/x-raw,framerate=30/1 !
        x264enc tune=zerolatency !
        queue !
        audioconvert !
        audio/x-raw,rate=44100 !
        avenc_aac !
        queue !
        muxer.
        decode. !
        queue !
        audioconvert !
        audio/x-raw,rate=44100 !
        avenc_aac !
        queue !
        muxer.
        mpegtsmux name=muxer !
        filesink location="{output}"
    """
}

# Error messages
ERROR_MESSAGES = {
    'invalid_url': 'Please enter a valid URL',
    'missing_url': 'Please enter a URL',
    'gstreamer_not_found': 'GStreamer is not installed or not available',
    'yt_dlp_not_found': 'yt-dlp is not installed',
    'download_failed': 'Download failed',
    'permission_error': 'Permission denied. Check output directory permissions',
    'network_error': 'Network error. Check your internet connection',
    'invalid_format': 'Invalid format selected',
    'invalid_quality': 'Invalid quality selected',
    'gstreamer_pipeline_error': 'GStreamer pipeline creation failed'
}

# Success messages
SUCCESS_MESSAGES = {
    'youtube_download': 'YouTube video downloaded successfully',
    'hls_download': 'HLS stream downloaded successfully using GStreamer',
    'audio_extraction': 'Audio extracted successfully'
}

# Colors for GUI (CSS-like format)
GUI_COLORS = {
    'primary': '#3498db',
    'success': '#27ae60',
    'warning': '#f39c12',
    'error': '#e74c3c',
    'background': '#ecf0f1',
    'border': '#bdc3c7',
    'text': '#2c3e50'
}

# Logging settings
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"

# Advanced settings (for power users)
ADVANCED_SETTINGS = {
    'enable_debug_mode': False,
    'save_download_history': True,
    'auto_retry_failed_downloads': True,
    'show_technical_details': False,
    'enable_proxy': False,
    'proxy_url': None,
    'custom_gstreamer_args': [],
    'custom_ytdlp_args': []
}

# Environment variables that can override settings
ENV_VARS = {
    'DOWNLOAD_DIR': 'STREAM_DOWNLOADER_DIR',
    'GSTREAMER_PATH': 'STREAM_DOWNLOADER_GSTREAMER_PATH',
    'PROXY_URL': 'STREAM_DOWNLOADER_PROXY',
    'DEBUG_MODE': 'STREAM_DOWNLOADER_DEBUG'
}


def get_setting(key, default=None):
    """Get a setting value, checking environment variables first"""
    # Check environment variable first
    env_key = ENV_VARS.get(key)
    if env_key and os.getenv(env_key):
        return os.getenv(env_key)
    
    # Return default value
    return globals().get(key, default)


def get_download_dir():
    """Get the download directory, with environment variable override"""
    return get_setting('DEFAULT_DOWNLOAD_DIR', str(Path.home() / "Downloads"))


def get_gstreamer_path():
    """Get GStreamer path, with environment variable override"""
    return get_setting('GSTREAMER_PATH', 'gstreamer')


def is_debug_mode():
    """Check if debug mode is enabled"""
    debug_env = os.getenv('STREAM_DOWNLOADER_DEBUG', '').lower()
    return debug_env in ['true', '1', 'yes'] or ADVANCED_SETTINGS['enable_debug_mode']


def get_gstreamer_pipeline(format_type, url, output):
    """Get GStreamer pipeline string for given format"""
    if format_type == "MP4":
        return GSTREAMER_PIPELINES['hls_mp4'].format(url=url, output=output)
    else:
        return GSTREAMER_PIPELINES['hls_ts'].format(url=url, output=output) 