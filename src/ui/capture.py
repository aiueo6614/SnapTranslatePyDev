from PySide6.QtWidgets import QWidget, QRubberBand
from PySide6.QtCore import Qt, QRect, QPoint, Signal, QSize
from PySide6.QtGui import QPainter, QColor, QScreen, QGuiApplication
import mss
from PIL import Image
import io
from ..utils import logger

class CaptureOverlay(QWidget):
    area_selected = Signal(Image.Image)

    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setWindowOpacity(0.3)
        self.setCursor(Qt.CursorShape.CrossCursor)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.origin = QPoint()
        self.rubberBand = QRubberBand(QRubberBand.Shape.Rectangle, self)
        
        # Get total screen area
        self.full_geometry = self._get_full_geometry()
        self.setGeometry(self.full_geometry)

    def _get_full_geometry(self) -> QRect:
        rect = QRect()
        for screen in QGuiApplication.screens():
            rect = rect.united(screen.geometry())
        return rect

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.origin = event.pos()
            self.rubberBand.setGeometry(QRect(self.origin, QSize()))
            self.rubberBand.show()

    def mouseMoveEvent(self, event):
        if self.rubberBand.isVisible():
            self.rubberBand.setGeometry(QRect(self.origin, event.pos()).normalized())

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            rect = self.rubberBand.geometry()
            self.rubberBand.hide()
            self.hide()
            
            # Map widget coordinates to Screen physical coordinates
            capture_rect = self._get_capture_rect(rect)
            self._capture_area(capture_rect)

    def _get_capture_rect(self, logical_rect: QRect) -> QRect:
        global_pos = self.mapToGlobal(logical_rect.topLeft())
        screen = QGuiApplication.screenAt(global_pos) or QGuiApplication.primaryScreen()
        ratio = screen.devicePixelRatio()
        
        logger.debug(f"Capture ratio: {ratio} at {global_pos}")
        
        return QRect(
            int(global_pos.x() * ratio),
            int(global_pos.y() * ratio),
            int(logical_rect.width() * ratio),
            int(logical_rect.height() * ratio)
        )

    def _capture_area(self, physical_rect: QRect):
        with mss.mss() as sct:
            monitor = {
                "top": physical_rect.top(),
                "left": physical_rect.left(),
                "width": physical_rect.width(),
                "height": physical_rect.height()
            }
            
            try:
                sct_img = sct.grab(monitor)
                img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
                self.area_selected.emit(img)
            except Exception as e:
                logger.error(f"Snapshot failed: {e}")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 100))
