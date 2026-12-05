"""Small, click-through and non-activating suggestion window."""
from PySide6.QtCore import Qt, Slot
from PySide6.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget

class FloatingWindow(QWidget):
    def __init__(self):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setWindowTitle("پیشنهاد املایی")
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setFocusPolicy(Qt.NoFocus)
        self.setStyleSheet("QWidget { background:#202124; color:#f1f3f4; border-radius:8px; } QLabel { padding:3px 10px; font-size:14px; }")
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(5, 5, 5, 5)
        self._layout.setSpacing(0)
        self._place()

    def _place(self):
        screen = QApplication.primaryScreen().availableGeometry()
        self.adjustSize()
        self.move(screen.right() - self.width() - 22, screen.bottom() - self.height() - 60)

    @Slot(list)
    def show_suggestions(self, words: list[str]):
        self.clear()
        for word in words:
            label = QLabel(word)
            label.setLayoutDirection(Qt.RightToLeft)
            self._layout.addWidget(label)
        if words:
            self._place()
            self.show()
        else:
            self.hide()

    def clear(self):
        while self._layout.count():
            item = self._layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        self.hide()
