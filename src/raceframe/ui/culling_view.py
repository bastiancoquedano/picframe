"""Revisión independiente del reencuadre. Las imágenes se leen a demanda."""

import json
from pathlib import Path
from time import monotonic

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import QIcon, QImageReader, QPixmap, QShortcut
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QTabBar,
    QVBoxLayout,
    QWidget,
)

from raceframe import volume
from raceframe.core.culling.approval import (
    approve,
    current,
    decide,
    decide_pair,
    invalidate,
    restore,
)
from raceframe.organization import latest, organize, undo

from .culling_worker import analysis_job
from .resources import model_path
from .review_photo import ReviewPhoto
from .timing import AnalysisClock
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
        self.last_choice = None
        self.setWindowTitle("Picframe Selección · Organización 007")
        self.resize(1120, 780)
        self.source = (
            Path(parent.source_edit.text()) if parent and parent.source_edit.text() else None
        )
        self.weights = Path(parent.model_edit.text()) if parent else model_path()
        self.detector_factory = parent.detector_factory if parent else None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        header = QHBoxLayout()
        layout.addLayout(header)
        title = QLabel("Picframe  /  Selección")
        title.setStyleSheet("font-size:20px;font-weight:bold")
        header.addWidget(title)
        header.addStretch()
        self.browse = QPushButton("Elegir carpeta…")
        self.browse.clicked.connect(self.pick_folder)
        header.addWidget(self.browse)
        self.recursive = QCheckBox("Incluir subcarpetas")
        if parent:
            self.recursive.setChecked(parent.recursive.isChecked())
        header.addWidget(self.recursive)
        self.folder = QLabel(
            str(self.source)
            if self.source
            else "Elige una carpeta con fotos JPG o JPEG para comenzar."
        )
        self.folder.setWordWrap(True)
        self.folder.setTextFormat(Qt.PlainText)
        layout.addWidget(self.folder)
        self.info = QLabel("Al organizar, solo se mueven las apartadas y los errores.")
        self.info.setTextFormat(Qt.PlainText)
        self.info.setWordWrap(True)
        layout.addWidget(self.info)
        top = QHBoxLayout()
        layout.addLayout(top)
        self.run_button = QPushButton("Analizar fotos")
        self.run_button.clicked.connect(self.run)
        self.eyes = QCheckBox("Vision · revisar parpadeos")
        self.more_pairs = QCheckBox("Más pares")
        self.more_pairs.setToolTip(
            "Sugiere tomas similares sin apartarlas. Ambas se incluyen hasta que decidas."
        )
        self.stop = QPushButton("Cancelar")
        self.stop.clicked.connect(self.cancel)
        self.progress = QProgressBar()
        for widget in (self.run_button, self.eyes, self.more_pairs, self.progress, self.stop):
            top.addWidget(widget)
        self.clock = None
        self.timing = QLabel()
        self.timing.setWordWrap(True)
        self.timing.setStyleSheet("font-weight: 600; padding: 3px 0;")
        layout.addWidget(self.timing)
        self.ticker = QTimer(self)
        self.ticker.setInterval(500)
        self.ticker.timeout.connect(self.update_timing)
        filter_bar = QHBoxLayout()
        layout.addLayout(filter_bar)
        self.filters = QTabBar()
        self.filters.setDrawBase(False)
        self.filters.setExpanding(False)
        self.filters.setStyleSheet("""
            QTabBar::tab {padding:7px 15px; margin-right:4px; border-radius:6px;}
            QTabBar::tab:selected {background:#156d63; color:white; font-weight:600;}
            QTabBar::tab:!selected:hover {background:rgba(110,130,145,0.18);}
        """)
        for name, status in (
            ("Todas", None),
            ("Revisar", "revisar"),
            ("Apartadas", "apartar"),
            ("Errores", "error"),
        ):
            i = self.filters.addTab(f"{name} (0)")
            self.filters.setTabData(i, (name, status))
        self.filters.currentChanged.connect(self.refresh)
        filter_bar.addWidget(self.filters)
        filter_bar.addStretch()
        self.summary = QLabel()
        filter_bar.addWidget(self.summary)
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
        for caption_title in ("Foto seleccionada", "Alternativa"):
            panel = QWidget()
            col = QVBoxLayout(panel)
            col.setContentsMargins(0, 0, 0, 0)
            caption = QLabel(caption_title)
            photo = ReviewPhoto()
            photo.toggle_requested.connect(self.toggle_display)
            if self.views:
                self.alternative_panel = panel
                panel.hide()
            col.addWidget(caption)
            col.addWidget(photo, 1)
            body.addWidget(panel, 1)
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
        self.only_left = QPushButton("Mantener izquierda · 1")
        self.only_left.clicked.connect(lambda: self.choose("left"))
        self.only_left.setToolTip("Mantener la izquierda y apartar la derecha")
        self.only_left.hide()
        self.other = None
        actions.insertWidget(1, self.only_left)
        self.pair_keys = []
        for key, button in (
            ("1", self.only_left),
            ("2", self.actions["P"]),
            ("3", self.actions["X"]),
        ):
            shortcut = QShortcut(key, self)
            shortcut.setAutoRepeat(False)
            shortcut.activated.connect(button.click)
            self.pair_keys.append(shortcut)
        self.actions["P"].setObjectName("primary")

        self.undo_button = QPushButton("Deshacer")
        self.undo_button.setToolTip("Deshacer última decisión (⌘Z)")
        self.undo_button.clicked.connect(self.undo_choice)
        actions.addWidget(self.undo_button)
        QShortcut("Ctrl+Z", self).activated.connect(self.undo_button.click)
        self.full_button = QPushButton("Pantalla completa · F")
        self.full_button.clicked.connect(self.toggle_display)
        actions.addWidget(self.full_button)
        full_key = QShortcut("F", self)
        full_key.setAutoRepeat(False)
        full_key.activated.connect(self.full_button.click)
        hint = QLabel(
            "Las pendientes se quedan en la tanda. Apartar mueve la foto solo al organizar."
        )
        layout.addWidget(hint)
        self.compact = False
        self.secondary = [
            title,
            self.browse,
            self.recursive,
            self.folder,
            self.info,
            self.run_button,
            self.eyes,
            self.more_pairs,
            self.progress,
            self.stop,
            self.timing,
            self.summary,
            self.filters,
            self.listing,
            hint,
        ]
        self.detail = QPlainTextEdit()
        self.detail.setReadOnly(True)
        self.audit = QCheckBox("Ver registro técnico")
        self.audit.toggled.connect(self.compare)
        layout.addWidget(self.audit)
        self.detail.setFixedHeight(58)
        layout.addWidget(self.detail)
        bottom = QHBoxLayout()
        layout.addLayout(bottom)
        self.recover = QPushButton("Recuperar foto")
        self.accept_batch = QPushButton("Aprobar lote")
        self.organize_button = QPushButton("Organizar fotografías…")
        self.organize_button.setObjectName("primary")
        self.undo_organization = QPushButton("Deshacer organización…")
        self.undo_organization.setToolTip(
            "Elige la misma carpeta y activa subcarpetas si organizaste varias tandas."
        )
        for widget, slot in (
            (self.recover, self.restore),
            (self.accept_batch, self.approve),
            (self.undo_organization, self.request_undo),
            (self.organize_button, self.request_organization),
        ):
            bottom.addWidget(widget)
            widget.clicked.connect(slot)
        self.secondary.extend(
            [
                self.audit,
                self.detail,
                self.recover,
                self.accept_batch,
                self.undo_organization,
                self.organize_button,
            ]
        )
        for button in self.findChildren(QPushButton):
            button.setAutoDefault(False)
        self.setStyleSheet("""
            QPushButton {padding:6px 10px; border-radius:6px; border:1px solid #77828f;}
            QPushButton:enabled:hover {border-color:#3aa98c;}
            QPushButton#primary:enabled {background:#13785e;color:white;}
            QListWidget::item:selected {background:#156d63;color:white;}
        """)
        self.browse.setObjectName("primary")
        self.run_button.setObjectName("primary")
        self.controls()

    def toggle_display(self):
        if self.worker or (not self.compact and self.selected() is None):
            return
        self.compact = not self.compact
        for widget in self.secondary:
            widget.setVisible(not self.compact)
        if self.compact:
            self.was_maximized = self.isMaximized()
            self.full_button.setText("Salir · Esc")
            self.showFullScreen()
        else:
            self.full_button.setText("Pantalla completa · F")
            if self.was_maximized:
                self.showMaximized()
            else:
                self.showNormal()
            self.timer.start(60)

    def pick_folder(self):
        path = QFileDialog.getExistingDirectory(
            self, "Elegir carpeta de fotografías", str(self.source or Path.home())
        )
        if not path:
            return
        if self.batch and self.batch.revision and not self.confirm_reset():
            return
        self.source = Path(path)
        self.folder.setText(path)
        self.timer.stop()
        self.listing.clear()
        self.icons.clear()
        self.batch = None
        self.last_choice = None
        self.summary.clear()
        self.update_counts()
        self.filters.setCurrentIndex(0)
        self.timing.clear()
        self.info.setText(
            "Pulsa Analizar fotos. Las sugerencias se incluyen hasta que decidas apartarlas."
        )
        if not volume.allowed(self.source):
            self.info.setText(volume.READ_ONLY)
        self.progress.reset()
        self.controls()

    def confirm_reset(self):
        return (
            QMessageBox.question(
                self,
                "Cambiar selección",
                "Se perderán las decisiones de esta sesión. ¿Continuar?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            == QMessageBox.Yes
        )

    def controls(self):
        idle = self.worker is None
        ready = idle and bool(self.batch and self.batch.complete)
        for w in (self.run_button, self.eyes, self.filters, self.listing):
            w.setEnabled(idle)
        row = self.selected()
        pair = bool(ready and self.other and row and row.status not in {"error", "pendiente"})
        self.only_left.setEnabled(pair)
        for shortcut in self.pair_keys:
            shortcut.setEnabled(pair)
        for key in ("P", "X", "U"):
            self.actions[key].setEnabled(
                ready
                and row is not None
                and row.status in {"conservar", "revisar", "apartar"}
                and not (key == "X" and row.status == "apartar" and not pair)
            )
        self.actions["Left"].setEnabled(idle and self.listing.currentRow() > 0)
        self.actions["Right"].setEnabled(
            idle and self.listing.currentRow() + 1 < self.listing.count()
        )
        self.browse.setEnabled(idle)
        self.recursive.setEnabled(idle and self.batch is None)
        self.run_button.setEnabled(idle and self.source is not None)
        self.full_button.setEnabled(idle and (self.compact or row is not None))
        self.more_pairs.setEnabled(idle)
        self.undo_button.setEnabled(ready and self.last_choice is not None)
        self.stop.setEnabled(not idle)
        self.recover.setEnabled(
            ready and self.selected() is not None and self.selected().status == "apartar"
        )
        self.accept_batch.setEnabled(ready and bool(self.batch.rows) and not current(self.batch))
        source = self.batch.root if self.batch else self.source
        writable = bool(source and volume.allowed(source))
        self.organize_button.setEnabled(writable and ready and current(self.batch))
        self.undo_organization.setEnabled(idle and writable)
        self.organize_button.setToolTip(
            volume.READ_ONLY
            if not writable
            else "Mover las apartadas y los errores dentro de cada tanda"
        )

    def selected(self):
        i = self.listing.currentRow()
        return self.visible[i] if i >= 0 and i < len(self.visible) else None

    def update_timing(self):
        if self.clock is not None:
            self.timing.setText(self.clock.text(monotonic()))

    def end_timing(self, state, count=None):
        if self.clock is not None:
            self.ticker.stop()
            self.timing.setText(self.clock.finish(monotonic(), state, count))
            self.clock = None

    def loaded(self, batch):
        if batch.complete:
            self.end_timing("Análisis listo", len(batch.rows))
            self.progress.setRange(0, 100)
            self.progress.setValue(100)
        else:
            self.end_timing("Cancelado")
        self.last_choice = None
        self.batch = batch
        self.index = {r.name: r for r in batch.rows}
        c = batch.counts
        if not batch.complete:
            self.info.setText("Análisis cancelado. Lote incompleto.")
        elif not batch.rows:
            self.info.setText("No se encontraron fotos JPG o JPEG.")
        elif c["revisar"]:
            self.info.setText("Las fotos de Revisar se incluyen hasta que decidas apartarlas.")
        elif c["apartar"]:
            self.info.setText("Comprueba las apartadas antes de aprobar. Puedes recuperarlas.")
        elif c["error"]:
            self.info.setText("Comprueba los archivos que no se pudieron leer.")
        else:
            self.info.setText("Todas las fotos están incluidas.")
        if not volume.allowed(batch.root):
            self.info.setText(volume.READ_ONLY)
        self.filters.setCurrentIndex(
            1 if c["revisar"] else 2 if c["apartar"] else 3 if c["error"] else 0
        )
        self.refresh()

    def update_counts(self):
        counts = self.batch.counts if self.batch else {}
        for i in range(self.filters.count()):
            name, status = self.filters.tabData(i)
            count = len(self.batch.rows) if self.batch and not status else counts.get(status, 0)
            self.filters.setTabText(i, f"{name} ({count})")
        if self.batch and self.batch.complete:
            self.summary.setText(f"Se quedan · {counts['conservar'] + counts['revisar']}")
        else:
            self.summary.clear()

    @staticmethod
    def status_label(row):
        return {
            "apartar": "Apartada · No exportadas",
            "conservar": "Incluida",
            "revisar": "En revisión · incluida",
            "error": "Error · Errores",
            "pendiente": "Sin analizar",
        }[row.status]

    def label_item(self, item, row):
        item.setText(f"{row.name}\n{self.status_label(row)}")
        item.setToolTip(item.text())
        item.setData(Qt.UserRole, row.status)

    def refresh(self, *_args, position=0):
        if not self.batch:
            return
        self.update_counts()
        f = self.filters.currentIndex()
        _, status = self.filters.tabData(f)
        self.visible = [r for r in self.batch.rows if not status or r.status == status]
        if (
            f == 0
            and self.listing.count() == len(self.visible)
            and getattr(self, "listed_batch", None) == id(self.batch)
            and getattr(self, "listed_filter", None) == 0
        ):
            for i, r in enumerate(self.visible):
                item = self.listing.item(i)
                if item.data(Qt.UserRole) != r.status:
                    self.label_item(item, r)
            self.listing.setCurrentRow(min(position, len(self.visible) - 1))
            self.compare()
            return
        self.listed_batch = id(self.batch)
        self.listed_filter = f
        self.listing.blockSignals(True)
        self.icons.clear()
        self.listing.clear()
        for r in self.visible:
            item = QListWidgetItem()
            self.label_item(item, r)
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
        other = None
        if row:
            partner = row.alternative or (
                row.evidence.get("candidate") if row.status == "revisar" else None
            )
            other = self.index.get(partner)
        if other and other.status not in {"revisar", "conservar"}:
            other = None
        for (caption, photo), r, title in zip(
            self.views,
            (row, other),
            ("Izquierda" if other else "Foto", "Derecha"),
            strict=True,
        ):
            caption.setTextFormat(Qt.PlainText)
            caption.setText(
                f"{title} · {Path(r.name).name} · {self.status_label(r)}" if r else title
            )
            if title == "Derecha":
                self.alternative_panel.setVisible(other is not None)
            photo.set_row(r)
        self.other = other
        self.only_left.setVisible(other is not None)
        self.actions["P"].setText("Mantener ambas · 2" if other else "Conservar · P")
        self.actions["X"].setText("Mantener derecha · 3" if other else "Apartar · X")
        self.actions["X"].setToolTip(
            "Mantener la derecha y apartar la izquierda"
            if other
            else "Mover a No exportadas al organizar"
        )
        self.actions["X"].setStyleSheet(
            "" if other else "QPushButton:enabled {background:#8b3438;color:white}"
        )
        if self.compact and row is None:
            self.toggle_display()
        message = "Sin fotos en este filtro."
        if row:
            reason = {
                "similar": "Toma casi idéntica",
                "parpadeo": "Parpadeo confirmado",
                "exacta": "Copia idéntica byte por byte",
            }.get(row.reason, row.reason)
            message = f"{row.status.upper()} · {reason}"
            if other:
                message += "\nElige qué fotos conservar: 1 izquierda · 2 ambas · 3 derecha"
            if self.audit.isChecked():
                message += "\n" + json.dumps(
                    {"análisis": self.batch.stats, "avisos": self.batch.warnings},
                    ensure_ascii=False,
                    indent=2,
                )
                message += "\n" + json.dumps(
                    {k: v for k, v in vars(row).items() if k != "item"},
                    ensure_ascii=False,
                    indent=2,
                )
        self.detail.setFixedHeight(105 if self.audit.isChecked() else 58)
        self.detail.setPlainText(message)
        self.controls()

    def move_photo(self, step):
        self.listing.setCurrentRow(self.listing.currentRow() + step)

    def remember(self, row, other=None):
        names = {row.name}
        if other:
            names.add(other.name)
        affected = [r for r in self.batch.rows if r.name in names or r.alternative in names]
        states = [
            (r, r.status, r.reason, r.alternative, r.restored, r.manual_exclusion) for r in affected
        ]
        self.last_choice = (row, self.filters.currentIndex(), states)

    def undo_choice(self):
        if not self.last_choice or self.worker:
            return
        row, f, states = self.last_choice
        self.last_choice = None
        for r, status, reason, alternative, restored, manual in states:
            r.change(status, reason, alternative)
            r.restored = restored
            r.manual_exclusion = manual
        invalidate(self.batch)
        self.filters.setCurrentIndex(f)
        self.refresh()
        self.listing.setCurrentRow(self.visible.index(row))
        self.info.setText(f"Decisión deshecha · {row.name}")

    def choose(self, status):
        row = self.selected()
        if self.worker or row is None:
            return
        i = self.listing.currentRow()
        following = self.visible[i + 1] if i + 1 < len(self.visible) else None
        other = self.other
        pair_decision = other is not None and status != "revisar"
        if pair_decision:
            following = next((r for r in self.visible[i + 1 :] if r is not other), None)
        self.remember(row, other)
        if pair_decision:
            keep = {"left": "left", "conservar": "both", "apartar": "right"}[status]
            changed = decide_pair(self.batch, row, other, keep)
        else:
            changed = decide(self.batch, row, status)
        if pair_decision and self.filters.currentIndex() == 0 and following is None:
            i = self.visible.index(other) if keep == "right" else i
        self.refresh(position=i)
        if following is not None:
            for j, candidate in enumerate(self.visible):
                if candidate is following:
                    self.listing.setCurrentRow(j)
                    break
        msg = f"{Path(row.name).name} · {row.reason}"
        if other and status != "revisar":
            msg = {
                "left": f"Se queda {row.name} · Apartada: {other.name}",
                "both": f"Se quedan ambas: {row.name} y {other.name}",
                "right": f"Se queda {other.name} · Apartada: {row.name}",
            }[keep]
        if changed:
            msg += " · Se recuperaron fotos que dependían de esta toma."
        if not self.visible:
            msg += " · Filtro completado."
        self.info.setText(msg)

    def restore(self):
        self.remember(self.selected())
        restore(self.batch, self.selected())
        self.refresh(position=self.listing.currentRow())
        self.info.setText("Foto recuperada. Comprueba los totales antes de aprobar.")

    def approve(self):
        try:
            approve(self.batch)
            c = self.batch.counts
            self.info.setText(
                f"Aprobado · Se quedan: {c['conservar'] + c['revisar']} · Apartadas: {c['apartar']}"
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
        self.worker.record.connect(self.confirmation_progress)
        self.worker.result.connect(callback)
        self.worker.failed.connect(self.failed_work)
        self.worker.finished.connect(self.finished_work)
        self.controls()
        self.worker.start()

    def confirmation_progress(self, details):
        if self.clock is not None:
            label, i, n = details
            self.clock.stage = f"{label} · Foto {i}/{n}"
            self.update_timing()

    def advance(self, i, n):
        if self.clock is not None:
            self.clock.advance(i, n, monotonic())
            self.update_timing()
        self.progress.setRange(0, 100)
        # Reservar el último tramo para la confirmación a resolución original.
        if self.clock is not None:
            total = max(1, n // 2)
            self.progress.setValue(
                10 * i // total if i <= total else 10 + 85 * (i - total) // total
            )
        else:
            self.progress.setValue(100 * i // max(n, 1))

    def finished_work(self):
        self.end_timing("Interrumpido")
        self.worker.deleteLater()
        self.worker = None
        self.progress.setRange(0, 100)
        self.controls()

    def run(self):
        if not self.source or self.worker:
            return
        if self.batch and self.batch.revision and not self.confirm_reset():
            return
        from raceframe.config import Config

        config = Config(recursive=self.recursive.isChecked(), device="auto")
        if self.batch:
            self.batch.complete = False
            self.batch.approval = None
        self.info.setText("Analizando en el equipo…")
        self.clock = AnalysisClock(monotonic())
        self.update_timing()
        self.ticker.start()
        self.start(
            analysis_job(
                self.source,
                self.weights,
                config,
                self.detector_factory,
                self.eyes.isChecked(),
                self.more_pairs.isChecked(),
            ),
            self.loaded,
        )

    def failed_work(self, message):
        if self.batch and not self.batch.complete:
            self.clear_analysis()
        self.info.setText(message)

    def clear_analysis(self):
        self.timer.stop()
        self.listing.clear()
        self.icons.clear()
        self.batch = None
        self.index = {}
        self.visible = []
        self.last_choice = None
        self.update_counts()
        self.filters.setCurrentIndex(0)
        self.compare()

    def request_organization(self):
        batch = self.batch
        if self.worker or not batch or not current(batch):
            return
        c = batch.counts
        if not c["apartar"] and not c["error"]:
            self.info.setText("No hay fotos que mover. Todas se quedan en su ubicación.")
            return
        message = (
            f"{batch.root}\n\n"
            f"Se quedan: {c['conservar'] + c['revisar']} (incluidas {c['revisar']} en revisión)\n"
            f"No exportadas: {c['apartar']}\nErrores: {c['error']}\n\n"
            "Se moverán los originales dentro de cada tanda. "
            "Podrás deshacerlo desde esta carpeta. ¿Organizar ahora?"
        )
        if (
            QMessageBox.question(
                self,
                "Organizar fotografías",
                message,
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            != QMessageBox.Yes
        ):
            return
        self.info.setText("Verificando y organizando las fotos…")
        self.start(
            lambda progress, record, cancel: organize(batch, cancel, progress), self.organized
        )

    def request_undo(self):
        if self.worker or not self.source:
            return
        root = self.source
        recursive = self.recursive.isChecked()
        try:
            plan = latest(root, recursive)
        except (ValueError, OSError) as exc:
            self.info.setText(str(exc))
            return
        if not plan:
            self.info.setText(
                "No hay organización pendiente aquí. Para varias tandas, incluye subcarpetas."
            )
            return
        message = (
            f"{root}\n\nRestaurar la última organización en {len(plan[1])} carpeta(s). "
            "No se sobrescribirá ningún archivo. Se cerrará la revisión actual. ¿Continuar?"
        )
        if (
            QMessageBox.question(
                self,
                "Deshacer organización",
                message,
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            != QMessageBox.Yes
        ):
            return
        self.info.setText("Restaurando los archivos a su ubicación original…")
        self.start(
            lambda progress, record, cancel: undo(root, recursive, cancel, progress, expected=plan),
            self.organized,
        )

    def organized(self, result):
        kept = None
        if self.batch and not result.restoring:
            c = self.batch.counts
            kept = c["conservar"] + c["revisar"]
        self.clear_analysis()
        title = "Restauración" if result.restoring else "Organización"
        state = "completa" if result.ok else "cancelada" if result.cancelled else "incompleta"
        self.info.setText(f"{title} {state} · {result.elapsed:.2f} s · {result.root}")
        if result.ok:
            self.progress.setRange(0, 100)
            self.progress.setValue(100)
        summary = (
            f"Restauradas: {result.moved}"
            if result.restoring
            else f"Seleccionadas: {kept} · Movidas a No exportadas: {result.counts['apartar']} · "
            f"Movidas a Errores: {result.counts['error']}"
        )
        self.summary.setText(summary)
        self.detail.setPlainText(
            ("Incidencias: " + str(len(result.failures)) + "\n" + "\n".join(result.failures))
            if result.failures
            else "Puedes volver a analizar esta carpeta o deshacer la última organización."
        )
        self.controls()

    def cancel(self):
        if self.worker:
            self.worker.cancel.set()

    def reject(self):
        if self.compact:
            self.toggle_display()
        elif self.worker:
            self.cancel()
        elif self.parent() is not None:
            super().reject()

    def closeEvent(self, event):
        if self.worker:
            self.cancel()
            event.ignore()
        elif (
            event.spontaneous() and self.batch and self.batch.revision and not self.confirm_reset()
        ):
            event.ignore()
        else:
            event.accept()
