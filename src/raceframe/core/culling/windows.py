def neighbors(rows, seconds=1, limit=16):
    """Pares ordenados por extremo derecho para mantener una ventana acotada."""
    for j, b in enumerate(rows):
        if b.time is None:
            continue
        for i in range(max(0, j - limit), j):
            if rows[i].time is not None and 0 <= b.time - rows[i].time <= seconds:
                yield i, j
