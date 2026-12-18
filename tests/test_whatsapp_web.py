"""Tests for isolated WhatsApp Web launcher, audio PID routing, settings, and UI behavior."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QApplication

from meeting_assistant.core.state import AppState
from meeting_assistant.services import app_audio_router, whatsapp_web
from meeting_assistant.services.meeting_launcher import MeetingLauncherService
from meeting_assistant.services.meeting_shutdown import MeetingShutdownService
from meeting_assistant.services.settings import AppSettings, SettingsService
from meeting_assistant.ui.main_window import MainWindow
from meeting_assistant.ui.settings_dialog import SettingsDialog


class _DummyCameraSession(QObject):
    changed = Signal()

    def __init__(self):
        super().__init__()
        self.supported = True
        self.state = "off"
        self.message = "Câmera desligada."
        self.start_count = 0
        self.stop_count = 0

    def start(self):
        self.start_count += 1
        self.state = "running"
        self.changed.emit()

    def stop(self):
        self.stop_count += 1
        self.state = "off"
        self.changed.emit()


def test_settings_roundtrip_whatsapp_web_fields(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    svc = SettingsService(path)
    original = AppSettings(
        whatsapp_mode="web",
        whatsapp_web_url="https://call.whatsapp.com/video/abc",
        whatsapp_browser_executable=r"C:\Program Files\Chromium\chrome.exe",
    )
    svc.save(original)
    loaded = svc.load()

    assert loaded.whatsapp_mode == "web"
    assert loaded.whatsapp_web_url == "https://call.whatsapp.com/video/abc"
    assert loaded.whatsapp_browser_executable == r"C:\Program Files\Chromium\chrome.exe"

    # Invalid whatsapp_mode falls back to desktop safely
    raw = json.loads(path.read_text(encoding="utf-8"))
    raw["whatsapp_mode"] = "invalid_mode"
    path.write_text(json.dumps(raw), encoding="utf-8")
    assert svc.load().whatsapp_mode == "desktop"


def test_normalize_whatsapp_web_url() -> None:
    assert whatsapp_web.normalize_whatsapp_web_url("") == "https://web.whatsapp.com"
    assert (
        whatsapp_web.normalize_whatsapp_web_url("web.whatsapp.com")
        == "https://web.whatsapp.com"
    )
    assert (
        whatsapp_web.normalize_whatsapp_web_url("call.whatsapp.com/video/123")
        == "https://call.whatsapp.com/video/123"
    )
    assert (
        whatsapp_web.normalize_whatsapp_web_url("https://web.whatsapp.com")
        == "https://web.whatsapp.com"
    )
    assert whatsapp_web.normalize_whatsapp_web_url("not a url") == "https://web.whatsapp.com"


def test_ensure_whatsapp_web_permissions_seeds_mic_and_camera(tmp_path: Path) -> None:
    prefs_dir = tmp_path / "Default"
    prefs_dir.mkdir(parents=True)
    prefs_path = prefs_dir / "Preferences"
    prefs_path.write_text(json.dumps({"custom_flag": True}), encoding="utf-8")

    whatsapp_web.ensure_whatsapp_web_permissions(tmp_path)
    saved = json.loads(prefs_path.read_text(encoding="utf-8"))

    assert saved["custom_flag"] is True
    exceptions = saved["profile"]["content_settings"]["exceptions"]
    for media_key in ("media_stream_mic", "media_stream_camera", "notifications"):
        assert exceptions[media_key]["https://web.whatsapp.com:443,*"] == {"setting": 1}
        assert exceptions[media_key]["https://call.whatsapp.com:443,*"] == {"setting": 1}


def test_find_whatsapp_web_pids_isolates_dedicated_profile(monkeypatch, tmp_path: Path) -> None:
    profile = tmp_path / "WhatsAppWebProfile"
    fake_procs = [
        SimpleNamespace(info={"pid": 100, "ppid": 1, "cmdline": ["msedge.exe"]}),
        SimpleNamespace(
            info={
                "pid": 200,
                "ppid": 1,
                "cmdline": ["msedge.exe", f"--user-data-dir={profile}", "--app=https://web.whatsapp.com"],
            }
        ),
        SimpleNamespace(
            info={
                "pid": 201,
                "ppid": 200,
                "cmdline": [
                    "msedge.exe",
                    "--type=utility",
                    "--utility-sub-type=audio.mojom.AudioService",
                ],
            }
        ),
        SimpleNamespace(info={"pid": 202, "ppid": 201, "cmdline": ["msedge.exe", "--type=renderer"]}),
        SimpleNamespace(info={"pid": 300, "ppid": 100, "cmdline": ["msedge.exe", "--type=renderer"]}),
    ]
    monkeypatch.setattr(whatsapp_web.sys, "platform", "win32")
    monkeypatch.setattr(whatsapp_web.psutil, "process_iter", lambda _attrs: fake_procs)

    pids = whatsapp_web.find_whatsapp_web_pids(profile)
    assert pids == [200, 201, 202]
    assert 100 not in pids
    assert 300 not in pids


def test_launch_whatsapp_web_invokes_app_mode_and_is_idempotent(monkeypatch, tmp_path: Path) -> None:
    browser_exe = tmp_path / "chrome.exe"
    browser_exe.write_text("", encoding="utf-8")
    profile = tmp_path / "WhatsAppWebProfile"

    monkeypatch.setattr(whatsapp_web.sys, "platform", "win32")
    monkeypatch.setattr(whatsapp_web, "whatsapp_web_profile_dir", lambda: profile)
    monkeypatch.setattr(whatsapp_web, "find_whatsapp_browser", lambda _cfg="": browser_exe)
    monkeypatch.setattr(whatsapp_web, "find_whatsapp_web_pids", lambda _p=None: [])

    spawned: list[list[str]] = []
    monkeypatch.setattr(
        whatsapp_web.subprocess,
        "Popen",
        lambda args, **_kw: spawned.append(args),
    )

    settings = AppSettings(whatsapp_mode="web", whatsapp_web_url="https://web.whatsapp.com")
    ok, msg = whatsapp_web.launch_whatsapp_web(settings)
    assert ok is True
    assert "chrome.exe" in msg
    assert len(spawned) == 1
    assert f"--user-data-dir={profile}" in spawned[0]
    assert "--app=https://web.whatsapp.com" in spawned[0]

    # When already open, never spawn a second window
    monkeypatch.setattr(whatsapp_web, "find_whatsapp_web_pids", lambda _p=None: [555])
    ok2, msg2 = whatsapp_web.launch_whatsapp_web(settings)
    assert ok2 is True
    assert "já está aberto" in msg2
    assert len(spawned) == 1


def test_find_app_audio_pids_includes_whatsapp_web(monkeypatch) -> None:
    import psutil

    monkeypatch.setattr(psutil, "process_iter", lambda _attrs: [])
    monkeypatch.setattr(app_audio_router, "get_active_sessions_for_app", lambda _app: [])
    monkeypatch.setattr(whatsapp_web, "find_whatsapp_web_pids", lambda _p=None: [4100, 4101])

    pids = app_audio_router.find_app_audio_pids("WhatsApp.exe")
    assert pids == [4100, 4101]


def test_meeting_launcher_branches_on_whatsapp_mode(monkeypatch) -> None:
    monkeypatch.setattr(
        MeetingLauncherService,
        "_process_snapshot",
        staticmethod(lambda: {}),
    )

    # Mock OBS and JWL as already running? Easier: mock launcher helpers so _run completes fast
    opened_uris: list[str] = []
    launched_web: list[bool] = []
    monkeypatch.setattr(
        MeetingLauncherService,
        "_open_uri",
        staticmethod(lambda uri: opened_uris.append(uri) or True),
    )
    monkeypatch.setattr(
        MeetingLauncherService,
        "_launch_jwl",
        staticmethod(lambda: False),
    )
    monkeypatch.setattr(
        MeetingLauncherService,
        "_launch_obs",
        staticmethod(lambda _exe="": False),
    )
    monkeypatch.setattr(
        MeetingLauncherService,
        "_launch_zoom",
        staticmethod(lambda _exe="": False),
    )
    monkeypatch.setattr(
        whatsapp_web,
        "launch_whatsapp_web",
        lambda _s: launched_web.append(True) or (True, "WhatsApp Web aberto em msedge.exe."),
    )
    monkeypatch.setattr(
        app_audio_router,
        "ensure_safe_windows_defaults_and_routes",
        lambda: {},
    )

    settings = AppSettings(whatsapp_enabled=True, whatsapp_mode="web")
    svc = MeetingLauncherService(lambda: settings)
    summaries = []
    svc.finished.connect(summaries.append)
    # Speed up the trailing monitoring loop cleanly
    svc._cancel.set()
    # Run with uncancelled launch step? Verify direct cancel isn't set during launch
    # Instead, patch time.monotonic to finish the loop cleanly after 1 iteration
    ticks = iter([0.0, 0.0, 99.0])
    monkeypatch.setattr(
        "meeting_assistant.services.meeting_launcher.time.monotonic",
        lambda: next(ticks, 99.0),
    )
    svc._cancel.clear()
    svc._run()

    assert launched_web == [True]
    assert "whatsapp://" not in opened_uris


def test_meeting_shutdown_closes_only_isolated_whatsapp_web(monkeypatch) -> None:
    isolated_win = SimpleNamespace(
        hwnd=101,
        pid=9001,
        process="msedge.exe",
        title="WhatsApp",
        class_name="Chrome_WidgetWin_1",
        visible=True,
        meeting_controls=False,
    )
    personal_win = SimpleNamespace(
        hwnd=102,
        pid=8001,
        process="msedge.exe",
        title="Gmail — Pessoal",
        class_name="Chrome_WidgetWin_1",
        visible=True,
        meeting_controls=False,
    )

    backend = MagicMock()
    backend.windows.return_value = [isolated_win, personal_win]
    backend.monitors.return_value = [{"primary": True, "work": (0, 0, 1920, 1040)}]
    backend.same_process.return_value = False

    monkeypatch.setattr(whatsapp_web, "find_whatsapp_web_pids", lambda _p=None: [9001])

    svc = MeetingShutdownService(backend=backend, timeout=0.1)
    results = []
    svc.finished.connect(results.append)
    svc._run()

    closed_hwnds = [call.args[0].hwnd for call in backend.close.call_args_list]
    assert closed_hwnds == [101]
    assert results and "WhatsApp Web" in results[0].requested


def test_settings_dialog_whatsapp_web_roundtrip() -> None:
    app = QApplication.instance() or QApplication([])
    settings = AppSettings(
        whatsapp_mode="web",
        whatsapp_web_url="https://web.whatsapp.com",
        whatsapp_browser_executable=r"C:\Chromium\chrome.exe",
    )
    dlg = SettingsDialog(settings, available_scenes=[], available_displays=[])
    try:
        assert dlg.whatsapp_mode_combo.currentData() == "web"
        assert dlg.whatsapp_web_url_edit.isEnabled() is True
        assert dlg.whatsapp_browser_edit.isEnabled() is True

        desktop_idx = dlg.whatsapp_mode_combo.findData("desktop")
        dlg.whatsapp_mode_combo.setCurrentIndex(desktop_idx)
        app.processEvents()
        assert dlg.whatsapp_web_url_edit.isEnabled() is False

        web_idx = dlg.whatsapp_mode_combo.findData("web")
        dlg.whatsapp_mode_combo.setCurrentIndex(web_idx)
        dlg.whatsapp_web_url_edit.setText("https://call.whatsapp.com/video/xyz")
        target = AppSettings()
        dlg.apply_to(target)
        assert target.whatsapp_mode == "web"
        assert target.whatsapp_web_url == "https://call.whatsapp.com/video/xyz"
        assert target.whatsapp_browser_executable == r"C:\Chromium\chrome.exe"
    finally:
        dlg.close()


def test_main_window_skips_native_camera_in_whatsapp_web_mode() -> None:
    app = QApplication.instance() or QApplication([])
    camera = _DummyCameraSession()
    services = [MagicMock() for _ in range(7)]
    services[1].active = False
    services[1].returning = False
    services[2].snapshot.return_value = []
    services[3].snapshot.return_value = []
    services[6].active = False
    services[6].returning = False
    settings = AppSettings(whatsapp_enabled=True, whatsapp_mode="web")
    win = MainWindow(AppState(), settings, *services, camera_session=camera)
    win.settings_service = MagicMock()
    try:
        win._auto_start_camera()
        app.processEvents()
        assert camera.start_count == 0
        assert "OBS Virtual Cam (Web)" in win.camera_button.text()
        assert win.camera_button.isEnabled() is False
    finally:
        win.close()
