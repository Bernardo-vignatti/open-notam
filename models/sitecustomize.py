"""Python reads this by itself when it starts with models/ in PYTHONPATH.
On Windows, Blender crashes while it is unloaded, and work that is done looks like a failure. So there a program ends at once, with nothing unloaded.
"""
import os
import sys

if sys.platform == "win32":
    import ctypes

    kernel = ctypes.WinDLL("kernel32")
    kernel.GetCurrentProcess.restype = ctypes.c_void_p
    kernel.TerminateProcess.argtypes = (ctypes.c_void_p, ctypes.c_uint)

    def leave(code):
        sys.stdout.flush()
        sys.stderr.flush()
        kernel.TerminateProcess(kernel.GetCurrentProcess(), code)

    os._exit = leave
