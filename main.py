#!/usr/bin/env python3
"""
YouTube & HLS Stream Downloader
A PyQt5 GUI application for downloading YouTube videos and HLS streams
"""

import sys
import os
import threading
import subprocess
from pathlib import Path
from urllib.parse import urlparse
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QPushButton, 
                             QComboBox, QProgressBar, QTextEdit, QFileDialog,
                             QMessageBox, QGroupBox, QGridLayout, QCheckBox)
from PyQt5.QtCore import QThread, pyqtSignal, Qt
from PyQt5.QtGui import QFont, QIcon
import yt_dlp
import requests

# Try to import GStreamer
try:
    import gi
    gi.require_version('Gst', '1.0')
    from gi.repository import Gst, GLib
    GSTREAMER_AVAILABLE = True
except ImportError:
    GSTREAMER_AVAILABLE = False


class DownloadThread(QThread):
    """Thread for handling downloads without blocking the GUI"""
    progress_signal = pyqtSignal(str)
    finished_signal = pyqtSignal(bool, str)
    
    def __init__(self, url, output_path, format_choice, quality_choice):
        super().__init__()
        self.url = url
        self.output_path = output_path
        self.format_choice = format_choice
        self.quality_choice = quality_choice
        
    def run(self):
        try:
            if self.is_hls_stream():
                self.download_hls()
            else:
                self.download_youtube()
        except Exception as e:
            self.finished_signal.emit(False, f"Download failed: {str(e)}")
    
    def is_hls_stream(self):
        """Check if URL is an HLS stream"""
        try:
            response = requests.head(self.url, timeout=5)
            content_type = response.headers.get('content-type', '').lower()
            return 'application/vnd.apple.mpegurl' in content_type or '.m3u8' in self.url
        except:
            return '.m3u8' in self.url
    
    def download_hls(self):
        """Download HLS stream using GStreamer"""
        self.progress_signal.emit("Detected HLS stream, using GStreamer...")
        
        if not GSTREAMER_AVAILABLE:
            self.finished_signal.emit(False, "GStreamer is not available. Please install PyGObject and GStreamer.")
            return
        
        # Determine output format
        if self.format_choice == "MP4":
            output_file = os.path.join(self.output_path, "hls_stream.mp4")
            container_format = "mp4"
        else:
            output_file = os.path.join(self.output_path, "hls_stream.ts")
            container_format = "mpegts"
        
        try:
            # Initialize GStreamer
            Gst.init(None)
            
            # Create GStreamer pipeline for HLS download
            pipeline_str = f"""
            uridecodebin uri="{self.url}" name=decode !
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
            filesink location="{output_file}"
            """
            
            self.progress_signal.emit("Creating GStreamer pipeline...")
            
            # Create and parse pipeline
            pipeline = Gst.parse_launch(pipeline_str)
            
            # Set up bus monitoring
            bus = pipeline.get_bus()
            bus.add_signal_watch()
            bus.connect('message', self.on_bus_message)
            
            # Set pipeline state to playing
            self.progress_signal.emit("Starting HLS download with GStreamer...")
            pipeline.set_state(Gst.State.PLAYING)
            
            # Wait for completion
            loop = GLib.MainLoop()
            
            # Monitor pipeline state
            while True:
                state = pipeline.get_state(Gst.CLOCK_TIME_NONE)[1]
                if state == Gst.State.PLAYING:
                    self.progress_signal.emit("Downloading HLS stream...")
                    break
                elif state == Gst.State.NULL:
                    self.finished_signal.emit(False, "Failed to start GStreamer pipeline")
                    return
            
            # Wait for EOS or error
            while True:
                state = pipeline.get_state(Gst.CLOCK_TIME_NONE)[1]
                if state == Gst.State.NULL:
                    break
                GLib.usleep(100000)  # 100ms
            
            # Check if file was created and has content
            if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                self.finished_signal.emit(True, f"HLS stream downloaded successfully to {output_file}")
            else:
                self.finished_signal.emit(False, "HLS download failed - no output file created")
                
        except Exception as e:
            self.finished_signal.emit(False, f"GStreamer download failed: {str(e)}")
        finally:
            # Clean up
            if 'pipeline' in locals():
                pipeline.set_state(Gst.State.NULL)
    
    def on_bus_message(self, bus, message):
        """Handle GStreamer bus messages"""
        msg_type = message.type
        
        if msg_type == Gst.MessageType.ERROR:
            err, debug = message.parse_error()
            self.progress_signal.emit(f"GStreamer error: {err.message}")
            if debug:
                self.progress_signal.emit(f"Debug info: {debug}")
        elif msg_type == Gst.MessageType.WARNING:
            err, debug = message.parse_warning()
            self.progress_signal.emit(f"GStreamer warning: {err.message}")
        elif msg_type == Gst.MessageType.EOS:
            self.progress_signal.emit("GStreamer download completed")
        elif msg_type == Gst.MessageType.STATE_CHANGED:
            old_state, new_state, pending_state = message.parse_state_changed()
            self.progress_signal.emit(f"Pipeline state: {old_state.value_name} -> {new_state.value_name}")
    
    def download_youtube(self):
        """Download YouTube video using yt-dlp"""
        self.progress_signal.emit("Detected YouTube URL, using yt-dlp...")
        
        # Configure yt-dlp options
        ydl_opts = {
            'outtmpl': os.path.join(self.output_path, '%(title)s.%(ext)s'),
            'progress_hooks': [self.progress_hook],
        }
        
        # Set format based on user choice
        if self.format_choice == "MP4":
            if self.quality_choice == "Best":
                ydl_opts['format'] = 'best[ext=mp4]/best'
            elif self.quality_choice == "720p":
                ydl_opts['format'] = 'best[height<=720][ext=mp4]/best[height<=720]'
            elif self.quality_choice == "480p":
                ydl_opts['format'] = 'best[height<=480][ext=mp4]/best[height<=480]'
            else:  # 360p
                ydl_opts['format'] = 'best[height<=360][ext=mp4]/best[height<=360]'
        else:  # MP3
            ydl_opts['format'] = 'bestaudio/best'
            ydl_opts['postprocessors'] = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }]
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([self.url])
            self.finished_signal.emit(True, "YouTube video downloaded successfully")
        except Exception as e:
            self.finished_signal.emit(False, f"YouTube download failed: {str(e)}")
    
    def progress_hook(self, d):
        """Progress hook for yt-dlp"""
        if d['status'] == 'downloading':
            if 'total_bytes' in d and d['total_bytes']:
                percent = (d['downloaded_bytes'] / d['total_bytes']) * 100
                speed = d.get('speed', 0)
                if speed:
                    speed_mb = speed / 1024 / 1024
                    self.progress_signal.emit(f"Downloading: {percent:.1f}% - {speed_mb:.1f} MB/s")
                else:
                    self.progress_signal.emit(f"Downloading: {percent:.1f}%")
            else:
                self.progress_signal.emit("Downloading...")
        elif d['status'] == 'finished':
            self.progress_signal.emit("Download completed, processing...")


class StreamDownloaderGUI(QMainWindow):
    """Main GUI window for the Stream Downloader"""
    
    def __init__(self):
        super().__init__()
        self.download_thread = None
        self.init_ui()
        
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("YouTube & HLS Stream Downloader (GStreamer)")
        self.setGeometry(100, 100, 800, 600)
        self.setMinimumSize(700, 500)
        
        # Set application icon (if available)
        try:
            self.setWindowIcon(QIcon("icon.png"))
        except:
            pass
        
        # Create central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title_label = QLabel("YouTube & HLS Stream Downloader")
        title_label.setFont(QFont("Arial", 18, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")
        main_layout.addWidget(title_label)
        
        # Backend info
        backend_label = QLabel("Backend: GStreamer for HLS, yt-dlp for YouTube")
        backend_label.setAlignment(Qt.AlignCenter)
        backend_label.setStyleSheet("color: #7f8c8d; font-size: 12px;")
        main_layout.addWidget(backend_label)
        
        # URL Input Group
        url_group = QGroupBox("URL Input")
        url_layout = QVBoxLayout(url_group)
        
        url_label = QLabel("Enter YouTube URL or HLS Stream URL:")
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://www.youtube.com/watch?v=... or https://example.com/stream.m3u8")
        self.url_input.setMinimumHeight(40)
        self.url_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border-color: #3498db;
            }
        """)
        
        url_layout.addWidget(url_label)
        url_layout.addWidget(self.url_input)
        main_layout.addWidget(url_group)
        
        # Download Options Group
        options_group = QGroupBox("Download Options")
        options_layout = QGridLayout(options_group)
        
        # Format selection
        format_label = QLabel("Format:")
        self.format_combo = QComboBox()
        self.format_combo.addItems(["MP4", "MP3"])
        self.format_combo.setMinimumHeight(35)
        
        # Quality selection
        quality_label = QLabel("Quality:")
        self.quality_combo = QComboBox()
        self.quality_combo.addItems(["Best", "720p", "480p", "360p"])
        self.quality_combo.setMinimumHeight(35)
        
        # Output directory
        output_label = QLabel("Output Directory:")
        self.output_path = QLineEdit()
        self.output_path.setText(str(Path.home() / "Downloads"))
        self.output_path.setMinimumHeight(35)
        self.output_path.setReadOnly(True)
        
        browse_btn = QPushButton("Browse")
        browse_btn.setMinimumHeight(35)
        browse_btn.clicked.connect(self.browse_output_directory)
        
        options_layout.addWidget(format_label, 0, 0)
        options_layout.addWidget(self.format_combo, 0, 1)
        options_layout.addWidget(quality_label, 0, 2)
        options_layout.addWidget(self.quality_combo, 0, 3)
        options_layout.addWidget(output_label, 1, 0)
        options_layout.addWidget(self.output_path, 1, 1, 1, 2)
        options_layout.addWidget(browse_btn, 1, 3)
        
        main_layout.addWidget(options_group)
        
        # Download Button
        self.download_btn = QPushButton("Start Download")
        self.download_btn.setMinimumHeight(50)
        self.download_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #229954;
            }
            QPushButton:pressed {
                background-color: #1e8449;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        self.download_btn.clicked.connect(self.start_download)
        main_layout.addWidget(self.download_btn)
        
        # Progress Bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setMinimumHeight(30)
        main_layout.addWidget(self.progress_bar)
        
        # Log Output
        log_group = QGroupBox("Download Log")
        log_layout = QVBoxLayout(log_group)
        
        self.log_output = QTextEdit()
        self.log_output.setMaximumHeight(200)
        self.log_output.setReadOnly(True)
        self.log_output.setStyleSheet("""
            QTextEdit {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 5px;
                font-family: 'Courier New', monospace;
                font-size: 12px;
            }
        """)
        
        log_layout.addWidget(self.log_output)
        main_layout.addWidget(log_group)
        
        # Connect format change to quality options
        self.format_combo.currentTextChanged.connect(self.on_format_changed)
        self.on_format_changed(self.format_combo.currentText())
        
        # Set window style
        self.setStyleSheet("""
            QMainWindow {
                background-color: #ecf0f1;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #bdc3c7;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            QLabel {
                font-size: 14px;
            }
            QComboBox {
                padding: 5px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                font-size: 14px;
            }
            QComboBox:focus {
                border-color: #3498db;
            }
            QPushButton {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                font-size: 14px;
                background-color: #ecf0f1;
            }
            QPushButton:hover {
                background-color: #d5dbdb;
            }
        """)
    
    def on_format_changed(self, format_text):
        """Handle format selection change"""
        if format_text == "MP3":
            self.quality_combo.setEnabled(False)
            self.quality_combo.setCurrentText("Best")
        else:
            self.quality_combo.setEnabled(True)
    
    def browse_output_directory(self):
        """Open file dialog to select output directory"""
        directory = QFileDialog.getExistingDirectory(
            self, "Select Output Directory", self.output_path.text()
        )
        if directory:
            self.output_path.setText(directory)
    
    def start_download(self):
        """Start the download process"""
        url = self.url_input.text().strip()
        
        if not url:
            QMessageBox.warning(self, "Error", "Please enter a URL")
            return
        
        if not self.is_valid_url(url):
            QMessageBox.warning(self, "Error", "Please enter a valid URL")
            return
        
        output_dir = self.output_path.text()
        if not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir)
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Cannot create output directory: {str(e)}")
                return
        
        # Disable UI during download
        self.download_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Indeterminate progress
        self.log_output.clear()
        
        # Start download thread
        self.download_thread = DownloadThread(
            url,
            output_dir,
            self.format_combo.currentText(),
            self.quality_combo.currentText()
        )
        self.download_thread.progress_signal.connect(self.update_log)
        self.download_thread.finished_signal.connect(self.download_finished)
        self.download_thread.start()
    
    def is_valid_url(self, url):
        """Check if URL is valid"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    def update_log(self, message):
        """Update the log output"""
        self.log_output.append(message)
        # Auto-scroll to bottom
        scrollbar = self.log_output.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def download_finished(self, success, message):
        """Handle download completion"""
        self.download_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        
        if success:
            QMessageBox.information(self, "Success", message)
            self.log_output.append("✅ " + message)
        else:
            QMessageBox.critical(self, "Error", message)
            self.log_output.append("❌ " + message)


def check_dependencies():
    """Check if required dependencies are installed"""
    missing_deps = []
    
    # Check GStreamer
    if not GSTREAMER_AVAILABLE:
        missing_deps.append("GStreamer (PyGObject)")
    
    # Check yt-dlp
    try:
        import yt_dlp
    except ImportError:
        missing_deps.append("yt-dlp")
    
    return missing_deps


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName("YouTube & HLS Stream Downloader")
    
    # Check dependencies
    missing_deps = check_dependencies()
    if missing_deps:
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Warning)
        msg.setWindowTitle("Missing Dependencies")
        msg.setText("The following dependencies are missing:")
        msg.setInformativeText("\n".join(missing_deps))
        msg.setDetailedText("""
Installation instructions:
- GStreamer: Install PyGObject and GStreamer development libraries
- yt-dlp: pip install yt-dlp
        """)
        msg.exec_()
    
    # Create and show main window
    window = StreamDownloaderGUI()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main() 