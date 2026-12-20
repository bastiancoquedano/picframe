def replacement(original, alternative, equivalent):
    return bool(
        equivalent
        and len(original) == len(alternative)
        and "closed" in original
        and all(x in {"open", "closed"} for x in original)
        and all(x == "open" for x in alternative)
    )
