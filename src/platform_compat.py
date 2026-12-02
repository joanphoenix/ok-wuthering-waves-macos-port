"""Cursor helpers that keep upstream game code free of platform checks."""
import sys

if sys.platform == "win32":
    import win32api

    get_cursor_pos = win32api.GetCursorPos
    set_cursor_pos = win32api.SetCursorPos
else:
    from ok.device.interaction_methods.macos_quartz import get_cursor_pos, set_cursor_pos  # noqa: F401
