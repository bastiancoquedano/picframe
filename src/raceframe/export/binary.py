import os
import shutil
import tempfile
from pathlib import Path

from raceframe.imaging.discovery import open_input


def copy_bytes(source, output):
    shutil.copyfileobj(source, output, length=1024 * 1024)


def publish(root, row, folder):
    from .jpeg import file_hash

    with tempfile.NamedTemporaryFile(dir=folder, delete=False) as out:
        tmp = Path(out.name)
        try:
            with open_input(root, row.item) as source:
                copy_bytes(source, out)
            out.flush()
            os.fsync(out.fileno())
            if file_hash(tmp) != row.sha:
                raise ValueError("La huella de entrada cambió")
            name = Path(row.name)
            target = folder / name.name
            index = 1
            while True:
                try:
                    os.link(tmp, target)
                    return target.name
                except FileExistsError:
                    index += 1
                    target = folder / f"{name.stem} ({index}){name.suffix}"
        finally:
            tmp.unlink(missing_ok=True)
