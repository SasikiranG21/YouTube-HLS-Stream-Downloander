# YouTube & HLS Stream Downloader (GStreamer)

A modern PyQt5 GUI application for downloading YouTube videos and HLS (HTTP Live Streaming) streams with support for multiple formats and quality options, using GStreamer as the multimedia backend.

## Features

- **YouTube Video Download**: Download YouTube videos in MP4 format with quality selection
- **Audio Extraction**: Extract audio from YouTube videos in MP3 format
- **HLS Stream Support**: Download HLS streams (.m3u8) using GStreamer backend
- **Multiple Quality Options**: Choose from Best, 720p, 480p, or 360p quality
- **Modern GUI**: Clean, intuitive PyQt5 interface with real-time progress tracking
- **Threaded Downloads**: Non-blocking downloads with progress updates
- **Format Detection**: Automatic detection of YouTube URLs vs HLS streams
- **Custom Output Directory**: Choose where to save your downloads
- **GStreamer Pipeline**: Advanced multimedia processing with GStreamer

## Screenshots

The application features a clean, modern interface with:
- URL input field with placeholder text
- Format and quality selection dropdowns
- Output directory browser
- Real-time download progress and logging
- Success/error notifications
- GStreamer backend indicator

## Installation

### Prerequisites

1. **Python 3.7+** - Download from [python.org](https://python.org)
2. **GStreamer** - Required for HLS stream processing and multimedia operations

### Installing GStreamer

#### macOS (using Homebrew):
```bash
brew install gstreamer gst-plugins-base gst-plugins-good gst-plugins-bad gst-plugins-ugly gst-libav
```

#### Ubuntu/Debian:
```bash
sudo apt update
sudo apt install gstreamer1.0-tools gstreamer1.0-plugins-base gstreamer1.0-plugins-good \
                 gstreamer1.0-plugins-bad gstreamer1.0-plugins-ugly gstreamer1.0-libav \
                 libgstreamer1.0-dev libgstreamer-plugins-base1.0-dev python3-gi python3-gi-cairo
```

#### Windows:
1. Download from [gstreamer.freedesktop.org](https://gstreamer.freedesktop.org/download/)
2. Install the runtime and development packages
3. Add GStreamer bin directory to your system PATH

### Installing Python Dependencies

1. Clone or download this repository
2. Navigate to the project directory
3. Install required Python packages:

```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install PyQt5 yt-dlp requests urllib3 PyGObject
```

## Usage

### Running the Application

```bash
python main.py
```

### How to Use

1. **Enter URL**: Paste a YouTube URL or HLS stream URL in the input field
   - YouTube example: `https://www.youtube.com/watch?v=dQw4w9WgXcQ`
   - HLS example: `https://example.com/stream.m3u8`

2. **Select Format**:
   - **MP4**: Download video in MP4 format
   - **MP3**: Extract audio only in MP3 format

3. **Choose Quality** (for MP4 format):
   - **Best**: Highest available quality
   - **720p**: 720p resolution or lower
   - **480p**: 480p resolution or lower
   - **360p**: 360p resolution or lower

4. **Set Output Directory**: Choose where to save your downloads (defaults to Downloads folder)

5. **Start Download**: Click the "Start Download" button and monitor progress in the log

### Supported URL Types

- **YouTube URLs**: Any valid YouTube video URL
- **HLS Streams**: URLs ending in `.m3u8` or serving HLS content
- **YouTube Playlists**: Individual videos from playlists

## Technical Details

### Architecture

- **GUI**: PyQt5 for cross-platform compatibility
- **YouTube Downloads**: yt-dlp library for robust YouTube video extraction
- **HLS Downloads**: GStreamer for HLS stream processing and multimedia operations
- **Threading**: QThread for non-blocking downloads
- **Progress Tracking**: Real-time progress updates via signals

### Backend Technologies

- **yt-dlp**: Modern YouTube downloader with extensive format support
- **GStreamer**: Industry-standard multimedia framework with plugin architecture
- **PyGObject**: Python bindings for GStreamer
- **requests**: HTTP library for URL validation and HLS detection

### GStreamer Pipeline

The application uses sophisticated GStreamer pipelines for HLS processing:

```
uridecodebin → videoconvert → x264enc → qtmux → filesink
              ↓
            audioconvert → avenc_aac → qtmux
```

### File Formats

- **Input**: YouTube URLs, HLS streams (.m3u8)
- **Output**: MP4 (video), MP3 (audio), TS (HLS streams)

## Troubleshooting

### Common Issues

1. **"GStreamer not found" error**:
   - Ensure GStreamer is installed and PyGObject is available
   - Restart the application after installing GStreamer

2. **"yt-dlp not found" error**:
   - Run: `pip install yt-dlp`
   - Ensure you're using the correct Python environment

3. **Download fails**:
   - Check your internet connection
   - Verify the URL is valid and accessible
   - Some videos may have download restrictions

4. **Permission errors**:
   - Ensure you have write permissions to the output directory
   - Try running as administrator (Windows) or with sudo (Linux/macOS)

5. **GStreamer pipeline errors**:
   - Check if all required GStreamer plugins are installed
   - Verify GStreamer version compatibility

### Debug Mode

For detailed error information, check the log output in the application's "Download Log" section.

## Development

### Project Structure

```
webApp/
├── main.py              # Main application file
├── requirements.txt     # Python dependencies
├── config.py           # Configuration settings
├── install.py          # Installation script
├── run.py              # Launcher script
├── test_installation.py # Testing script
├── start.sh            # Startup script
└── README.md           # This file
```

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

### Building from Source

```bash
git clone <repository-url>
cd webApp
pip install -r requirements.txt
python main.py
```

## License

This project is open source and available under the MIT License.

## Disclaimer

This tool is for educational and personal use only. Please respect copyright laws and terms of service when downloading content. The developers are not responsible for any misuse of this software.

## Support

If you encounter issues or have questions:

1. Check the troubleshooting section above
2. Verify all dependencies are properly installed
3. Check the log output for detailed error messages
4. Ensure you have proper permissions and internet connectivity

## Changelog

### Version 1.0.0 (GStreamer Edition)
- Initial release with GStreamer backend
- YouTube video download support
- HLS stream download support using GStreamer pipelines
- MP4 and MP3 format options
- Quality selection for video downloads
- Modern PyQt5 GUI
- Real-time progress tracking
- Advanced GStreamer multimedia processing 