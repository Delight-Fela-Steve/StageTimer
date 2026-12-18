"""Message: a note for the presenter, with a button to show or clear it on the output."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QBoxLayout, QPlainTextEdit, QPushButton, QSizePolicy, QWidget

from ...theme import repolish
from ...widgets.glass import Card
from . import register
from .base import Section

PLACEHOLDER = "Type a message, then press Send"
PLACEHOLDER_SHORT = "Type a message"


class MessageBox(QWidget):
    """Text area above the button, or beside it when the card is too short."""

    def __init__(self, edit, button):
        super().__init__()
        self.edit, self.button = edit, button
        self.box = QBoxLayout(QBoxLayout.TopToBottom, self)
        self.box.setContentsMargins(0, 0, 0, 0)
        self.box.setSpacing(16)
        self.box.addWidget(edit, 1)
        self.box.addWidget(button)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.arrange()

    def arrange(self):
        fm = self.button.fontMetrics()
        side = max(fm.horizontalAdvance(t) for t in ("Send message", "Clear message")) + 40
        tall = self.height() >= self.edit.minimumHeight() + 16 + self.button.minimumHeight()
        stacked = tall or self.width() < side + 10 + 140
        self.box.setDirection(QBoxLayout.TopToBottom if stacked else QBoxLayout.LeftToRight)
        self.box.setSpacing(16 if tall else 8 if stacked else 10)
        if stacked:
            self.button.setMinimumWidth(0)
            self.button.setMaximumWidth(16777215)
            edit_width = self.width()
        else:
            button_width = min(max(side, self.width() // 4), 220)
            self.button.setFixedWidth(button_width)
            edit_width = self.width() - button_width - self.box.spacing()
        # The short placeholder whenever the full one would wrap onto a hidden second line.
        pad = 10 if self.edit.property("compact") else 14
        room = edit_width - 2 * pad - 4 - 2
        fits = self.edit.fontMetrics().horizontalAdvance(PLACEHOLDER) <= room
        text = PLACEHOLDER if fits else PLACEHOLDER_SHORT
        if self.edit.placeholderText() != text:
            self.edit.setPlaceholderText(text)


@register
class MessageSection(Section):
    id = "message"
    title = "Message"
    description = "Type a note for the presenter and send it to the output (Ctrl+Enter)"
    default_size = (8, 8)
    min_size = (6, 4)

    def build(self):
        card = Card("Message to presenter", spacing=16)
        self.edit = QPlainTextEdit()
        self.edit.setPlainText(self.ctx.draft_message)
        self.edit.textChanged.connect(self._changed)
        self.edit.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.edit.document().setDocumentMargin(2)
        self.button = QPushButton("Send message")
        self.button.setObjectName("primary")
        self.button.setProperty("active", False)
        self.button.setFocusPolicy(Qt.NoFocus)
        self.button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.button.setToolTip("Show or clear the message on the output (Ctrl+Enter)")
        self.button.clicked.connect(self.ctx.toggle_message)
        self.box = MessageBox(self.edit, self.button)
        self._set_compact(False)
        card.compact_changed.connect(self._set_compact)
        card.body.addWidget(self.box, 1)
        self._active = None
        return card

    def _set_compact(self, on: bool):
        """Smaller text, padding and button for a very short card."""
        for w in (self.edit, self.button):
            w.setProperty("compact", on)
            repolish(w)
        # One line of text plus the padding (6 or 12 px each side), document margins and border.
        pad = 6 if on else 12
        self.edit.setMinimumHeight(self.edit.fontMetrics().lineSpacing() + 2 * pad + 4 + 2 + (0 if on else 4))
        self.button.setMinimumHeight(32 if on else 40)
        self.button.setMaximumHeight(44 if on else 56)
        self.box.arrange()

    def _changed(self):
        self.ctx.draft_message = self.edit.toPlainText()

    def on_state(self, state):
        active = bool(state["message"])
        if active == self._active:
            return
        self._active = active
        self.button.setText("Clear message" if active else "Send message")
        self.button.setProperty("active", active)
        repolish(self.button)
