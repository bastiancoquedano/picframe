"""Solo el volumen de datos interno verificado admite cambios en Picframe."""

import os
import plistlib
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

READ_ONLY = "Solo análisis. Para organizar o restaurar, usa una carpeta del disco interno del Mac."


@lru_cache(maxsize=1)
def internal_device():
    if sys.platform != "darwin":
        return None
    mount = Path("/System/Volumes/Data")
    try:
        raw = subprocess.check_output(
            ["/usr/sbin/diskutil", "info", "-plist", str(mount)],
            stderr=subprocess.DEVNULL,
            timeout=5,
        )
        info = plistlib.loads(raw)
        if (
            info.get("Internal") is True
            and info.get("Writable") is True
            and info.get("Ejectable") is False
            and info.get("Removable") is False
            and info.get("MountPoint") == str(mount)
        ):
            return mount.stat().st_dev
    except (OSError, subprocess.SubprocessError, ValueError, plistlib.InvalidFileException):
        return None
    return None


def allowed(path):
    try:
        return path.stat().st_dev == internal_device() and os.access(path, os.W_OK)
    except OSError:
        return False


def check_device(fd):
    if os.fstat(fd).st_dev != internal_device():
        raise ValueError(READ_ONLY)
