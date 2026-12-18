from .invariants import reconcile


def quality(r):
    return (
        -min(x["sharp"] for x in r.people),
        -min(x["confidence"] for x in r.people),
        r.time,
        r.name.split("/")[-1],
        r.name,
    )


def select(rows, edges):
    """Una toma elegida bloquea únicamente sus vecinas directamente equivalentes."""
    for i in sorted(edges, key=lambda i: quality(rows[i])):
        a = rows[i]
        if a.status != "conservar":
            continue
        for j, evidence in edges[i]:
            b = rows[j]
            if b.status == "conservar":
                b.evidence = evidence
                b.reject(a, "similar")
    reconcile(rows)
