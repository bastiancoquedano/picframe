"""Segunda opinión ocular. Jamás interviene en el descarte automático."""

from math import hypot

from raceframe.core.models import Box
from raceframe.imaging.culling_decode import decode
from raceframe.imaging.culling_features import differences


def principal(people):
    if not people:
        return None
    ordered = sorted(range(len(people)), key=lambda i: people[i]["pos"][2], reverse=True)
    main = people[ordered[0]]
    _, _, h, w = main["pos"]
    if main["score"] < 0.7 or h < 0.3 or w < 0.09:
        return None
    for i in ordered[1:]:
        _, _, height, width = people[i]["pos"]
        if height > h * 0.32 or width * height > h * w * 0.08:
            return None
    return ordered[0]


def nearby(a, b, fa, fb):
    if not a.comparable or not b.comparable or not 0 < b.time - a.time <= 0.22:
        return False
    i, j = principal(a.people), principal(b.people)
    if i is None or j is None:
        return False
    x, y, h, w = a.people[i]["pos"]
    u, v, k, z = b.people[j]["pos"]
    if hypot(x - u, y - v) > 0.04 or max(h / k, k / h, w / z, z / w) > 1.18:
        return False
    delta = differences(fa[i], fb[j])
    return all(d <= limit for d, limit in zip(delta, (42, 40, 44, 155), strict=True))


def evaluate(root, row, eyes):
    person = row.people[principal(row.people)]
    _, image = decode(root, row, None)
    with image:
        x, y, h, w = person["pos"]
        box = Box(
            (x - w / 2) * image.width,
            (y - h / 2) * image.height,
            (x + w / 2) * image.width,
            (y + h / 2) * image.height,
        )
        person["eyes"] = eyes.review(image, box)
        return person["eyes"]


def suggest_blinks(root, rows, pairs, eyes, cancel, phase):
    used = {r.alternative or r.evidence.get("candidate") for r in rows}
    states = {}
    for number, (i, j) in enumerate(pairs, 1):
        if cancel.is_set():
            return
        if any(not rows[n].comparable or rows[n].name in used for n in (i, j)):
            continue
        # La confirmación a resolución original puede cambiar el protagonista.
        if any(principal(rows[n].people) is None for n in (i, j)):
            continue
        phase("Comparando ojos", number, len(pairs))
        for n in (i, j):
            if cancel.is_set():
                return
            if n in states:
                continue
            row = rows[n]
            current = row.people[principal(row.people)]["eyes"]
            if current != "unexamined":
                states[n] = current
                continue
            try:
                states[n] = evaluate(root, row, eyes)
            except Exception as exc:
                row.warnings.append(f"Comprobación ocular omitida: {exc}")
                states[n] = "hidden"
        for left, right in ((i, j), (j, i)):
            if states[left] in {"closed", "possible"} and states[right] == "open":
                r = rows[left]
                r.evidence = {"candidate": rows[right].name, "kind": "blink", "review_only": True}
                r.change("revisar", "Posible parpadeo del protagonista · ambas incluidas")
                used.update((r.name, rows[right].name))
                break
