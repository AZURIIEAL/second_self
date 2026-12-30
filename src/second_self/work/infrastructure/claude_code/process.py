"""Is a program still running? Asked without disturbing it."""

import ctypes
import os
import sys

_MAY_LOOK = 0x1000  # PROCESS_QUERY_LIMITED_INFORMATION
_STILL_ACTIVE = 259


def is_running(pid: int) -> bool:
    if sys.platform == "win32":
        # os.kill(pid, 0) only looks on other systems. Here it would interrupt the program.
        kernel = ctypes.WinDLL("kernel32")
        kernel.OpenProcess.restype = ctypes.c_void_p
        handle = ctypes.c_void_p(kernel.OpenProcess(_MAY_LOOK, False, pid))
        if handle.value is None:
            return False
        code = ctypes.c_ulong()
        answered = kernel.GetExitCodeProcess(handle, ctypes.byref(code))
        kernel.CloseHandle(handle)
        return bool(answered) and code.value == _STILL_ACTIVE
    else:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            return True  # it runs, but as someone else
        return True
