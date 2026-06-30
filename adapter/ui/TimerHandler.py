from adapter.ui.UIView import UIView


class TimerHandler:
    """Verwaltet den Countdown-Timer für Zeitlimit-Spiele."""

    def __init__(self, view: UIView):
        self._view = view
        self._after_id = None
        self._remaining: int = 0
        self._on_abgelaufen = None

    @property
    def remaining_time(self) -> int:
        """Gibt die verbleibende Zeit in Sekunden zurück."""
        return self._remaining

    def starten(self, sekunden: int, on_abgelaufen) -> None:
        """Startet den Countdown-Timer.

        Args:
            sekunden: Startzeit in Sekunden.
            on_abgelaufen: Callback wenn die Zeit abgelaufen ist.
        """
        self.stop()
        self._remaining = sekunden
        self._on_abgelaufen = on_abgelaufen
        self._tick()

    def stop(self) -> None:
        """Stoppt den Timer falls aktiv."""
        if self._after_id is not None:
            self._view.root.after_cancel(self._after_id)
            self._after_id = None

    def reset(self) -> None:
        """Stoppt den Timer und setzt die Zeit zurück."""
        self.stop()
        self._remaining = 0
        self._on_abgelaufen = None

    def _tick(self) -> None:
        """Interner Timer-Tick: aktualisiert UI und prüft Ablauf."""
        if self._remaining > 0:
            self._remaining -= 1
            self._view.update_timer(self._remaining)
            self._farbe_aktualisieren()
            self._after_id = self._view.root.after(1000, self._tick)
        else:
            self._after_id = None
            if self._on_abgelaufen:
                self._on_abgelaufen()

    def _farbe_aktualisieren(self) -> None:
        """Aktualisiert die Timer-Farbe basierend auf der verbleibenden Zeit."""
        if not hasattr(self._view, "lbl_timer") or self._view.lbl_timer is None:
            return
        if self._remaining <= 10:
            self._view.lbl_timer.config(fg="#ef4444")
        elif self._remaining <= 15:
            self._view.lbl_timer.config(fg="#f59e0b")
        else:
            self._view.lbl_timer.config(fg="#ffffff")
