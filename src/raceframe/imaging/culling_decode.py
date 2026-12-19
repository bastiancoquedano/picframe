"""Lectura anticipada de JPEG con cola acotada y sin inferencia concurrente."""

from collections import deque
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO

from PIL import Image, ImageOps

from .discovery import open_input


def decode(root, row, side):
    with open_input(root, row.item) as f:
        data = f.read()
    digest = sha256(data).hexdigest()
    if row.sha and row.sha != digest:
        raise ValueError("El archivo cambió durante el análisis")
    with Image.open(BytesIO(data), formats=["JPEG"]) as source:
        if side:
            factor = max(1, max(source.size) // side)
            source.draft("RGB", tuple(max(1, n // factor) for n in source.size))
        source.load()
        ImageOps.exif_transpose(source, in_place=True)
        if side and max(source.size) > side:
            source.thumbnail((side, side), Image.Resampling.BILINEAR)
        return digest, source.convert("RGB")


def prepared(root, rows, active, cancel, workers):
    """Entregar en orden de captura con dos tareas por lector como máximo."""
    queue = deque()
    indices = iter(enumerate(rows))
    with ThreadPoolExecutor(max_workers=workers, thread_name_prefix="jpeg") as pool:

        def schedule():
            if cancel.is_set():
                return
            index, row = next(indices, (None, None))
            if row is None:
                return
            future = None
            if row.status != "error":
                future = pool.submit(decode, root, row, 1280 if index in active else 320)
            queue.append((index, row, future))

        try:
            for _ in range(workers * 2):
                schedule()
            while queue and not cancel.is_set():
                index, row, future = queue.popleft()
                image = None
                if future:
                    try:
                        row.sha, image = future.result()
                    except Exception as exc:
                        row.change("error", f"JPEG no disponible: {exc}")
                schedule()
                if cancel.is_set():
                    break
                yield index, row, image
        finally:
            for _, _, future in queue:
                if future:
                    future.cancel()
