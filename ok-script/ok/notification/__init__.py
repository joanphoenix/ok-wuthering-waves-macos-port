from ok.notification.manager import NotificationManager
from ok.notification.tray import TraySystemNotifier
from ok.util.os_support import IS_MACOS, IS_WINDOWS

__all__ = ['NotificationManager', 'TraySystemNotifier']

# macOS port: system.py shows macOS notifications too.
if IS_WINDOWS or IS_MACOS:
    from ok.notification.system import WindowsSystemNotifier
    __all__.append('WindowsSystemNotifier')
