"""Things drawn on top of the engraved page: pencil boxes, badges, comment editor."""

from PyQt6.QtCore import QEvent, QPointF, QRectF, QSize, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import (
    QAbstractButton, QFrame, QHBoxLayout, QPlainTextEdit, QPushButton, QVBoxLayout, QWidget)

PENCIL = QColor("#d9381e")    # your marks
CHANGED = QColor("#1a7f4b")   # what Claude changed


def draw_box(painter, rect, color, width=1.5):
    fill = QColor(color)
    fill.setAlpha(28)
    painter.setPen(QPen(color, width))
    painter.setBrush(fill)
    painter.drawRoundedRect(rect, 3 * width, 3 * width)


def draw_badge(painter, rect, color, number):
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(color)
    painter.drawEllipse(rect)
    font = QFont(painter.font())
    font.setPixelSize(int(rect.height() * 0.62))
    font.setBold(True)
    painter.setFont(font)
    painter.setPen(QColor("white"))
    painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(number))


class Box(QWidget):
    """An outline around some music. Clicks go through to the notes."""
    def __init__(self, color):
        super().__init__()
        self.color = color
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    def paintEvent(self, ev):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        draw_box(painter, QRectF(self.rect()).adjusted(1, 1, -1, -1), self.color)


class Badge(QAbstractButton):
    def __init__(self, number, color=PENCIL, parent=None):
        super().__init__(parent)
        self.number, self.color = number, color
        self.setFixedSize(self.sizeHint())
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAccessibleName(f"Comment {number}")

    def sizeHint(self):
        return QSize(20, 20)

    def paintEvent(self, ev):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        draw_badge(painter, QRectF(self.rect()).adjusted(1, 1, -1, -1), self.color, self.number)


class Input(QPlainTextEdit):
    """Return accepts, Cmd+Return accepts and sends, Shift+Return breaks the line, Esc leaves."""
    accepted = pyqtSignal(bool)
    cancelled = pyqtSignal()

    def event(self, ev):
        # keep Frescobaldi's shortcuts away from what is typed here
        if ev.type() == QEvent.Type.ShortcutOverride:
            ev.accept()
            return True
        return super().event(ev)

    def keyPressEvent(self, ev):
        if ev.key() == Qt.Key.Key_Escape:
            self.cancelled.emit()
        elif (ev.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
              and not ev.modifiers() & Qt.KeyboardModifier.ShiftModifier):
            self.accepted.emit(bool(ev.modifiers() & Qt.KeyboardModifier.ControlModifier))
        else:
            super().keyPressEvent(ev)


class Editor(QFrame):
    """The comment popup next to a box."""
    saved = pyqtSignal(str, bool)   # text, send now
    dismissed = pyqtSignal()
    deleted = pyqtSignal()

    def __init__(self, text, existing):
        super().__init__()
        self.setObjectName("annotateEditor")
        self.setAutoFillBackground(True)
        self.setStyleSheet(
            "#annotateEditor { background: palette(window); border: 1px solid #d9381e; border-radius: 8px; }")
        self.input = Input(text)
        self.input.setFrameShape(QFrame.Shape.NoFrame)
        self.input.setPlaceholderText("What should change?")
        self.input.accepted.connect(self._save)
        self.input.cancelled.connect(self.dismissed)
        send = QPushButton("Send")
        send.setToolTip("⌘↩")
        send.clicked.connect(lambda: self._save(True))
        add = QPushButton("Save" if existing else "Add")
        add.setToolTip("↩")
        add.clicked.connect(lambda: self._save(False))
        row = QHBoxLayout()
        if existing:
            delete = QPushButton("Delete")
            delete.clicked.connect(self.deleted)
            row.addWidget(delete)
        row.addStretch()
        row.addWidget(add)
        row.addWidget(send)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.addWidget(self.input)
        layout.addLayout(row)
        self.setFixedSize(300, 118)

    def _save(self, send):
        text = self.input.toPlainText().strip()
        if text:
            self.saved.emit(text, send)
        else:
            self.dismissed.emit()


def markup_image(page, boxes, dpi, focus=None):
    """Picture of a page with numbered boxes; focus is a fractional QRectF to crop to.

    boxes is a list of (number, fractional QRectF).
    """
    image = page.image(dpiX=dpi, dpiY=dpi, paperColor=QColor("white"))
    w, h = image.width(), image.height()
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    size = dpi / 7
    for number, area in boxes:
        rect = QRectF(area.x() * w, area.y() * h, area.width() * w, area.height() * h)
        draw_box(painter, rect, PENCIL, dpi / 80)
        corner = rect.topLeft() - QPointF(size * 0.7, size * 0.7)
        draw_badge(painter, QRectF(corner.x(), corner.y(), size, size), PENCIL, number)
    painter.end()
    if focus:
        crop = QRectF(focus.x() * w, focus.y() * h, focus.width() * w, focus.height() * h)
        crop.adjust(-1.3 * dpi, -0.5 * dpi, 1.3 * dpi, 0.5 * dpi)
        image = image.copy(crop.toRect().intersected(image.rect()))
    return image
