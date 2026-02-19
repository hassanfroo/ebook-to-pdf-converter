import sys
import os
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QListWidget, 
                             QFileDialog, QProgressBar, QMessageBox)
from PyQt6.QtCore import Qt, QMimeData, QThread, pyqtSignal
from PyQt6.QtGui import QDragEnterEvent, QDropEvent
from converter import EbookConverter

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class ConversionThread(QThread):
    progress = pyqtSignal(str, int)
    finished = pyqtSignal(bool, str)

    def __init__(self, converter, files, output_dir, quality="Standard"):
        super().__init__()
        self.converter = converter
        self.files = files
        self.output_dir = output_dir
        self.quality = quality

    def run(self):
        success_count = 0
        for i, file_path in enumerate(self.files):
            filename = os.path.basename(file_path)
            base_name = os.path.splitext(filename)[0]
            output_path = os.path.join(self.output_dir, f"{base_name}.pdf")
            
            self.progress.emit(f"Converting {filename}...", int((i / len(self.files)) * 100))
            
            success, message = self.converter.convert_to_pdf(file_path, output_path, quality=self.quality)
            if success:
                success_count += 1
            else:
                self.progress.emit(f"Failed {filename}: {message}", int(((i+1) / len(self.files)) * 100))
        
        self.finished.emit(True, f"Successfully converted {success_count} of {len(self.files)} files.")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.converter = EbookConverter()
        self.files_to_convert = []
        
        self.setWindowTitle("Premium Ebook to PDF Converter")
        self.setMinimumSize(600, 500)
        
        # Central Widget
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)
        self.layout.setSpacing(20)
        self.layout.setContentsMargins(30, 30, 30, 30)

        # Title
        self.title_label = QLabel("Ebook to PDF")
        self.title_label.setObjectName("TitleLabel")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.title_label)

        # Drop Zone
        self.drop_zone = QWidget()
        self.drop_zone.setObjectName("DropZone")
        self.drop_zone.setFixedHeight(120)
        self.drop_zone.setAcceptDrops(True)
        self.drop_zone_layout = QVBoxLayout(self.drop_zone)
        
        self.drop_label = QLabel("Drag & Drop Ebooks Here")
        self.drop_label.setObjectName("DropZoneLabel")
        self.drop_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.drop_zone_layout.addWidget(self.drop_label)
        
        self.browse_files_btn = QPushButton("Browse Files")
        self.browse_files_btn.setObjectName("SecondaryBtn")
        self.drop_zone_layout.addWidget(self.browse_files_btn, 0, Qt.AlignmentFlag.AlignCenter)
        
        self.layout.addWidget(self.drop_zone)

        # Output Directory Selection
        self.output_layout = QHBoxLayout()
        self.output_label = QLabel("Output Folder: Not Selected")
        self.output_label.setObjectName("SmallLabel")
        self.browse_output_btn = QPushButton("Select Folder")
        self.browse_output_btn.setFixedWidth(120)
        self.output_layout.addWidget(self.output_label, 1)
        self.output_layout.addWidget(self.browse_output_btn)
        self.layout.addLayout(self.output_layout)

        # File List
        self.file_list = QListWidget()
        self.layout.addWidget(self.file_list)

        # Quality Selection
        self.quality_layout = QHBoxLayout()
        self.quality_label = QLabel("PDF Quality:")
        from PyQt6.QtWidgets import QComboBox
        self.quality_combo = QComboBox()
        self.quality_combo.addItems(["Standard", "High Quality", "Small File Size"])
        self.quality_layout.addWidget(self.quality_label)
        self.quality_layout.addWidget(self.quality_combo)
        self.quality_layout.addStretch()
        self.layout.addLayout(self.quality_layout)

        # Controls
        self.controls_layout = QHBoxLayout()
        self.convert_btn = QPushButton("Convert All to PDF")
        self.clear_btn = QPushButton("Clear All")
        self.clear_btn.setObjectName("DangerBtn")
        
        self.controls_layout.addWidget(self.clear_btn)
        self.controls_layout.addWidget(self.convert_btn)
        self.layout.addLayout(self.controls_layout)

        # Progress
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.hide()
        self.layout.addWidget(self.progress_bar)

        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("StatusLabel")
        self.layout.addWidget(self.status_label)

        # Signals
        self.browse_files_btn.clicked.connect(self.browse_files)
        self.browse_output_btn.clicked.connect(self.select_output_dir)
        self.convert_btn.clicked.connect(self.start_conversion)
        self.clear_btn.clicked.connect(self.clear_files)
        
        # Icon
        from PyQt6.QtGui import QIcon
        icon_path = resource_path("icon.ico") if os.path.exists(resource_path("icon.ico")) else resource_path("icon.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        self.output_dir = ""
        self.load_stylesheet()

    def browse_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Select Ebooks", "", "Ebooks (*.epub *.mobi *.azw3 *.fb2 *.txt *.docx);;All Files (*)"
        )
        for f in files:
            self.add_file(f)

    def select_output_dir(self):
        dir_path = QFileDialog.getExistingDirectory(self, "Select Output Directory")
        if dir_path:
            self.output_dir = dir_path
            self.output_label.setText(f"Output: {os.path.basename(dir_path)}")

    def load_stylesheet(self):
        style_path = resource_path("style.qss")
        if os.path.exists(style_path):
            with open(style_path, "r") as f:
                self.setStyleSheet(f.read())

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if self.is_valid_ebook(file_path):
                self.add_file(file_path)

    def is_valid_ebook(self, path):
        ext = os.path.splitext(path)[1].lower()
        return ext in ['.epub', '.mobi', '.azw3', '.fb2', '.txt', '.docx']

    def add_file(self, path):
        if path not in self.files_to_convert:
            self.files_to_convert.append(path)
            self.file_list.addItem(os.path.basename(path))

    def clear_files(self):
        self.files_to_convert = []
        self.file_list.clear()
        self.status_label.setText("Ready")
        self.progress_bar.hide()

    def start_conversion(self):
        if not self.files_to_convert:
            QMessageBox.warning(self, "No Files", "Please add some ebook files first.")
            return

        if not self.output_dir:
            self.select_output_dir()
            if not self.output_dir:
                return

        self.progress_bar.show()
        self.progress_bar.setValue(0)
        self.convert_btn.setEnabled(False)
        
        quality = self.quality_combo.currentText()
        self.thread = ConversionThread(self.converter, self.files_to_convert, self.output_dir, quality=quality)
        self.thread.progress.connect(self.update_progress)
        self.thread.finished.connect(self.conversion_finished)
        self.thread.start()

    def update_progress(self, message, value):
        self.status_label.setText(message)
        self.progress_bar.setValue(value)

    def conversion_finished(self, success, message):
        self.convert_btn.setEnabled(True)
        self.status_label.setText("Finished")
        QMessageBox.information(self, "Conversion Ready", message)
        if success:
            self.progress_bar.setValue(100)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
