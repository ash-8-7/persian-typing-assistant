from __future__ import annotations
import signal
import sys
import traceback
from PySide6.QtCore import QTimer, Slot
from PySide6.QtWidgets import QApplication, QMenu, QMessageBox, QStyle, QSystemTrayIcon
from .action_bar import ActionBar
from .config import DEBOUNCE_MS, DICTIONARY_PATH, MANUAL_SEARCH_HOTKEY, SUGGESTION_LIMIT
from .dictionary_loader import load_dictionary
from .floating_window import FloatingWindow
from .input_monitor import InputMonitor
from .layout_converter import KEY_MAP, convert_text
from .selection_conversion import SelectionError, focused_text_selection, type_unicode_text
from .suggestion_engine import SuggestionEngine

class Assistant:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)
        entries = load_dictionary(DICTIONARY_PATH)
        self.engine = SuggestionEngine(entries)
        self.window = FloatingWindow()
        self.action_bar = ActionBar()
        self.action_bar.show()
        self.action_bar.convert_requested.connect(self._convert_selection)
        self.action_bar.exit_requested.connect(self.app.quit)
        self._create_tray_icon()
        self.timer = QTimer()
        self.timer.setSingleShot(True)
        self.timer.setInterval(DEBOUNCE_MS)
        self.timer.timeout.connect(self._search)
        self.query = ""
        self.monitor = InputMonitor(MANUAL_SEARCH_HOTKEY)
        self.monitor.word_changed.connect(self._word_changed)
        self.monitor.word_ended.connect(self._word_ended)
        self.monitor.manual_search.connect(self._search)
        self.monitor.quit_requested.connect(self.app.quit)
        self.app.aboutToQuit.connect(self.monitor.stop)
        self.app.aboutToQuit.connect(self.tray.hide)

    def _create_tray_icon(self):
        icon = self.app.style().standardIcon(QStyle.SP_ComputerIcon)
        self.tray = QSystemTrayIcon(icon, self.app)
        self.tray.setToolTip("دستیار املای فارسی")
        menu = QMenu()
        show_action = menu.addAction("نمایش دکمه‌ها")
        show_action.triggered.connect(self.action_bar.show)
        menu.addSeparator()
        exit_action = menu.addAction("خروج")
        exit_action.triggered.connect(self.app.quit)
        self.tray.setContextMenu(menu)
        self.tray.show()

    @Slot(str)
    def _word_changed(self, word: str):
        self.query = word
        self.timer.start()

    @Slot()
    def _word_ended(self):
        self.timer.stop()
        self.query = ""
        self.window.clear()

    @Slot()
    def _search(self):
        self.window.show_suggestions(self.engine.suggest(self.query, SUGGESTION_LIMIT))

    @Slot()
    def _convert_selection(self):
        if not KEY_MAP:
            QMessageBox.information(self.action_bar, "جدول معادل‌ها لازم است", "جدول تبدیل حروف تنظیم نشده است.")
            return
        self.monitor.suspend_capture = True
        try:
            _element, selected_range, original = focused_text_selection()
            converted = convert_text(original)
            if converted == original:
                raise SelectionError("در متن انتخاب‌شده حرفی از جدول تبدیل پیدا نشد.")
            selected_range.Select()
            type_unicode_text(converted)
            QTimer.singleShot(350, self._resume_capture)
        except Exception as exc:
            self.monitor.suspend_capture = False
            QMessageBox.warning(self.action_bar, "تبدیل انجام نشد", str(exc))

    @Slot()
    def _resume_capture(self):
        self.monitor.suspend_capture = False
        self.monitor.word_ended.emit()

    def run(self):
        try:
            self.monitor.start()
        except Exception as exc:
            QMessageBox.critical(None, "دریافت ورودی شروع نشد", f"{exc}\n\n{traceback.format_exc()}")
            return 1
        try:
            return self.app.exec()
        finally:
            self.monitor.stop()

def main():
    try:
        assistant = Assistant()
    except Exception as exc:
        error_app = QApplication.instance() or QApplication(sys.argv)
        QMessageBox.critical(None, "اجرای دستیار ناموفق بود", f"{exc}\n\n{traceback.format_exc()}")
        return 1
    previous_sigint = signal.signal(signal.SIGINT, lambda _signum, _frame: assistant.app.quit())
    interrupt_pump = QTimer()
    interrupt_pump.timeout.connect(lambda: None)
    interrupt_pump.start(200)
    try:
        return assistant.run()
    except KeyboardInterrupt:
        assistant.app.quit()
        return 0
    finally:
        assistant.monitor.stop()
        signal.signal(signal.SIGINT, previous_sigint)

if __name__ == "__main__":
    raise SystemExit(main())
