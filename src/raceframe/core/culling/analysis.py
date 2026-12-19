from collections import defaultdict
from threading import Event

from raceframe.core.models import Box
from raceframe.imaging.culling_decode import decode, prepared
from raceframe.imaging.culling_people import associate, observe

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


def pairs_for(rows, p):
    prior = defaultdict(list)
    active = set()
    for i, j in neighbors(rows, p["seconds"], p["limit"]):
        if rows[i].status == "error" or rows[j].status == "error" or rows[i].size != rows[j].size:
            continue
        prior[j].append(i)
        active.update((i, j))
    return prior, active


def compare_pair(a, b, fa, fb, p):
    if not a.comparable or not b.comparable:
        return None
    match = associate(a, b, fa, fb, p)
    if match == "ambiguous":
        for r in (a, b):
            r.protect("No se pudo confirmar que fueran los mismos corredores")
    elif match and all(
        all(v <= t for v, t in zip(d, p["regions"], strict=True)) for _, _, d in match
    ):
        return match
    return None


def confirm(root, rows, pairs, detector, p, cancel, phase):
    """Revalidar a escala original. No retener píxeles completos entre tomas."""
    edges = defaultdict(list)
    active = {i for j, links in pairs.items() for i in [j, *links]}
    cache = {}
    for number, j in enumerate(sorted(active), 1):
        phase("Confirmando", number, len(active))
        if cancel.is_set():
            break
        b = rows[j]
        if not b.comparable:
            continue
        for old in list(cache):
            if j - old > p["limit"]:
                del cache[old]
        try:
            _, image = decode(root, b, None)
            with image:
                b.analysis_size = image.size
                previous = len(b.people)
                b.people.clear()
                cache[j] = observe(image, detector, b, p)
                if len(b.people) != previous:
                    b.protect("Detecciones distintas en el original")
        except Exception as exc:
            b.change("revisar", f"No se pudo confirmar el original: {exc}")
            continue
        for i in pairs.get(j, []):
            if i not in cache:
                continue
            match = compare_pair(rows[i], b, cache[i], cache[j], p)
            if match:
                edges[i].append((j, {"match": match}))
                edges[j].append((i, {"match": [(y, x, d) for x, y, d in match]}))
    return edges


def check_eyes(root, rows, edges, eyes, cancel, phase):
    """Una evaluación por persona aunque su foto tenga varias alternativas."""
    eligible = [
        i
        for i in sorted(edges)
        if rows[i].comparable and any(rows[j].comparable for j, _ in edges[i])
    ]
    for number, i in enumerate(eligible, 1):
        phase("Vision", number, len(eligible))
        if cancel.is_set():
            return
        row = rows[i]
        try:
            _, image = decode(root, row, None)
            with image:
                for person in row.people:
                    if cancel.is_set():
                        return
                    person["eyes"] = eyes(image, Box(*person["box"]))
                    if person["eyes"] == "uncertain":
                        row.protect("No se pudo confirmar un parpadeo")
                        break
        except Exception as exc:
            row.change("revisar", f"No se pudieron evaluar los ojos: {exc}")


def analyze(
    root,
    detector,
    cancel=None,
    progress=lambda *_: None,
    eyes=None,
    recursive=True,
    workers=2,
    phase=lambda *_: None,
    **options,
):
    cancel = cancel or Event()
    if workers not in (1, 2):
        raise ValueError("Usa uno o dos lectores")
    p = {**DEFAULTS, **options, "pipeline": "005", "ocular": getattr(eyes, "version", "inactive")}
    batch = inventory(
        root, cancel, lambda i, n: progress(i, 2 * n), recursive=recursive, headers_only=True
    )
    batch.parameters = p
    enabled = validated(p["ocular"], p)
    batch.warnings.append("Simulación de similitud. Umbrales sin calibrar.")
    if not enabled:
        batch.warnings.append(
            "Vision solo en pares confirmados" if eyes else "Análisis ocular inactivo"
        )
    if cancel.is_set():
        return batch
    rows = sorted(batch.rows, key=lambda r: (r.time is None, r.time, r.name))
    prior, active = pairs_for(rows, p)
    cache = {}
    candidates = defaultdict(list)
    for j, b, image in prepared(batch.root, rows, active, cancel, workers):
        cache.pop(j - p["limit"] - 1, None)
        if image is not None:
            with image:
                if j not in active:
                    b.protect(
                        "Sin otra captura cercana" if b.time is not None else "Sin hora fiable"
                    )
                else:
                    try:
                        b.analysis_size = image.size
                        cache[j] = observe(image, detector, b, p)
                    except Exception as exc:
                        b.change("revisar", f"Análisis incompleto: {exc}")
        for i in prior.get(j, []):
            if i in cache and j in cache and compare_pair(rows[i], b, cache[i], cache[j], p):
                candidates[j].append(i)
        progress(len(rows) + j + 1, len(rows) * 2)
    if cancel.is_set():
        return batch
    cache.clear()
    edges = confirm(batch.root, rows, candidates, detector, p, cancel, phase)
    if eyes is not None:
        check_eyes(batch.root, rows, edges, eyes, cancel, phase)
    if cancel.is_set():
        return batch
    if eyes is not None:
        examined = sum(any(x["eyes"] != "unexamined" for x in r.people) for r in rows)
        batch.warnings.append(f"Vision evaluó {examined} de {len(rows)} fotos.")
    select(rows, edges, enabled)
    batch.complete = not cancel.is_set()
    return batch
