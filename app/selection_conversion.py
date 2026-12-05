"""Read a selected text range through Windows UI Automation."""
from __future__ import annotations
import ctypes
from ctypes import wintypes

UIA_IS_PASSWORD_PROPERTY_ID = 30019
UIA_TEXT_PATTERN_ID = 10014
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
INPUT_KEYBOARD = 1
_UIA_AUTOMATION = None
_COM_INITIALIZED = False

class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]

class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]

class INPUT_UNION(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT)]

class INPUT(ctypes.Structure):
    _anonymous_ = ("u",)
    _fields_ = [("type", wintypes.DWORD), ("u", INPUT_UNION)]

class SelectionError(RuntimeError):
    pass

def _get_automation():
    global _UIA_AUTOMATION, _COM_INITIALIZED
    import comtypes
    from comtypes.client import CreateObject, GetModule
    if not _COM_INITIALIZED:
        comtypes.CoInitialize()
        _COM_INITIALIZED = True
    if _UIA_AUTOMATION is None:
        GetModule("UIAutomationCore.dll")
        from comtypes.gen.UIAutomationClient import CUIAutomation, IUIAutomation
        _UIA_AUTOMATION = CreateObject(CUIAutomation, interface=IUIAutomation)
    return _UIA_AUTOMATION

def focused_text_selection():
    """Return (focused element, selected range, selected text), or raise SelectionError."""
    from comtypes.gen.UIAutomationClient import IUIAutomationTextPattern
    automation = _get_automation()
    element = automation.GetFocusedElement()
    if bool(element.GetCurrentPropertyValue(UIA_IS_PASSWORD_PROPERTY_ID)):
        raise SelectionError("فیلد رمز عبور قابل تبدیل نیست.")
    try:
        pattern = element.GetCurrentPattern(UIA_TEXT_PATTERN_ID).QueryInterface(IUIAutomationTextPattern)
        selections = pattern.GetSelection()
        if selections.Length < 1:
            raise SelectionError("ابتدا بخشی از متن را انتخاب کن.")
        selected_range = selections.GetElement(0)
        selected_text = selected_range.GetText(-1)
    except SelectionError:
        raise
    except Exception as exc:
        raise SelectionError("این برنامه دسترسی به متن انتخاب‌شده را نمی‌دهد.") from exc
    if not selected_text:
        raise SelectionError("متنی انتخاب نشده است.")
    return element, selected_range, selected_text

def type_unicode_text(value: str) -> None:
    """Replace the currently selected range by injecting Unicode key events."""
    encoded = value.encode("utf-16-le")
    inputs = []
    for offset in range(0, len(encoded), 2):
        code_unit = int.from_bytes(encoded[offset:offset + 2], "little")
        down = KEYBDINPUT(0, code_unit, KEYEVENTF_UNICODE, 0, 0)
        up = KEYBDINPUT(0, code_unit, KEYEVENTF_UNICODE | KEYEVENTF_KEYUP, 0, 0)
        inputs.extend((INPUT(INPUT_KEYBOARD, INPUT_UNION(ki=down)), INPUT(INPUT_KEYBOARD, INPUT_UNION(ki=up))))
    if not inputs:
        return
    array_type = INPUT * len(inputs)
    array = array_type(*inputs)
    sent = ctypes.windll.user32.SendInput(len(inputs), array, ctypes.sizeof(INPUT))
    if sent != len(inputs):
        raise ctypes.WinError()

def replace_focused_selection(value: str) -> str:
    """Replace selected text and return its original value for status/reporting."""
    _element, selected_range, original = focused_text_selection()
    selected_range.Select()
    type_unicode_text(value)
    return original
