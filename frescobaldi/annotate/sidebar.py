"""The strip under the music: comments, Claude's replies, and Keep / Undo.

It lives inside the Music View and only shows up when there is something in it.
"""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QProgressBar, QPushButton, QScrollArea, QSizePolicy, QVBoxLayout,
    QWidget)

from .marks import CHANGED, PENCIL, Badge, Input


def text_label(text):
    label = QLabel(text)
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setWordWrap(True)
    label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    return label


class Card(QFrame):
    def __init__(self, comment, annotator):
        super().__init__()
        badge = Badge(comment.number, CHANGED if comment.state == "done" else PENCIL)
        badge.clicked.connect(lambda: annotator.show_comment(comment))
        column = QVBoxLayout()
        column.setSpacing(3)
        for who, text in comment.thread:
            label = text_label(text)
            if who == "claude":
                label.setStyleSheet("margin-left: 10px; font-style: italic")
            column.addWidget(label)
        if comment.state == "question" and not annotator.busy():
            self.answer = Input()
            self.answer.setPlaceholderText("Answer")
            self.answer.setFixedHeight(44)
            self.answer.accepted.connect(
                lambda _send: annotator.answer(comment, self.answer.toPlainText().strip()))
            column.addWidget(self.answer)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 2, 0, 6)
        row.addWidget(badge, 0, Qt.AlignmentFlag.AlignTop)
        row.addLayout(column, 1)


class Sidebar(QWidget):
    MAX_LIST_HEIGHT = 220

    def __init__(self, annotator):
        super().__init__()
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self._list = QScrollArea()
        self._list.setWidgetResizable(True)
        self._list.setFrameShape(QFrame.Shape.NoFrame)
        self._status = text_label("")
        self._bar = QProgressBar()
        self._bar.setRange(0, 0)
        self._bar.setTextVisible(False)
        self._bar.setFixedSize(80, 6)
        self._undo = QPushButton("Undo")
        self._keep = QPushButton("Keep")
        self._send = QPushButton()
        buttons = QHBoxLayout()
        buttons.addWidget(self._bar)
        buttons.addWidget(self._status, 1)
        buttons.addStretch()
        buttons.addWidget(self._undo)
        buttons.addWidget(self._keep)
        buttons.addWidget(self._send)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.addWidget(self._list)
        layout.addLayout(buttons)

        self._annotator = a = annotator
        self._undo.clicked.connect(a.undo)
        self._keep.clicked.connect(a.keep)
        self._send.clicked.connect(lambda: a.stop() if a.busy() else a.send())
        a.changed.connect(self.refresh)
        self.refresh()

    def refresh(self):
        a = self._annotator
        comments = a.comments()
        self.setVisible(bool(comments or a.status))
        inner = QWidget()
        column = QVBoxLayout(inner)
        column.setContentsMargins(0, 0, 0, 0)
        for c in comments:
            column.addWidget(Card(c, a))
        column.addStretch()
        self._list.setWidget(inner)
        self._list.setVisible(bool(comments))
        self._fit()

        self._status.setText(a.status)
        self._status.setVisible(bool(a.status))
        self._bar.setVisible(a.busy())
        for button in (self._undo, self._keep):
            button.setVisible(a.reviewing())
        waiting = len(a.waiting())
        self._send.setVisible(a.busy() or (waiting > 0 and not a.reviewing()))
        self._send.setText("Stop" if a.busy() else f"Send {waiting} comment{'s' * (waiting != 1)}")

    def _fit(self):
        """As tall as the comments need, up to a limit."""
        inner = self._list.widget()
        width = max(100, self.width() - 40)
        self._list.setFixedHeight(min(inner.layout().totalHeightForWidth(width) + 4, self.MAX_LIST_HEIGHT))

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        if ev.size().width() != ev.oldSize().width():
            self._fit()
