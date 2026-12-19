from collections import defaultdict
from hashlib import file_digest
from threading import Event

from PIL import Image, ImageOps

from raceframe.imaging.culling_people import associate, observe
from raceframe.imaging.discovery import open_input

from .eyes import validated
from .session import inventory
from .similarity import select
from .windows import neighbors

DEFAULTS = dict(
    seconds=1,
    limit=16,
    weight=0.8,
    score=0.55,
    motion=0.09,
    scale=0.08,
    clothing=12,
    margin=0.04,
    regions=[6, 9, 8, 40],
)


def analyze(
    root, detector, cancel=None, progress=lambda *_: None, eyes=None, recursive=True, **options
):
    cancel = cancel or Event()
    p = {**DEFAULTS, **options}
    batch = inventory(root, cancel, lambda i, n: progress(i, 2 * n), recursive=recursive)
    p["ocular"] = getattr(eyes, "version", "inactive")
    batch.parameters = p
    enabled = validated(p["ocular"], p)
    batch.warnings.append("Simulación de similitud. Umbrales sin calibrar.")
    if not enabled:
        batch.warnings.append("Parpadeos solo en revisión" if eyes else "Análisis ocular inactivo")
    if not batch.complete:
        return batch
    batch.complete = False
    rows = sorted(batch.rows, key=lambda r: (r.time is None, r.time, r.name))
    edges = defaultdict(list)
    cache = {}
    pairs = iter(neighbors(rows, p["seconds"], p["limit"]))
    pair = next(pairs, None)
    for j, b in enumerate(rows):
        if cancel.is_set():
            return batch
        cache.pop(j - p["limit"] - 1, None)
        if b.status != "error":
            try:
                with open_input(batch.root, b.item) as f:
                    if file_digest(f, "sha256").hexdigest() != b.sha:
                        raise ValueError("Entrada modificada")
                    f.seek(0)
                    with Image.open(f) as im:
                        image = ImageOps.exif_transpose(im).convert("RGB")
                        cache[j] = observe(image, detector, b, p, eyes)
            except Exception as exc:
                b.change("revisar", f"Análisis incompleto: {exc}")
        while pair and pair[1] == j:
            i, _ = pair
            pair = next(pairs, None)
            a = rows[i]
            if not a.comparable or not b.comparable:
                continue
            match = associate(a, b, cache[i], cache[j], p)
            if match == "ambiguous":
                a.protect("No se pudo confirmar que fueran los mismos corredores")
                b.protect("No se pudo confirmar que fueran los mismos corredores")
            elif match and all(
                all(v <= t for v, t in zip(d, p["regions"], strict=True)) for _, _, d in match
            ):
                edges[i].append((j, {"match": match}))
                edges[j].append((i, {"match": [(y, x, d) for x, y, d in match]}))
        progress(len(rows) + j + 1, len(rows) * 2)
    select(rows, edges, enabled)
    batch.complete = not cancel.is_set()
    return batch
