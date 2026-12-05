"""Small non-activating action bar for selection conversion and exit."""
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QApplication, QHBoxLayout, QPushButton, QWidget

class ActionBar(QWidget):
    convert_requested = Signal()
    exit_requested = Signal()

    def __init__(self):
        flags = Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus
        super().__init__(None, flags)
        self.setWindowTitle("دستیار املای فارسی")
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.setFocusPolicy(Qt.NoFocus)
        self.setLayoutDirection(Qt.LeftToRight)
        self.setStyleSheet("QWidget { background:#202124; color:#f1f3f4; border-radius:7px; } QPushButton { min-width:28px; min-height:26px; border:0; border-radius:5px; font-size:15px; } QPushButton:hover { background:#3c4043; }")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 3, 4, 3)
        layout.setSpacing(2)
        self.convert_button = QPushButton("⇄")
        self.convert_button.setToolTip("تبدیل متن انتخاب‌شده")
        self.convert_button.setFocusPolicy(Qt.NoFocus)
        self.convert_button.clicked.connect(self.convert_requested.emit)
        self.close_button = QPushButton("×")
        self.close_button.setToolTip("خروج از برنامه")
        self.close_button.setFocusPolicy(Qt.NoFocus)
        self.close_button.clicked.connect(self.exit_requested.emit)
        layout.addWidget(self.convert_button)
        layout.addWidget(self.close_button)
        self.adjustSize()
        self._place()

    def _place(self):
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.right() - self.width() - 18, screen.top() + 80)
