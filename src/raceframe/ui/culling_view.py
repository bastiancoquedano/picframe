"""Revisión independiente del reencuadre. Las imágenes se leen a demanda."""

import json
from pathlib import Path

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import QIcon, QImageReader, QPixmap, QShortcut
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
)

from raceframe.core.culling.approval import approve, current, decide, restore
from raceframe.export.culling import export

from .culling_worker import analysis_job
from .workers import TaskWorker


def preview(row, side):
    if not row or not row.item:
        return QPixmap()
    reader = QImageReader(str(row.item.path))
    reader.setAutoTransform(True)
    size = reader.size()
    if not size.isValid():
        return QPixmap()
    size.scale(side, side, Qt.KeepAspectRatio)
    reader.setScaledSize(size)
    return QPixmap.fromImage(reader.read())


class CullingDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.worker = None
        self.batch = None
        self.icons = set()
        self.setWindowTitle("Picframe · Selección conservadora")
        self.resize(1080, 720)
        layout = QVBoxLayout(self)
        self.info = QLabel(
            "Elige el origen en la ventana principal. El análisis no modifica las fotos."
        )
        self.info.setWordWrap(True)
        layout.addWidget(self.info)
        top = QHBoxLayout()
        layout.addLayout(top)
        self.run_button = QPushButton("Analizar en simulación")
        self.run_button.clicked.connect(self.run)
        self.eyes = QCheckBox("Probar Vision · solo revisión")
        self.stop = QPushButton("Cancelar")
        self.stop.clicked.connect(self.cancel)
        self.progress = QProgressBar()
        for widget in (self.run_button, self.eyes, self.progress, self.stop):
            top.addWidget(widget)
        self.summary = QLabel()
        layout.addWidget(self.summary)
        self.filters = QComboBox()
        self.filters.addItems(
            [
                "Apartadas",
                "Casi idénticas",
                "Parpadeos",
                "Revisar",
                "Conservadas",
                "Errores",
                "Todas",
            ]
        )
        self.filters.currentIndexChanged.connect(self.refresh)
        layout.addWidget(self.filters)
        body = QHBoxLayout()
        layout.addLayout(body, 1)
        self.listing = QListWidget()
        self.listing.setIconSize(QSize(64, 64))
        self.listing.setUniformItemSizes(True)
        self.listing.setMaximumWidth(300)
        self.listing.currentRowChanged.connect(self.compare)
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.thumbs)
        self.listing.verticalScrollBar().valueChanged.connect(lambda: self.timer.start(90))
        body.addWidget(self.listing)
        self.views = []
        for title in ("Foto seleccionada", "Alternativa"):
            col = QVBoxLayout()
            caption = QLabel(title)
            photo = QLabel()
            photo.setAlignment(Qt.AlignCenter)
            photo.setMinimumSize(190, 200)
            photo.setStyleSheet("background:#17191d;border-radius:8px")
            col.addWidget(caption)
            col.addWidget(photo, 1)
            body.addLayout(col, 1)
            self.views.append((caption, photo))
        actions = QHBoxLayout()
        layout.addLayout(actions)
        self.actions = {}
        for key, label, status in [
            ("Left", "← Anterior", None),
            ("P", "Conservar  ·  P", "conservar"),
            ("X", "Apartar  ·  X", "apartar"),
            ("U", "Pendiente  ·  U", "revisar"),
            ("Right", "Siguiente →", None),
        ]:
            button = QPushButton(label)
            button.setAutoDefault(False)
            if status:
                button.clicked.connect(lambda checked=False, value=status: self.choose(value))
            else:
                step = 1 if key == "Right" else -1
                button.clicked.connect(lambda checked=False, n=step: self.move_photo(n))
            shortcut = QShortcut(key, self)
            shortcut.setAutoRepeat(False)
            shortcut.activated.connect(button.click)
            actions.addWidget(button)
            self.actions[key] = button
        self.actions["P"].setObjectName("primary")
        self.actions["X"].setStyleSheet("QPushButton:enabled {background:#8b3438;color:white}")
        layout.addWidget(
            QLabel(
                "Las pendientes se exportan. Apartar excluye la foto de la copia.\n"
                "El original queda intacto, incluso si es la única toma."
            )
        )
        self.detail = QPlainTextEdit()
        self.detail.setReadOnly(True)
        self.audit = QCheckBox("Ver registro técnico")
        self.audit.toggled.connect(self.compare)
        layout.addWidget(self.audit)
        self.detail.setMaximumHeight(105)
        layout.addWidget(self.detail)
        bottom = QHBoxLayout()
        layout.addLayout(bottom)
        self.recover = QPushButton("Recuperar foto")
        self.accept_batch = QPushButton("Aprobar lote")
        self.copy = QPushButton("Exportar selección…")
        for widget, slot in (
            (self.recover, self.restore),
            (self.accept_batch, self.approve),
            (self.copy, self.export),
        ):
            bottom.addWidget(widget)
            widget.clicked.connect(slot)
        self.controls()

    def controls(self):
        idle = self.worker is None
        ready = idle and bool(self.batch and self.batch.complete)
        for w in (self.run_button, self.eyes, self.filters, self.listing):
            w.setEnabled(idle)
        row = self.selected()
        for key in ("P", "X", "U"):
            self.actions[key].setEnabled(
                ready
                and row is not None
                and row.status in {"conservar", "revisar", "apartar"}
                and not (key == "X" and row.status == "apartar")
            )
        self.actions["Left"].setEnabled(idle and self.listing.currentRow() > 0)
        self.actions["Right"].setEnabled(
            idle and self.listing.currentRow() + 1 < self.listing.count()
        )
        self.stop.setEnabled(not idle)
        self.recover.setEnabled(
            ready and self.selected() is not None and self.selected().status == "apartar"
        )
        self.accept_batch.setEnabled(ready and bool(self.batch.rows) and not current(self.batch))
        self.copy.setEnabled(ready and current(self.batch))

    def selected(self):
        i = self.listing.currentRow()
        return self.visible[i] if i >= 0 and i < len(self.visible) else None

    def loaded(self, batch):
        self.batch = batch
        self.index = {r.name: r for r in batch.rows}
        self.info.setText(
            (" · ".join(batch.warnings) or "Análisis completo")
            if batch.complete
            else "Análisis cancelado. Lote incompleto."
        )
        self.filters.setCurrentIndex(
            3 if batch.counts["revisar"] else (0 if batch.counts["apartar"] else 6)
        )
        self.refresh()

    def refresh(self, *_args, position=0):
        if not self.batch:
            return
        c = self.batch.counts
        self.summary.setText(
            f"{len(self.batch.rows)} fotos   ·   "
            f"{c['conservar'] + c['revisar']} incluidas ({c['revisar']} para revisar)   ·   "
            f"{c['apartar']} apartadas   ·   "
            f"{c['error']} errores   ·   "
            f"{c['pendiente']} pendientes"
        )
        f = self.filters.currentIndex()
        self.visible = [
            r
            for r in self.batch.rows
            if (
                r.status == "apartar",
                r.status == "apartar" and r.reason == "similar",
                r.reason == "parpadeo" or "candidate" in r.evidence,
                r.status == "revisar",
                r.status == "conservar",
                r.status == "error",
                True,
            )[f]
        ]
        self.listing.blockSignals(True)
        self.icons.clear()
        self.listing.clear()
        for r in self.visible:
            item = QListWidgetItem(r.name)
            item.setSizeHint(QSize(225, 68))
            self.listing.addItem(item)
        self.listing.setCurrentRow(min(position, len(self.visible) - 1))
        self.listing.blockSignals(False)
        self.compare()
        self.timer.start(60)

    def thumbs(self):
        first = max(0, self.listing.indexAt(self.listing.viewport().rect().topLeft()).row())
        active = set(range(first, min(len(self.visible), first + 20)))
        for i in self.icons - active:
            self.listing.item(i).setIcon(QIcon())
        for i in active - self.icons:
            self.listing.item(i).setIcon(QIcon(preview(self.visible[i], 64)))
        self.icons = active

    def compare(self):
        row = self.selected()
        other = self.index.get(row.alternative or row.evidence.get("candidate")) if row else None
        for (caption, photo), r, title in zip(
            self.views, (row, other), ("Foto", "Alternativa"), strict=True
        ):
            caption.setText(f"{title} · {Path(r.name).name}" if r else title)
            photo.setPixmap(preview(r, 390))
        message = "Sin fotos en este filtro."
        if row:
            reason = {"similar": "Toma casi idéntica", "parpadeo": "Parpadeo confirmado"}.get(
                row.reason, row.reason
            )
            message = f"{row.status.upper()} · {reason}"
            if other:
                message += f"\nComparación directa con {other.name}"
            if row.people:
                message += f"\nPersonas detectadas: {len(row.people)}"
            if self.audit.isChecked():
                message += "\n" + json.dumps(
                    {k: v for k, v in vars(row).items() if k != "item"},
                    ensure_ascii=False,
                    indent=2,
                )
        self.detail.setPlainText(message)
        self.controls()

    def move_photo(self, step):
        self.listing.setCurrentRow(self.listing.currentRow() + step)

    def choose(self, status):
        row = self.selected()
        if self.worker or row is None:
            return
        i = self.listing.currentRow()
        following = self.visible[i + 1] if i + 1 < len(self.visible) else None
        changed = decide(self.batch, row, status)
        self.refresh(position=i)
        if following is not None:
            for j, candidate in enumerate(self.visible):
                if candidate is following:
                    self.listing.setCurrentRow(j)
                    break
        msg = f"{Path(row.name).name} · {row.reason}"
        if changed:
            msg += " · Se recuperaron fotos que dependían de esta toma."
        if not self.visible:
            msg += " · Filtro completado."
        self.info.setText(msg)

    def restore(self):
        restore(self.batch, self.selected())
        self.refresh(position=self.listing.currentRow())
        self.info.setText("Foto recuperada. Comprueba los totales antes de aprobar.")

    def approve(self):
        try:
            approve(self.batch)
            self.info.setText(
                "Lote aprobado. Exportar copiará los JPEG incluidos sin modificarlos."
            )
        except ValueError as exc:
            self.info.setText(str(exc))
        self.refresh()

    def start(self, fn, callback):
        if self.worker:
            return
        self.progress.setRange(0, 0)
        self.worker = TaskWorker(fn, self)
        self.worker.progress.connect(self.advance)
        self.worker.result.connect(callback)
        self.worker.failed.connect(self.info.setText)
        self.worker.finished.connect(self.finished_work)
        self.controls()
        self.worker.start()

    def advance(self, i, n):
        self.progress.setRange(0, n)
        self.progress.setValue(i)

    def finished_work(self):
        self.worker.deleteLater()
        self.worker = None
        self.progress.setRange(0, 100)
        self.controls()

    def run(self):
        parent = self.parent()
        if not parent or not parent.source_edit.text().strip():
            self.info.setText("Selecciona primero una carpeta de origen en la ventana principal.")
            return
        from raceframe.config import Config

        config = Config(recursive=parent.recursive.isChecked(), device="auto")
        if self.batch:
            self.batch.complete = False
            self.batch.approval = None
        self.info.setText("Analizando en el equipo…")
        self.start(
            analysis_job(
                Path(parent.source_edit.text()),
                Path(parent.model_edit.text()),
                config,
                parent.detector_factory,
                self.eyes.isChecked(),
            ),
            self.loaded,
        )

    def export(self):
        path = QFileDialog.getExistingDirectory(self, "Carpeta externa para la selección")
        if path:
            self.info.setText("Copiando y verificando…")
            self.start(
                lambda progress, record, cancel: export(self.batch, path, cancel, progress),
                self.copied,
            )

    def copied(self, value):
        folder, ok = value
        self.info.setText(
            ("Exportación completa" if ok else "Exportación incompleta") + f" · {folder}"
        )
        self.refresh()

    def cancel(self):
        if self.worker:
            self.worker.cancel.set()

    def reject(self):
        if self.worker:
            self.cancel()
        else:
            super().reject()

    def closeEvent(self, event):
        if self.worker:
            self.cancel()
            event.ignore()
        else:
            super().closeEvent(event)
