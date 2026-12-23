"""Stand-ins for the pywin32 names that tests of Windows window code use.

pywin32 cannot be installed on macOS. These tests mock every window call, so
they only need the constants and the exception type to import.
"""

import sys
from types import ModuleType

if sys.platform != 'win32':
    pywintypes = ModuleType('pywintypes')
    pywintypes.error = type('error', (Exception,), {})
    sys.modules.setdefault('pywintypes', pywintypes)

    win32con = ModuleType('win32con')
    win32con.WM_LBUTTONDOWN = 0x0201
    win32con.SW_SHOWMAXIMIZED = 3
    win32con.SWP_NOZORDER = 0x0004
    win32con.SWP_NOACTIVATE = 0x0010
    win32con.MONITOR_DEFAULTTONEAREST = 2
    sys.modules.setdefault('win32con', win32con)
