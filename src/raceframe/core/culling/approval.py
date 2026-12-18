from .invariants import reconcile


def snapshot(b):
    return b.revision, tuple((r.name, r.status, r.sha, r.alternative) for r in b.rows)


def current(b):
    return b.complete and b.approval is not None and b.approval == snapshot(b)


def invalidate(b):
    b.approval = None
    b.revision += 1


def restore(b, row):
    if row.status != "apartar":
        return
    row.restored = True
    row.change("conservar", "Recuperada manualmente")
    invalidate(b)


def approve(b):
    if not b.complete or not any(r.status in {"conservar", "revisar"} for r in b.rows):
        raise ValueError("No hay una selección completa.")
    if reconcile(b.rows):
        invalidate(b)
        raise ValueError("Cambió una alternativa. Comprueba los nuevos totales.")
    b.approval = snapshot(b)


def decide(batch, row, status):
    """La exclusión manual solo afecta a la exportación y siempre es reversible."""
    if not batch.complete or row.status not in {"revisar", "conservar", "apartar"}:
        raise ValueError("Esta toma no admite cambios.")
    reasons = {
        "conservar": "Conservada manualmente",
        "apartar": "Apartada manualmente",
        "revisar": "Pendiente por decisión manual",
    }
    row.restored = status == "conservar"
    row.change(status, reasons[status])
    row.manual_exclusion = status == "apartar"
    invalidate(batch)
    return reconcile(batch.rows)
