from adapter.ui.UIView import UIView


class TimerHandler:
    """Verwaltet den Countdown-Timer für Zeitlimit-Spiele."""

    def __init__(self, view: UIView):
        """Initalisiert den Time Handler

        Args:
            view: Die View des Spiels
        """
        self._remaining: float = 0.0
        self._view = view
        self._after_id = None
        self._current_time: float = 0.0
        self._max_time: float = 0.0
        self._on_abgelaufen = None

    @property
    def remaining_time(self) -> float:
        """Gibt die verbleibende Zeit in Sekunden zurück."""
        return max(0.0, round(self._max_time - self._current_time, 1))

    def starten(self, ms_sekunden: float, on_abgelaufen) -> None:
        """Startet den Countdown-Timer.

        Args:
            sekunden: Startzeit in Sekunden.
            on_abgelaufen: Callback wenn die Zeit abgelaufen ist.
        """
        self.stop()
        self._max_time = float(ms_sekunden)
        self._current_time = 0.0
        self._on_abgelaufen = on_abgelaufen
        self._tick()

    def pause(self) -> None:
        """Pausiert den Timer, behält die verbleibende Zeit."""

        if self._after_id is not None:
            self._view.root.after_cancel(self._after_id)
            self._after_id = None

    def resume(self) -> None:
        if self._current_time > 0 and self._on_abgelaufen is not None:
            self._tick()

    def stop(self) -> None:
        """Stoppt den Timer falls aktiv."""
        if self._after_id is not None:
            self._view.root.after_cancel(self._after_id)
            self._after_id = None

    def reset(self) -> None:
        """Stoppt den Timer und setzt die Zeit zurück."""
        self.stop()
        self._current_time = 0.0
        self._max_time = 0.0
        self._on_abgelaufen = None

    def _tick(self) -> None:
        """Interner Timer-Tick: aktualisiert UI alle 100ms und prüft Limit."""
        if self._current_time < self._max_time:
            if hasattr(self._view, "lbl_timer") and self._view.lbl_timer is not None:
                self._view.lbl_timer.config(
                    text=f"{self._current_time:.1f}s / {self._max_time:.1f}s"
                )

            if hasattr(self._view, "update_timer"):
                self._view.update_timer(self.remaining_time)

            self._farbe_aktualisieren()

            self._current_time = round(self._current_time + 0.1, 1)

            self._after_id = self._view.root.after(100, self._tick)
        else:
            self._after_id = None
            if hasattr(self._view, "lbl_timer") and self._view.lbl_timer is not None:
                self._view.lbl_timer.config(
                    text=f"{self._current_time:.1f}s / {self._max_time:.1f}s"
                )

            if self._on_abgelaufen and callable(self._on_abgelaufen):
                self._on_abgelaufen()

    def _farbe_aktualisieren(self) -> None:
        """Aktualisiert die Timer-Farbe basierend auf der verbleibenden Zeit."""
        if not hasattr(self._view, "lbl_timer") or self._view.lbl_timer is None:
            return

        left_time = self.remaining_time
        if left_time <= 5.0:
            self._view.lbl_timer.config(fg="#ef4444")
        elif left_time <= 10.0:
            self._view.lbl_timer.config(fg="#f59e0b")
        else:
            self._view.lbl_timer.config(fg="#ffffff")
