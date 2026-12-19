"""Decisiones locales. Los descriptores visuales solo viven en la ventana activa."""

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from uuid import uuid4

from raceframe.core.models import InputImage


@dataclass
class Row:
    name: str
    item: InputImage | None = None
    status: str = "conservar"
    sha: str = ""
    size: tuple[int, int] = (0, 0)
    analysis_size: tuple[int, int] | None = None
    time: float | None = None
    reason: str = ""
    alternative: str | None = None
    people: list = field(default_factory=list)
    history: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    restored: bool = False
    manual_exclusion: bool = False
    evidence: dict = field(default_factory=dict)

    protected: bool = False

    @property
    def comparable(self):
        return self.status == "conservar" and not self.protected

    def protect(self, reason):
        self.protected = True
        self.warnings.append(reason)
        self.change("conservar", reason)

    def change(self, status, reason="", alternative=None):
        self.manual_exclusion = False
        self.status, self.reason, self.alternative = status, reason, alternative
        self.history.append((status, reason, alternative))

    def reject(self, other, reason):
        if not self.restored:
            self.change("apartar", reason, other.name)


@dataclass
class Batch:
    root: Path
    rows: list[Row]
    complete: bool = False
    revision: int = 0
    approval: tuple | None = None
    job: str = field(default_factory=lambda: uuid4().hex)
    stats: dict = field(default_factory=dict)
    parameters: dict = field(default_factory=dict)
    warnings: list = field(default_factory=list)

    @property
    def counts(self):
        return Counter(r.status for r in self.rows)
