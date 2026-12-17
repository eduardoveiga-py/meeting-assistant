from PySide6.QtCore import QObject, QTimer, Signal

from meeting_assistant.services.windows_audio import DefaultSessionProvider, SessionProvider


class JWLMediaDuckingService(QObject):
    """Monitors JW Library audio peak and emits ducking signals to mute the mic."""

    ducking_started = Signal()
    ducking_ended = Signal()

    def __init__(self, settings_provider, provider: SessionProvider | None = None) -> None:
        super().__init__()
        self.provider = provider or DefaultSessionProvider()
        self.settings_provider = settings_provider
        self._is_ducking = False
        self._silent_ticks = 0
        self._ducking_threshold = 0.002
        self._poll_ms = 200
        self._hold_ticks = 18  # 3.6 seconds hold prevents mic reopening between song stanzas/pauses

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._check_peak)

    def start(self):
        self._timer.start(self._poll_ms)

    def stop(self):
        self._timer.stop()
        if self._is_ducking:
            self._is_ducking = False
            self.ducking_ended.emit()

    def _check_peak(self):
        try:
            if not self.settings_provider().auto_mute_mic_for_jwl_media:
                if self._is_ducking:
                    self._is_ducking = False
                    self._silent_ticks = 0
                    self.ducking_ended.emit()
                return
            peak = 0.0
            for session in self.provider.sessions():
                if session.matches_jwl():
                    peak = max(peak, session.get_peak_value())


            if peak > self._ducking_threshold:
                self._silent_ticks = 0
                if not self._is_ducking:
                    self._is_ducking = True
                    self.ducking_started.emit()
            else:
                if self._is_ducking:
                    self._silent_ticks += 1
                    if self._silent_ticks >= self._hold_ticks:
                        self._is_ducking = False
                        self.ducking_ended.emit()
        except Exception as e:
            import sys
            print(f'DUCKING ERROR: {e}', file=sys.stderr)
