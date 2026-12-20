"""Organización reversible. Cada tanda tiene su propio registro de rutas relativas."""

import ctypes
import fcntl
import hashlib
import json
import os
import re
import stat
import sys
import time
from collections import defaultdict
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from threading import Event
from uuid import uuid4

from raceframe import volume
from raceframe.core.culling.approval import current, invalidate
from raceframe.imaging.discovery import RESERVED, open_input

TARGETS = {"apartar": "No exportadas", "error": "Errores"}
PLAN = re.compile(r"\.picframe-\d{19}-[a-f0-9]{32}\.json")
DIR = os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW
READ = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
FAILURES = (OSError, ValueError)


@dataclass
class Result:
    root: Path
    restoring: bool = False
    counts: dict = field(default_factory=lambda: dict.fromkeys(TARGETS, 0))
    failures: list[str] = field(default_factory=list)
    cancelled: bool = False
    elapsed: float = 0

    @property
    def moved(self):
        return sum(self.counts.values())

    @property
    def ok(self):
        return not self.failures and not self.cancelled


def check_root(path):
    root = Path(path).resolve(strict=True)
    if not volume.allowed(root):
        raise ValueError(volume.READ_ONLY)
    if any(x.casefold() in RESERVED for x in root.parts):
        raise ValueError("Elige la carpeta de la tanda, no una subcarpeta reservada.")
    return root


@contextmanager
def directory(path, base=None):
    fd = os.open(path, DIR, dir_fd=base)
    try:
        volume.check_device(fd)
        yield fd
    finally:
        os.close(fd)


@contextmanager
def locked(root, folder):
    if folder.resolve(strict=True) != folder or not folder.is_relative_to(root):
        raise ValueError("La ruta de la tanda cambió")
    with directory(folder) as fd:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield fd


def rename_exclusive(src, name, dst, new):
    """Sin sustitución y sin recurrir a copiar y borrar."""
    lib = ctypes.CDLL(None, use_errno=True)
    if sys.platform == "darwin":
        call, flag = lib.renameatx_np, 4
    elif sys.platform == "linux":
        call, flag = lib.renameat2, 1
    else:
        raise ValueError("Renombrado exclusivo no disponible")
    if call(src, os.fsencode(name), dst, os.fsencode(new), flag):
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err), new)


def exists(fd, name):
    try:
        os.stat(name, dir_fd=fd, follow_symlinks=False)
    except FileNotFoundError:
        return False
    return True


def verified(fd, name, *, item=None, sha=None):
    with os.fdopen(os.open(name, READ, dir_fd=fd), "rb") as f:
        s = os.fstat(f.fileno())
        if not stat.S_ISREG(s.st_mode) or s.st_dev != os.fstat(fd).st_dev:
            raise ValueError("No es un archivo local normal")
        if item and (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns) != (
            item.device,
            item.inode,
            item.size_bytes,
            item.mtime_ns,
        ):
            raise ValueError("La foto cambió desde el análisis")
        digest = hashlib.file_digest(f, "sha256").hexdigest()
        if sha and sha != digest:
            raise ValueError("Contenido modificado")
        return digest, s.st_ino


def write_plan(fd, name, entries):
    temp = name + ".tmp"
    with os.fdopen(
        os.open(temp, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600, dir_fd=fd),
        "w",
        encoding="utf8",
    ) as f:
        json.dump(entries, f, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    rename_exclusive(fd, temp, fd, name)
    os.fsync(fd)


def read_plan(fd, name):
    with os.fdopen(os.open(name, READ, dir_fd=fd), "rb") as f:
        st = os.fstat(f.fileno())
        if not stat.S_ISREG(st.st_mode) or st.st_size > 32 * 1024 * 1024:
            raise ValueError("Registro no válido")
        entries = json.load(f)
    if not isinstance(entries, list) or not entries:
        raise ValueError("Registro vacío")
    for e in entries:
        if (
            not isinstance(e, dict)
            or not isinstance(e.get("kind"), str)
            or e["kind"] not in TARGETS
            or not isinstance(e.get("sha"), str)
            or not re.fullmatch("[0-9a-f]{64}", e["sha"])
            or not isinstance(e.get("inode"), int)
        ):
            raise ValueError("Registro no válido")
        for key in ("source", "target"):
            n = e.get(key)
            if (
                not isinstance(n, str)
                or Path(n).name != n
                or "\0" in n
                or Path(n).suffix.lower() not in {".jpg", ".jpeg"}
            ):
                raise ValueError("Ruta de recuperación inválida")
    return entries


def reserve(fd, row, reserved):
    src = Path(row.name).name
    item = row.item
    if not item or item.relative_path != row.name:
        raise ValueError("Inventario no válido")
    sha, inode = verified(fd, src, item=item, sha=row.sha)
    category = TARGETS[row.status]
    try:
        os.mkdir(category, 0o700, dir_fd=fd)
    except FileExistsError:
        pass
    with directory(category, fd) as dst:
        target = src
        num = 1
        while exists(dst, target) or (category, target.casefold()) in reserved:
            num += 1
            target = f"{Path(src).stem} ({num}){Path(src).suffix}"
            if num > 10000:
                raise ValueError("Demasiadas colisiones")
    reserved.add((category, target.casefold()))
    return dict(source=src, target=target, kind=row.status, sha=sha, inode=inode)


def transfer(fd, e, reverse):
    with directory(TARGETS[e["kind"]], fd) as child:
        start, name, end, new = fd, e["source"], child, e["target"]
        if reverse:
            start, name, end, new = end, new, start, name
            if not exists(start, name):
                # El intento se interrumpió antes de mover o ya se restauró.
                verified(end, new, sha=e["sha"])
                return False
        _, inode = verified(start, name, sha=e["sha"])
        if not reverse and inode != e["inode"]:
            raise ValueError("Se sustituyó el original")
        rename_exclusive(start, name, end, new)
        os.fsync(end)
        os.fsync(start)
        return True


def apply_entries(fd, entries, result, cancel, progress, offset, total):
    for i, e in enumerate(entries, 1):
        if cancel.is_set():
            break
        try:
            if transfer(fd, e, result.restoring):
                result.counts[e["kind"]] += 1
        except FAILURES as exc:
            result.failures.append(f"{e['source']} · {exc}")
        progress(offset + i, total)


def organize(batch, cancel=None, progress=lambda *_: None):
    start = time.monotonic()
    root = check_root(batch.root)
    if root != batch.root or not current(batch):
        raise ValueError("Aprueba el lote actual primero.")
    cancel = cancel or Event()
    result = Result(root)
    groups = defaultdict(list)
    for row in batch.rows:
        if row.status in TARGETS:
            groups[(root / row.name).parent].append(row)
    kept = {r.name: r for r in batch.rows if r.status == "conservar"}
    total = sum(map(len, groups.values()))
    journal = f".picframe-{time.time_ns():019d}-{uuid4().hex}.json"
    invalidate(batch)
    batch.complete = False
    offset = 0
    for folder, rows in groups.items():
        if cancel.is_set():
            break
        try:
            with locked(root, folder) as fd:
                entries = []
                reserved = set()
                for row in rows:
                    if cancel.is_set():
                        break
                    try:
                        if row.alternative:
                            other = kept.get(row.alternative)
                            if not other or not other.item:
                                raise ValueError("Falta la toma elegida")
                            with open_input(root, other.item) as f:
                                if hashlib.file_digest(f, "sha256").hexdigest() != other.sha:
                                    raise ValueError("La toma elegida cambió")
                        entries.append(reserve(fd, row, reserved))
                    except FAILURES as exc:
                        result.failures.append(f"{row.name} · {exc}")
                if entries and not cancel.is_set():
                    write_plan(fd, journal, entries)
                    apply_entries(fd, entries, result, cancel, progress, offset, total)
        except FAILURES as exc:
            result.failures.append(f"{folder.name} · {exc}")
        offset += len(rows)
    result.cancelled = cancel.is_set()
    result.elapsed = time.monotonic() - start
    return result


def latest(root, recursive=False):
    root = check_root(root)
    plans = defaultdict(list)

    def failed(error):
        raise error

    for parent, dirs, names in os.walk(root, onerror=failed):
        dirs[:] = (
            [
                n
                for n in dirs
                if n.casefold() not in RESERVED
                and not (Path(parent) / n).is_symlink()
                and (Path(parent) / n).stat().st_dev == root.stat().st_dev
            ]
            if recursive
            else []
        )
        for name in names:
            if PLAN.fullmatch(name):
                plans[name].append(Path(parent))
    if plans:
        name = max(plans)
        return name, sorted(plans[name])
    return None


def undo(root, recursive=False, cancel=None, progress=lambda *_: None, *, expected=None):
    start = time.monotonic()
    root = check_root(root)
    plan = latest(root, recursive)
    if not plan or (expected and plan != expected):
        raise ValueError("No hay una organización pendiente o cambió el registro.")
    cancel = cancel or Event()
    result = Result(root, restoring=True)
    name, folders = plan
    for index, folder in enumerate(folders):
        if cancel.is_set():
            break
        try:
            with locked(root, folder) as fd:
                entries = read_plan(fd, name)
                before = len(result.failures)

                def report(i, n, idx=index):
                    progress(idx * 1000 + i * 1000 // n, len(folders) * 1000)

                apply_entries(fd, entries, result, cancel, report, 0, len(entries))
                if not cancel.is_set() and len(result.failures) == before:
                    rename_exclusive(fd, name, fd, name + ".restored")
                    os.fsync(fd)
        except FAILURES as exc:
            result.failures.append(f"{folder.name} · {exc}")
    result.cancelled = cancel.is_set()
    result.elapsed = time.monotonic() - start
    return result
