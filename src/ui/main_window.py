from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QListWidget, QListWidgetItem, QLabel, 
                             QProgressBar)
from PySide6.QtCore import Qt, Slot, QThreadPool
from .capture import CaptureOverlay
from .settings import SettingsDialog
from ..utils.worker import Worker
from ..utils.config_manager import ConfigManager
from ..utils import logger
from ..core.engine import TaskType, EngineResponse
from ..engines.gemini import GeminiEngine
from PIL import Image

class HistoryItemWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(4)
        
        self.original_label = QLabel("Original: ...")
        self.original_label.setWordWrap(True)
        self.original_label.setStyleSheet("color: #777; font-size: 11px;")
        
        self.translated_label = QLabel("Translated: ...")
        self.translated_label.setWordWrap(True)
        self.translated_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        self.translated_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        
        # ProgressBar and Buttons
        self.status_layout = QHBoxLayout()
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.setFixedHeight(12)
        
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setFixedWidth(60)

        self.status_layout.addWidget(self.progress_bar)
        self.status_layout.addWidget(self.cancel_button)
        
        self.layout.addWidget(self.original_label)
        self.layout.addWidget(self.translated_label)
        self.layout.addLayout(self.status_layout)

    def update_content(self, original: str, translated: str):
        self.original_label.setText(f"Original: {original}")
        self.translated_label.setText(translated)
        # Trigger parent list update
        self.updateGeometry()

    def set_done(self):
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(100)
        self.cancel_button.setEnabled(False)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SnapTranslatePy")
        self.resize(600, 400)
        
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)
        
        btn_layout = QHBoxLayout()
        self.capture_btn = QPushButton("Capture (Drag Area)")
        self.capture_btn.clicked.connect(self.start_capture)
        btn_layout.addWidget(self.capture_btn)
        
        self.settings_btn = QPushButton("Settings")
        self.settings_btn.clicked.connect(self.open_settings)
        btn_layout.addWidget(self.settings_btn)
        
        self.layout.addLayout(btn_layout)
        
        self.history_list = QListWidget()
        self.layout.addWidget(self.history_list)
        
        self.thread_pool = QThreadPool()
        self.active_workers = set()
        self.config = ConfigManager()
        
        # Initialize engine
        api_key = self.config.get("gemini_api_key", "")
        self.engine = GeminiEngine(api_key)
        
        self.overlay = None

    def start_capture(self):
        self.overlay = CaptureOverlay()
        self.overlay.area_selected.connect(self.on_area_selected)
        self.overlay.show()

    def open_settings(self):
        dialog = SettingsDialog(self)
        if dialog.exec():
            # Refresh engine with new API key
            api_key = self.config.get("gemini_api_key", "")
            self.engine = GeminiEngine(api_key)

    @Slot(Image.Image)
    def on_area_selected(self, image: Image.Image):
        self.add_task(image)

    def add_task(self, image: Image.Image):
        item = QListWidgetItem(self.history_list)
        widget = HistoryItemWidget()
        item.setSizeHint(widget.sizeHint())
        self.history_list.addItem(item)
        self.history_list.setItemWidget(item, widget)
        
        widget.original_label.setText("Processing image...")
        
        worker = Worker(self.engine.process, image, TaskType.LLM_BOTH, {"prompt": self.config.get("custom_prompt")})
        worker.signals.result.connect(lambda res: self.on_task_result(res, widget))
        worker.signals.error.connect(lambda err: self.on_task_error(err, widget))
        worker.signals.finished.connect(widget.set_done)
        worker.signals.finished.connect(lambda: self.active_workers.discard(worker))
        
        self.active_workers.add(worker)
        self.thread_pool.start(worker)

    def on_task_result(self, response: EngineResponse, widget: HistoryItemWidget):
        try:
            if response.success:
                widget.update_content(str(response.text), str(response.translated_text))
            else:
                widget.translated_label.setText(f"Error: {str(response.error)}")
            
            # Update the size hint of the list item when content changes
            for i in range(self.history_list.count()):
                item = self.history_list.item(i)
                w = self.history_list.itemWidget(item)
                if w == widget:
                    item.setSizeHint(w.sizeHint())
                    break
        except Exception as e:
            logger.debug(f"UI Update Error: {e}")

    def on_task_error(self, error_tuple, widget: HistoryItemWidget):
        try:
            widget.translated_label.setText(f"Critical Error: {str(error_tuple[1])}")
        except Exception as e:
            logger.debug(f"UI Error Display Error: {e}")

