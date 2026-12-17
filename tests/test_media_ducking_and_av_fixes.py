"""Regression tests for INC-044 field fixes:
1. Official human-readable device renaming (no snake_case slugs) and slug recovery.
2. Shared AudioDG SysFx=0 preservation on virtual cables and USB PnP devices.
3. JWLMediaDuckingService + _PycawSession._ctl.QueryInterface(IAudioMeterInformation) peak reading.
4. OBS _ducking_mute handling both managed and extra unmuted hardware mic inputs.
"""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock

from meeting_assistant.services.media_ducking import JWLMediaDuckingService
from meeting_assistant.services.obs_audio import MIC, MIC_KIND, run_audio_task
from meeting_assistant.services.settings import AppSettings
from meeting_assistant.services.windows_audio import FakeAudioSession, FakeSessionProvider, _PycawSession
from meeting_assistant.services.windows_core_audio import (
    ALL_PROJECT_ROLES,
    DEVICE_STATE_ACTIVE,
    ROLE_MESA_IN,
    ROLE_SLUG_MAP,
    ROLE_V_MIC_ZOOM,
    ROLE_V_OUT_WAPP,
    AudioEndpoint,
    identify_endpoint_role,
    map_project_roles,
)
from meeting_assistant.services.windows_transmission_optimizer import (
    _needs_shared_sysfx,
    check_sample_rates,
    generate_os_optimization_script,
)


def test_identify_endpoint_role_recovers_devices_renamed_to_slugs():
    ep_wapp = AudioEndpoint(
        id="{0.0.0.00000000}.{11111111-1111-1111-1111-111111111111}",
        friendly_name="v_out_wapp (VB-Audio Virtual Cable B)",
        desc="v_out_wapp",
        interface_name="VB-Audio Virtual Cable B",
        flow="eRender",
        state=DEVICE_STATE_ACTIVE,
        sample_rate_hz=48000,
    )
    ep_mesa = AudioEndpoint(
        id="{0.0.1.00000000}.{22222222-2222-2222-2222-222222222222}",
        friendly_name="mesa_in (4- USB PnP Sound Device)",
        desc="mesa_in",
        interface_name="4- USB PnP Sound Device",
        flow="eCapture",
        state=DEVICE_STATE_ACTIVE,
        sample_rate_hz=48000,
    )
    assert identify_endpoint_role(ep_wapp) == ROLE_V_OUT_WAPP
    assert identify_endpoint_role(ep_mesa) == ROLE_MESA_IN


def test_rename_action_never_uses_snake_case_slugs(monkeypatch):
    from meeting_assistant.ui.av_setup_dialog import AVSetupWindow

    eps = [
        AudioEndpoint(
            id="{0.0.0.00000000}.{11111111-1111-1111-1111-111111111111}",
            friendly_name="v_out_wapp (VB-Audio Virtual Cable B)",
            desc="v_out_wapp",
            interface_name="VB-Audio Virtual Cable B",
            flow="eRender",
            state=DEVICE_STATE_ACTIVE,
            sample_rate_hz=48000,
        ),
        AudioEndpoint(
            id="{0.0.1.00000000}.{33333333-3333-3333-3333-333333333333}",
            friendly_name="v_mic_zoom (VB-Audio Virtual Cable A)",
            desc="v_mic_zoom",
            interface_name="VB-Audio Virtual Cable A",
            flow="eCapture",
            state=DEVICE_STATE_ACTIVE,
            sample_rate_hz=48000,
        ),
    ]
    roles = map_project_roles(eps)
    captured = {}

    def _fake_apply(renames, disables, restart_audiosrv=False):
        captured["renames"] = dict(renames)
        return True, "OK"

    monkeypatch.setattr("meeting_assistant.ui.av_setup_dialog.enumerate_endpoints", lambda: eps)
    monkeypatch.setattr("meeting_assistant.ui.av_setup_dialog.map_project_roles", lambda _: roles)
    monkeypatch.setattr("meeting_assistant.ui.av_setup_dialog.apply_device_modifications", _fake_apply)
    monkeypatch.setattr("meeting_assistant.ui.av_setup_dialog.QMessageBox.information", lambda *a: None)

    win = AVSetupWindow(auto_refresh=False)
    try:
        win.refresh_audio_devices(blocking=True)
        win._on_rename_devices_clicked(blocking=True)
        assert captured["renames"] == {
            eps[0].id: ROLE_V_OUT_WAPP,
            eps[1].id: ROLE_V_MIC_ZOOM,
        }
        assert all(val in ALL_PROJECT_ROLES for val in captured["renames"].values())
        assert all(val not in ROLE_SLUG_MAP for val in captured["renames"].values())
    finally:
        win.close()


def test_shared_sysfx_preserved_on_virtual_cables_and_usb_pnp():
    assert _needs_shared_sysfx("VB-Audio Virtual Cable A", "V-MIC Zoom (Captação)") is True
    assert _needs_shared_sysfx("4- USB PnP Sound Device", "Mesa de Som (Entrada USB)") is True
    assert _needs_shared_sysfx("Realtek(R) Audio", "Alto-falantes") is False

    script = generate_os_optimization_script()
    assert "$fxVal = 0" in script
    assert "vb-audio|virtual cable|cable" in script


def test_check_sample_rates_ignores_disabled_endpoints(monkeypatch):
    eps = [
        AudioEndpoint("id1", "Active Cable", "V-MIC Zoom", "VB-Audio", "eCapture", 1, 48000),
        AudioEndpoint("id2", "Disabled Onboard", "Microfone", "Realtek", "eCapture", 268435457, 44100),
    ]
    monkeypatch.setattr(
        "meeting_assistant.services.windows_transmission_optimizer.enumerate_endpoints", lambda: eps
    )
    status = check_sample_rates()
    assert status.is_optimal is True


def test_pycaw_session_get_peak_value_uses_ctl_query_interface():
    """pycaw 20240210 AudioSession lacks .AudioMeterInformation; must query _ctl."""
    fake_meter = SimpleNamespace(GetPeakValue=lambda: 0.42)
    fake_ctl = MagicMock()
    fake_ctl.QueryInterface.return_value = fake_meter
    raw_session = SimpleNamespace(
        Process=SimpleNamespace(name=lambda: "JWLibrary.exe", pid=999),
        DisplayName="JW Library",
        Identifier="jwl",
        _ctl=fake_ctl,
    )
    assert not hasattr(raw_session, "AudioMeterInformation")
    wrapped = _PycawSession(raw_session)
    assert wrapped.matches_jwl() is True
    assert abs(wrapped.get_peak_value() - 0.42) < 1e-6


def test_jwl_media_ducking_mutes_on_video_or_song_not_image_and_holds_pauses():
    jwl = FakeAudioSession("jwl-1", whatsapp=False)
    jwl.jwl = True
    jwl.peak_value = 0.0  # Static image -> 0 peak
    provider = FakeSessionProvider([jwl])
    settings = AppSettings(auto_mute_mic_for_jwl_media=True)
    service = JWLMediaDuckingService(lambda: settings, provider=provider)

    events = []
    service.ducking_started.connect(lambda: events.append("start"))
    service.ducking_ended.connect(lambda: events.append("end"))

    # Static image produces no audio -> never mutes mic
    service._check_peak()
    assert events == []

    # Song/video starts playing
    jwl.peak_value = 0.25
    service._check_peak()
    assert events == ["start"]

    # Brief 2s pause between song stanzas (10 ticks < 18 hold ticks) -> stays muted
    jwl.peak_value = 0.0
    for _ in range(10):
        service._check_peak()
    assert events == ["start"]

    # Video/song truly ends (remaining 8 ticks reach 18) -> unmutes mic
    for _ in range(8):
        service._check_peak()
    assert events == ["start", "end"]


def test_obs_ducking_mutes_managed_and_extra_unmuted_hardware_mics_only():
    state = {
        MIC: True,  # managed source (even if muted/unmuted, ducking controls MIC)
        "Mic Pessoal Aberto": False,
        "Mic Pessoal Fechado": True,
    }
    kinds = {
        MIC: MIC_KIND,
        "Mic Pessoal Aberto": MIC_KIND,
        "Mic Pessoal Fechado": MIC_KIND,
    }

    class Client:
        def send(self, req, data=None, raw=True):
            if req == "GetInputList":
                return {"inputs": [{"inputName": k, "inputKind": v} for k, v in kinds.items()]}
            if req == "GetInputMute":
                return {"inputMuted": state[data["inputName"]]}
            if req == "SetInputMute":
                state[data["inputName"]] = data["inputMuted"]
                return {}
            raise AssertionError(req)

    client = Client()
    state[MIC] = False
    run_audio_task(client, "ducking_start", {})
    assert state[MIC] is True
    assert state["Mic Pessoal Aberto"] is True
    assert state["Mic Pessoal Fechado"] is True

    run_audio_task(client, "ducking_end", {})
    assert state[MIC] is False
    assert state["Mic Pessoal Aberto"] is False
    # Manually muted mic must remain muted!
    assert state["Mic Pessoal Fechado"] is True


def test_pycaw_sessions_discovers_whatsapp_across_non_default_endpoints_and_child_pids(monkeypatch):
    import sys
    from types import ModuleType

    from meeting_assistant.services import windows_audio as wa

    fake_ep_session = SimpleNamespace(
        Process=SimpleNamespace(name=lambda: "msedgewebview2.exe", pid=4321),
        DisplayName="",
        Identifier="webview-audio",
        InstanceIdentifier="inst-1",
    )

    class FakeSessionEnum:
        def GetCount(self):
            return 1

        def GetSession(self, _idx):
            return fake_ep_session

    class FakeMgr:
        def GetSessionEnumerator(self):
            return FakeSessionEnum()

    class FakeCtl:
        def QueryInterface(self, _iid):
            return fake_ep_session

    class FakeRawEnum:
        def GetCount(self):
            return 1

        def GetSession(self, _idx):
            return FakeCtl()

    class FakeMgrReal:
        def GetSessionEnumerator(self):
            return FakeRawEnum()

    class FakeEndpoint:
        def GetId(self):
            return "{0.0.0.00000000}.{22222222-0000-0000-0000-000000000001}"

        def Activate(self, _iid, _clsctx, _none):
            return SimpleNamespace(QueryInterface=lambda _target: FakeMgrReal())

    class FakeCollection:
        def GetCount(self):
            return 1

        def Item(self, _idx):
            return FakeEndpoint()

    class FakeEnumerator:
        def EnumAudioEndpoints(self, flow, state):
            assert flow == 0 and state == 1
            return FakeCollection()

    fake_pycaw_mod = ModuleType("pycaw.pycaw")
    fake_pycaw_mod.AudioSession = lambda ctl: ctl
    fake_pycaw_mod.IAudioSessionControl2 = object()
    fake_pycaw_mod.IAudioSessionManager2 = SimpleNamespace(_iid_="iid-mgr")
    fake_pycaw_mod.AudioUtilities = SimpleNamespace(
        GetDeviceEnumerator=lambda: FakeEnumerator(),
        GetAllSessions=lambda: [],
    )
    fake_pycaw_pkg = ModuleType("pycaw")
    fake_pycaw_pkg.__path__ = []
    monkeypatch.setitem(sys.modules, "pycaw", fake_pycaw_pkg)
    monkeypatch.setitem(sys.modules, "pycaw.pycaw", fake_pycaw_mod)
    monkeypatch.setitem(
        sys.modules,
        "pythoncom",
        SimpleNamespace(CoInitialize=lambda: None, CoUninitialize=lambda: None),
    )
    monkeypatch.setitem(sys.modules, "comtypes", SimpleNamespace(CLSCTX_ALL=23))
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(
        "meeting_assistant.services.app_audio_router.find_app_audio_pids",
        lambda app: [4321] if "whatsapp" in app.casefold() else [],
    )

    sessions = wa.pycaw_sessions()
    assert len(sessions) == 1
    assert sessions[0].matches_whatsapp() is True


def test_underscore_v_out_cables_accepted_and_missing_audio_monitor_plugin_explained(monkeypatch):
    import pytest

    from meeting_assistant.services.audio_routes import WHATSAPP_MONITOR, ensure_filter, validate_route

    class StubObs:
        def send(self, req, data=None, raw=True):
            if req == "GetSourceFilterList":
                return {"filters": []}
            if req == "CreateSourceFilter":
                raise RuntimeError("Invalid filterKind audio_monitor")
            raise AssertionError(req)

    monkeypatch.setattr(
        "meeting_assistant.services.audio_routes.monitoring_device",
        lambda _: {"monitorDeviceId": "zoom-vout", "monitorDeviceName": "v_out_zoom"},
    )
    monkeypatch.setattr(
        "meeting_assistant.services.audio_routes.virtual_outputs",
        lambda: [
            {"itemName": "v_out_zoom", "itemValue": "zoom-vout"},
            {"itemName": "v_out_wapp", "itemValue": "wapp-vout"},
        ],
    )
    assert validate_route(
        StubObs(),
        {
            "profile": "whatsapp_zoom",
            "whatsapp_device": "wapp-vout",
            "applications": {"Zoom": "Meeting:class:Zoom.exe"},
            "gains_db": {},
        },
    ) == ("whatsapp_zoom", "wapp-vout")

    with pytest.raises(ValueError, match="Plugin Audio Monitor não encontrado"):
        ensure_filter(StubObs(), "Meeting Assistant - Mesa", WHATSAPP_MONITOR, "audio_monitor", {})


def test_obs_audio_activate_validation_failure_preserves_live_unmuted_route(monkeypatch):
    import pytest
    from test_obs_audio import FakeObs, selection

    from meeting_assistant.services.obs_audio import MONITOR, activate, app_name, prepare

    obs = FakeObs()
    monkeypatch.setattr(
        "meeting_assistant.services.audio_routes.monitoring_device",
        lambda _: {"monitorDeviceId": "cable", "monitorDeviceName": "CABLE-A Input"},
    )
    prepare(obs)
    activate(obs, selection())
    assert obs.sources[MIC]["mute"] is False
    assert obs.sources[MIC]["monitor"] == MONITOR
    assert obs.sources[app_name("JW Library")]["mute"] is False

    # Now attempt an invalid activation (e.g. confirmation unchecked): live audio must stay unmuted!
    with pytest.raises(ValueError):
        activate(obs, selection() | {"routing_confirmed": False})
    assert obs.sources[MIC]["mute"] is False
    assert obs.sources[MIC]["monitor"] == MONITOR
    assert obs.sources[app_name("JW Library")]["mute"] is False


def test_audio_setup_apply_recommended_standard_picks_real_windows_and_persists_defaults(
    monkeypatch, tmp_path
):
    from PySide6.QtWidgets import QApplication
    from test_audio_ui_shortcuts import Controller

    from meeting_assistant.services.obs_audio import SOURCES
    from meeting_assistant.services.settings import SettingsService
    from meeting_assistant.ui.audio_setup_dialog import AudioSetupDialog

    controller = Controller()
    store = SettingsService(tmp_path / "settings.json")
    settings = AppSettings()
    dialog = AudioSetupDialog(controller, settings, settings_service=store)
    dialog.show()
    QApplication.instance().processEvents()
    try:
        inspect_res = {
            "message": "Configuração lida",
            "microphones": [
                {"itemName": "Microfone (Webcam)", "itemValue": "webcam-id"},
                {"itemName": "Mesa de Som (Entrada USB)", "itemValue": "mesa-usb-id"},
            ],
            "outputs": [
                {"itemName": "V-OUT Zoom (Envio)", "itemValue": "zoom-vout"},
                {"itemName": "V-OUT Wapp (Envio)", "itemValue": "wapp-vout"},
            ],
            "monitor": {"monitorDeviceId": "zoom-vout", "monitorDeviceName": "V-OUT Zoom (Envio)"},
            "applications": {
                "JW Library": [
                    {
                        "itemName": "Qualquer janela (JW Library)",
                        "itemValue": "Qualquer:Qualquer:jwlibrary.exe",
                    },
                    {
                        "itemName": "[JWLibrary.exe]: JW Library",
                        "itemValue": "JW Library:AppFrame:jwlibrary.exe",
                    },
                ],
                "Zoom": [
                    {"itemName": "Qualquer janela (Zoom)", "itemValue": "Qualquer:Qualquer:zoom.exe"},
                    {
                        "itemName": "[Zoom.exe]: Zoom Workplace",
                        "itemValue": "Zoom Workplace:Conf:zoom.exe",
                    },
                ],
                "VLC": [{"itemName": "Qualquer janela (VLC)", "itemValue": "Qualquer:Qualquer:vlc.exe"}],
                "Chrome": [
                    {"itemName": "Qualquer janela (Chrome)", "itemValue": "Qualquer:Qualquer:chrome.exe"}
                ],
                "Edge": [{"itemName": "Qualquer janela (Edge)", "itemValue": "Qualquer:Qualquer:msedge.exe"}],
            },
            "selected": {name: {} for name in SOURCES},
            "source_states": {},
            "missing_sources": [],
            "needs_prepare": False,
            "audio_monitor_installed": True,
        }
        controller.audio_task_finished.emit(dialog.token, "inspect", True, inspect_res)
        QApplication.instance().processEvents()
        controller.audio_task.reset_mock()

        dialog.apply_recommended_standard()
        token, action, data = controller.audio_task.call_args.args
        assert action == "activate"
        assert data["profile"] == "whatsapp_zoom"
        assert data["microphone"] == "mesa-usb-id"
        assert data["whatsapp_device"] == "wapp-vout"
        assert data["applications"]["JW Library"] == "JW Library:AppFrame:jwlibrary.exe"
        assert data["applications"]["Zoom"] == "Zoom Workplace:Conf:zoom.exe"
        assert data["extra_filters"][MIC]["noise_gate"] is True
        assert data["extra_filters"][MIC]["compressor"] is True

        controller.audio_task_finished.emit(
            token,
            action,
            True,
            {
                "message": "OBS confirmou o envio.",
                "profile": "whatsapp_zoom",
                "whatsapp_device": "wapp-vout",
                "gains_db": {MIC: 0.0},
                "sync_offsets_ms": {MIC: 0},
            },
        )
        saved = store.load()
        assert saved.audio_profile == "whatsapp_zoom"
        assert saved.whatsapp_audio_device == "wapp-vout"
        assert saved.audio_microphone_id == "mesa-usb-id"
        assert saved.audio_applications["JW Library"] == "JW Library:AppFrame:jwlibrary.exe"
        assert saved.audio_extra_filters[MIC]["noise_gate"] is True
    finally:
        dialog.busy = False
        dialog.reject()


