"""Medición de la lectura y comparación sin duplicar el número de fotos."""

from dataclasses import dataclass
from math import ceil


def duration(seconds: float) -> str:
    minutes, seconds_int = divmod(int(max(0, seconds)), 60)
    hours, minutes = divmod(minutes, 60)
    return (f"{hours}:" if hours else "") + f"{minutes:02}:{seconds_int:02}"


def speed(value: float) -> str:
    return f"{value:.1f} fotos/s".replace(".", ",")


@dataclass
class AnalysisClock:
    started: float
    comparison: float | None = None
    total: int = 0
    steps: int = 0
    stage: str = ""

    def advance(self, steps: int, maximum: int, now: float):
        self.total = maximum // 2
        self.steps = steps
        if self.total and steps >= self.total and self.comparison is None:
            self.comparison = now

    def text(self, now: float) -> str:
        elapsed = duration(now - self.started)
        if self.stage:
            return f"{self.stage}   ·   Transcurrido {elapsed}"
        if not self.total:
            return f"Preparando análisis   ·   Transcurrido {elapsed}"
        if self.comparison is None:
            return f"Leyendo {self.steps}/{self.total} fotos   ·   Transcurrido {elapsed}"
        done = self.steps - self.total
        interval = now - self.comparison
        line = f"Analizando {done}/{self.total} fotos   ·   Transcurrido {elapsed}"
        if done == self.total:
            return line + "   ·   Finalizando…"
        if done < 3 or interval < 1:
            return line + "   ·   Calculando tiempo restante…"
        rate = done / interval
        remaining = duration(ceil((self.total - done) / rate))
        return f"{line}   ·   {speed(rate)}   ·   Restante de comparación {remaining}"

    def finish(self, now: float, state: str, count: int | None = None) -> str:
        elapsed = max(now - self.started, 0)
        if count is None:
            return f"{state}   ·   Transcurrido {duration(elapsed)}"
        total = duration(elapsed) if elapsed >= 1 else "< 1 s"
        line = f"{state}   ·   {count}/{count} fotos   ·   Tiempo total {total}"
        if count and elapsed > 0:
            line += f"   ·   Promedio {speed(count / elapsed)}"
        return line
