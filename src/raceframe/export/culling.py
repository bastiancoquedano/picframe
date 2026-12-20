import json
from pathlib import Path
from threading import Event

from raceframe.core.culling.approval import current, invalidate

from .binary import publish
from .directory import create_job_directory
from .jpeg import validate_volume


def export(batch, destination, cancel=None, progress=lambda *_: None):
    cancel = cancel or Event()
    dest = Path(destination).resolve()
    if dest.is_relative_to(batch.root) or not current(batch):
        raise ValueError("Usa un destino externo y aprueba la selección vigente.")
    folder = create_job_directory(dest, "Selección", batch.job)
    validate_volume(folder)
    result = {}
    failed = set()
    pending = [r for r in batch.rows if r.status in {"conservar", "revisar"}]
    revision = batch.revision
    for i, r in enumerate(pending, 1):
        if cancel.is_set():
            break
        try:
            result[r.name] = {"destino": publish(batch.root, r, folder), "sha256": r.sha}
        except Exception as exc:
            result[r.name] = {"error": str(exc)}
            failed.add(r.name)
        progress(i, len(pending))
    if failed or cancel.is_set():
        invalidate(batch)
        for r in batch.rows:
            if r.name in failed or r.alternative in failed:
                r.change("revisar", "Error de copia o alternativa no disponible")
    ok = not failed and not cancel.is_set() and not batch.counts["error"]
    data = dict(
        lote=batch.job,
        revision=revision,
        completo=ok,
        avisos=batch.warnings,
        parametros=batch.parameters,
        estadisticas=batch.stats,
        archivos=[
            {
                **{k: v for k, v in vars(r).items() if k != "item"},
                "recorte": "no aplicado",
                "copia": result.get(r.name),
            }
            for r in batch.rows
        ],
    )
    try:
        with (folder / "seleccion.json").open("x", encoding="utf8") as out:
            json.dump(data, out, ensure_ascii=False, allow_nan=False)
    except Exception as exc:
        invalidate(batch)
        raise RuntimeError(f"Exportación incompleta en {folder}. Falló el informe: {exc}") from exc
    return folder, ok
