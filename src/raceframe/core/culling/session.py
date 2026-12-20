from threading import Event

from raceframe.imaging.culling_inventory import inspect
from raceframe.imaging.discovery import discover

from .models import Batch, Row


def inventory(root, cancel=None, progress=lambda *_: None, recursive=True, *, headers_only=False):
    cancel = cancel or Event()
    inv = discover(root, recursive=recursive, selection=True)
    batch = Batch(
        inv.root,
        [Row(i.relative_path, i, "pendiente") for i in inv.images],
        warnings=list(inv.warnings),
    )
    for n, row in enumerate(batch.rows, 1):
        if cancel.is_set():
            break
        try:
            inspect(inv.root, row, headers_only=headers_only)
        except Exception as exc:
            row.change("error", str(exc))
        progress(n, len(batch.rows))
    batch.complete = not headers_only and not cancel.is_set()
    return batch
