from .blinks import replacement
from .invariants import reconcile


def quality(r):
    return (
        -min(x["sharp"] for x in r.people),
        -min(x["confidence"] for x in r.people),
        r.time,
        r.name.split("/")[-1],
        r.name,
    )


def select(rows, edges, enabled=False):
    """Una toma elegida bloquea únicamente sus vecinas directamente equivalentes."""
    # Una alternativa ocular debe permanecer incluida incluso si es menos nítida.
    protected = set()
    for i, links in edges.items():
        a = rows[i]
        if a.status != "conservar" or not all(x.get("eyes") == "open" for x in a.people):
            continue
        for j, evidence in links:
            b = rows[j]
            if b.status != "conservar":
                continue
            if replacement(
                [x["eyes"] for x in b.people],
                [x["eyes"] for x in a.people],
                bool(evidence["match"]),
            ):
                b.evidence = evidence
                protected.add(i)
                if enabled and all(x["sharp"] >= 40 for x in a.people):
                    b.reject(a, "parpadeo")
                else:
                    b.evidence["candidate"] = a.name
                    b.change("revisar", "Posible parpadeo · sin validar")
    for i in sorted(edges, key=lambda i: quality(rows[i])):
        a = rows[i]
        if a.status != "conservar":
            continue
        for j, evidence in edges[i]:
            b = rows[j]
            if j in protected:
                continue
            if any(
                a.people[x].get("eyes") != b.people[y].get("eyes") for x, y, _ in evidence["match"]
            ):
                continue
            if b.status == "conservar":
                b.evidence = evidence
                b.reject(a, "similar")
    reconcile(rows)
