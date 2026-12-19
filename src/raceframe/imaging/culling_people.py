from math import hypot

from .culling_features import describe, differences


def observe(image, detector, row, params, eyes=None):
    features = []
    for d in detector.detect(image):
        if d.class_name != "person":
            continue
        b = d.box
        if not b.valid or b.width < 2 or b.height < 2:
            row.warnings.append("Región inválida")
            continue
        pixels, sharp = describe(image, b)
        pos = [
            b.center[0] / image.width,
            b.center[1] / image.height,
            b.height / image.height,
            b.width / image.width,
        ]
        score = params["weight"] * d.confidence + (1 - params["weight"]) * min(1, pos[2])
        state = eyes(image, b) if eyes else "unexamined"
        row.people.append(
            dict(
                box=b.as_tuple(),
                pos=pos,
                score=score,
                confidence=d.confidence,
                sharp=sharp,
                eyes=state,
            )
        )
        features.append(pixels)
    if row.warnings:
        row.protect("Se detectó una región incompleta")
    elif not features:
        row.protect("No se identificaron personas con suficiente confianza")
    elif any(person["score"] < params["score"] for person in row.people):
        row.protect("Una persona no se detectó con suficiente confianza")
    elif any(person["eyes"] == "uncertain" for person in row.people):
        row.protect("No se pudo confirmar un parpadeo")
    elif row.time is None:
        row.protect("Sin hora de captura fiable")
    else:
        row.change("conservar", "Sin sustituto confirmado")
    return features


def associate(a, b, fa, fb, p):
    if a.size != b.size or len(fa) != len(fb) or not fa:
        return None
    matrix = []
    for x, u in zip(a.people, fa, strict=True):
        costs = []
        for y, v in zip(b.people, fb, strict=True):
            cx, cy, h, w = x["pos"]
            dx, dy, k, z = y["pos"]
            distance = hypot(cx - dx, cy - dy) / min(h, k)
            scale = max(h / k, k / h, w / z, z / w) - 1
            clothing = float(abs(u[32:68] - v[32:68]).mean())
            cost = distance + scale + clothing / 255
            costs.append(
                cost
                if distance <= p["motion"] and scale <= p["scale"] and clothing <= p["clothing"]
                else float("inf")
            )
        matrix.append(costs)

    def pick(costs):
        values = sorted(costs)
        if values[0] == float("inf"):
            return None
        if len(values) > 1 and values[1] - values[0] <= p["margin"]:
            return -1
        return costs.index(values[0])

    match = [pick(line) for line in matrix]
    if -1 in match:
        return "ambiguous"
    if None in match:
        return None
    if any(pick([line[j] for line in matrix]) != i for i, j in enumerate(match)):
        return "ambiguous"
    return [(i, j, differences(fa[i], fb[j])) for i, j in enumerate(match)]
