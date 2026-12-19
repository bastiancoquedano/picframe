def reconcile(rows):
    """Validar contra una instantánea para impedir que el orden oculte ciclos."""
    kept = {r.name: r for r in rows if r.comparable}
    included = {r.name: r.sha for r in rows if r.status == "conservar" and r.sha}
    changed = False
    for r in rows:
        if r.status != "apartar":
            continue
        if r.manual_exclusion and r.alternative is None:
            continue
        if r.reason == "exacta" and r.sha and included.get(r.alternative) == r.sha:
            continue
        other = kept.get(r.alternative)
        if (
            r.protected
            or other is None
            or not r.people
            or len(r.people) != len(other.people)
            or r.reason not in {"similar", "parpadeo"}
            or not r.evidence.get("match")
        ):
            r.change("revisar", "Sin alternativa directa válida")
            changed = True
    return changed
