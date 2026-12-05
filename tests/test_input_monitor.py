import unittest
from unittest.mock import patch
from pynput.keyboard import KeyCode
from app.input_monitor import InputMonitor

class InputMonitorTests(unittest.TestCase):
    def setUp(self):
        self.monitor = InputMonitor("<ctrl>+<shift>+f")
        self.words = []
        self.monitor.word_changed.connect(self.words.append)
        self.monitor._password_focused = lambda: False
        self.monitor._foreground_hwnd = lambda: 10

    def test_windows_injected_argument_does_not_break_callback(self):
        self.monitor._on_press(KeyCode.from_char("s"), injected=False)
        self.assertEqual(self.words, ["s"])

    def test_injected_text_is_ignored(self):
        self.monitor._on_press(KeyCode.from_char("s"), injected=True)
        self.assertEqual(self.words, [])

    def test_current_word_is_emitted_for_each_key(self):
        self.monitor._on_press(KeyCode.from_char("s"), False)
        self.monitor._on_press(KeyCode.from_char("g"), False)
        self.assertEqual(self.words, ["s", "sg"])
