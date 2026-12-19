"""Candidatas opcionales. Nunca amplían el criterio de descarte visual."""

from .similarity import quality


def exact_copies(rows):
    """Comparar el archivo completo, independientemente de la fecha EXIF."""
    representatives = {}
    for row in rows:
        if row.status != "conservar" or not row.sha or (row.protected and row.time is not None):
            continue
        kept = representatives.setdefault(row.sha, row)
        if kept is not row:
            row.evidence = {"identical_bytes": True}
            row.reject(kept, "exacta")


def propose(rows, edges):
    """Elegir pares disjuntos, sin cadenas ni conflictos con sustitutos existentes."""
    used = {r.alternative or r.evidence.get("candidate") for r in rows}
    pairs = []
    for i, links in edges.items():
        for j, evidence in links:
            if i < j and evidence.get("suggestion"):
                score = max(sum(delta[:3]) for _, _, delta in evidence["match"])
                pairs.append((score, i, j, evidence))
    for _, i, j, evidence in sorted(pairs, key=lambda item: item[:3]):
        a, b = rows[i], rows[j]
        if not a.comparable or not b.comparable or a.name in used or b.name in used:
            continue
        kept, review = sorted((a, b), key=quality)
        if any(x["eyes"] == "closed" for x in kept.people):
            kept, review = review, kept
        both_open = all(x["eyes"] == "open" for x in kept.people)
        blink = both_open and any(x["eyes"] == "closed" for x in review.people)
        reason = "Posible parpadeo" if blink else "Tomas parecidas"
        review.evidence = {**evidence, "candidate": kept.name, "kind": "blink" if blink else "pair"}
        review.change("revisar", reason + " · ambas incluidas")
        used.update((a.name, b.name))
