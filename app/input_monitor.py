"""Read-only global key observation; never sends keys or edits focused text."""
from __future__ import annotations
import ctypes
from PySide6.QtCore import QObject, Signal
from pynput import keyboard

class InputMonitor(QObject):
    word_changed = Signal(str)
    word_ended = Signal()
    manual_search = Signal()
    quit_requested = Signal()

    def __init__(self, hotkey: str):
        super().__init__()
        self._word = ""
        self._last_hwnd = None
        self._listener = None
        self._hotkey = hotkey
        self._uia = None
        self._com_initialized = False
        self._control_down = False
        self._alt_down = False
        self.suspend_capture = False

    def start(self):
        self._listener = keyboard.Listener(on_press=self._on_press, on_release=self._on_release)
        self._listener.start()
        self._listener.wait()
        self._hotkey_listener = keyboard.GlobalHotKeys({
            self._hotkey: self.manual_search.emit,
            "<ctrl>+<shift>+q": self.quit_requested.emit,
        })
        self._hotkey_listener.start()
        self._hotkey_listener.wait()

    def stop(self):
        if self._listener:
            self._listener.stop()
        if getattr(self, "_hotkey_listener", None):
            self._hotkey_listener.stop()

    @staticmethod
    def _foreground_hwnd():
        return ctypes.windll.user32.GetForegroundWindow()

    def _password_focused(self) -> bool:
        """Best-effort UI Automation check; fail closed if UIA cannot inspect focus."""
        try:
            import comtypes
            from comtypes.client import CreateObject, GetModule
            if not self._com_initialized:
                comtypes.CoInitialize()
                self._com_initialized = True
            if self._uia is None:
                GetModule("UIAutomationCore.dll")
                from comtypes.gen.UIAutomationClient import CUIAutomation, IUIAutomation
                self._uia = CreateObject(CUIAutomation, interface=IUIAutomation)
            focused = self._uia.GetFocusedElement()
            return bool(focused.GetCurrentPropertyValue(30019))
        except Exception:
            return True

    def _on_release(self, key, injected=False):
        if injected:
            return
        if key in (keyboard.Key.ctrl_l, keyboard.Key.ctrl_r):
            self._control_down = False
        elif key in (keyboard.Key.alt_l, keyboard.Key.alt_r):
            self._alt_down = False

    def _on_press(self, key, injected=False):
        # Windows pynput callbacks include this flag; injected Unicode replacement
        # should never feed back into the spelling buffer.
        if injected or self.suspend_capture:
            return
        if key in (keyboard.Key.ctrl_l, keyboard.Key.ctrl_r):
            self._control_down = True
        elif key in (keyboard.Key.alt_l, keyboard.Key.alt_r):
            self._alt_down = True

        hwnd = self._foreground_hwnd()
        if self._last_hwnd is not None and hwnd != self._last_hwnd:
            self._word = ""
            self.word_ended.emit()
        self._last_hwnd = hwnd
        if self._password_focused():
            self._word = ""
            self.word_ended.emit()
            return
        if key in (keyboard.Key.space, keyboard.Key.enter, keyboard.Key.tab):
            self._word = ""
            self.word_ended.emit()
            return
        if key == keyboard.Key.backspace:
            self._word = self._word[:-1]
            (self.word_changed.emit(self._word) if self._word else self.word_ended.emit())
            return
        if key in (keyboard.Key.ctrl_l, keyboard.Key.ctrl_r, keyboard.Key.alt_l, keyboard.Key.alt_r,
                   keyboard.Key.shift, keyboard.Key.shift_l, keyboard.Key.shift_r,
                   keyboard.Key.cmd, keyboard.Key.esc):
            return
        char = getattr(key, "char", None)
        if self._control_down or self._alt_down:
            return
        if char and (char.isalpha() or char == "\u200c"):
            self._word += char
            self.word_changed.emit(self._word)
        elif self._word:
            self._word = ""
            self.word_ended.emit()
