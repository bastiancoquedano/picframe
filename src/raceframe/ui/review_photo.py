"""Vista adaptable a la resolución física de la pantalla y a la orientación EXIF."""

from PySide6.QtCore import QEvent, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QImageIOHandler, QImageReader, QPixmap
from PySide6.QtWidgets import QLabel, QSizePolicy


class ReviewPhoto(QLabel):
    toggle_requested = Signal()

    def __init__(self):
        super().__init__()
        self.path = None
        self.setAlignment(Qt.AlignCenter)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.setMinimumSize(120, 120)
        self.setStyleSheet("background:#101317;color:#c6cbd0;border-radius:8px")
        self.setToolTip("Doble clic para alternar pantalla completa")
        self.redraw = QTimer(self)
        self.redraw.setSingleShot(True)
        self.redraw.timeout.connect(self.render_photo)

    def set_row(self, row):
        path = row.item.path if row and row.item else None
        if self.path != path:
            self.path = path
            self.clear()
            self.redraw.start(0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.redraw.start(60)

    def event(self, event):
        if event.type() == QEvent.DevicePixelRatioChange and hasattr(self, "redraw"):
            self.redraw.start(60)
        return super().event(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton and self.path:
            self.toggle_requested.emit()
            event.accept()
        else:
            super().mouseDoubleClickEvent(event)

    def render_photo(self):
        if not self.path or not self.isVisible():
            return
        reader = QImageReader(str(self.path))
        reader.setAutoTransform(True)
        size = reader.size()
        if not size.isValid():
            self.setText("No se pudo leer la foto")
            return
        ratio = self.devicePixelRatioF()
        area = self.contentsRect().size()
        target = QSize(round(area.width() * ratio), round(area.height() * ratio))
        if (
            reader.transformation().value
            & QImageIOHandler.Transformation.TransformationRotate90.value
        ):
            target.transpose()
        size.scale(target, Qt.KeepAspectRatio)
        reader.setScaledSize(size)
        pixmap = QPixmap.fromImage(reader.read())
        if pixmap.isNull():
            self.setText("No se pudo leer la foto")
            return
        pixmap.setDevicePixelRatio(ratio)
        self.setPixmap(pixmap)
