"""Per-app call audio routing and virtual camera management.

Handles independent routing for Zoom and WhatsApp (R3) and virtual camera controls
via multi-tier strategy (CLI automation, Windows settings, session queries).
"""

from __future__ import annotations

import logging
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from meeting_assistant.services.virtual_camera import camera_support

logger = logging.getLogger(__name__)

# Standard target application process names
ZOOM_APP = "Zoom.exe"
WHATSAPP_APP = "WhatsApp.exe"

# Standard standardized project device names
DEFAULT_ZOOM_CAPTURE_NAME = "V-MIC Zoom (Captação)"
DEFAULT_ZOOM_RENDER_NAME = "Mesa de Som (Retorno P2)"
DEFAULT_WHATSAPP_CAPTURE_NAME = "V-MIC Wapp (Captação)"
DEFAULT_WHATSAPP_RENDER_NAME = "Mesa de Som (Retorno P2)"

POLICY_CONFIG_REG_PATH = (
    r"Software\Microsoft\Internet Explorer\LowRegistry\Audio\PolicyConfig\PropertyStore"
)
DEVINTERFACE_AUDIO_RENDER = "{e6327cad-dcec-4949-ae8a-991e976a79d2}"
DEVINTERFACE_AUDIO_CAPTURE = "{2eef81be-33fa-4800-9670-1cd474972c3f}"
CLSID_POLICY_CONFIG = "{870af99c-171d-4f9e-af0d-e63df40c2bc9}"
IID_IPOLICY_CONFIG = "{f8679f50-850a-41cf-9c72-430f290290c8}"
IID_AUDIO_POLICY_CONFIG_FACTORY = "{ab3d4648-e242-459f-b02f-541c70306324}"


def set_windows_default_endpoint(endpoint_id: str, roles: tuple[int, ...] = (0, 1, 2)) -> bool:
    """Set Windows system default audio endpoint via native IPolicyConfig COM interface."""
    if sys.platform != "win32" or not endpoint_id or "{0.0." not in endpoint_id:
        return False

    com_init = False
    try:
        import ctypes

        import comtypes
        import pythoncom

        pythoncom.CoInitialize()
        com_init = True

        unk = comtypes.CoCreateInstance(
            comtypes.GUID(CLSID_POLICY_CONFIG),
            interface=comtypes.IUnknown,
            clsctx=comtypes.CLSCTX_ALL,
        )
        ptr = unk.QueryInterface(comtypes.IUnknown, comtypes.GUID(IID_IPOLICY_CONFIG))
        raw_ptr = ctypes.cast(ptr, ctypes.c_void_p)
        vtbl = ctypes.cast(
            ctypes.cast(raw_ptr, ctypes.POINTER(ctypes.c_void_p))[0],
            ctypes.POINTER(ctypes.c_void_p),
        )
        # Slot 13 on IPolicyConfig is SetDefaultEndpoint(PCWSTR wszDeviceId, ERole role)
        set_default_fn = ctypes.WINFUNCTYPE(
            ctypes.c_long, ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int
        )(vtbl[13])
        ok = True
        for role in roles:
            hr = set_default_fn(raw_ptr, endpoint_id, int(role))
            if hr != 0:
                ok = False
        return ok
    except Exception as exc:
        logger.debug("IPolicyConfig SetDefaultEndpoint failed for %s: %s", endpoint_id, exc)
        return False
    finally:
        if com_init:
            try:
                import pythoncom

                pythoncom.CoUninitialize()
            except Exception:
                pass


def find_app_audio_pids(app_name: str, *, include_sessions: bool = True) -> list[int]:
    """Find running process IDs (including WebView2 audio children for WhatsApp)."""
    pids: set[int] = set()
    target = app_name.casefold()
    is_zoom = "zoom" in target
    is_wapp = "whatsapp" in target or "wapp" in target

    try:
        import psutil

        wapp_parent_pids: set[int] = set()
        all_procs = []
        for proc in psutil.process_iter(["pid", "name", "ppid", "exe"]):
            try:
                info = proc.info
                pname = (info.get("name") or "").casefold()
                pexe = (info.get("exe") or "").casefold()
                pid = int(info["pid"])
                all_procs.append((pid, pname, int(info.get("ppid") or 0), pexe))
                if is_zoom and pname in {"zoom.exe", "cpthost.exe"}:
                    pids.add(pid)
                elif is_wapp and ("whatsapp" in pname or "whatsapp" in pexe):
                    pids.add(pid)
                    wapp_parent_pids.add(pid)
            except (psutil.Error, OSError, ValueError, TypeError):
                continue

        if is_wapp and wapp_parent_pids:
            # Include WebView2 child processes spawned by WhatsApp Desktop
            for pid, pname, ppid, _pexe in all_procs:
                if ppid in wapp_parent_pids and pname in {"msedgewebview2.exe", "whatsapp.exe"}:
                    pids.add(pid)
    except Exception as exc:
        logger.debug("Process scan failed for %s: %s", app_name, exc)

    if is_wapp:
        try:
            from meeting_assistant.services.whatsapp_web import find_whatsapp_web_pids

            pids.update(find_whatsapp_web_pids())
        except Exception as exc:
            logger.debug("WhatsApp Web PID lookup failed: %s", exc)

    if include_sessions:
        for sess in get_active_sessions_for_app(app_name):
            spid = sess.get("pid")
            if isinstance(spid, int) and spid > 0:
                pids.add(spid)

    return sorted(pids)


def set_app_endpoint_winrt(
    pids: list[int],
    render_id: str | None = None,
    capture_id: str | None = None,
) -> tuple[bool, str]:
    """Bind per-process audio endpoints natively via Windows.Media.Internal.AudioPolicyConfig."""
    if sys.platform != "win32" or not pids:
        return False, "Processo não está em execução."

    valid_render = render_id if render_id and "{0.0." in str(render_id) else None
    valid_capture = capture_id if capture_id and "{0.0." in str(capture_id) else None
    if not valid_render and not valid_capture:
        return False, "IDs MMDevice inválidos para roteamento WinRT."

    import ctypes

    import comtypes

    combase = ctypes.WinDLL("combase.dll")
    combase.RoInitialize(1)

    cls_hstr = ctypes.c_void_p()
    factory_ptr = ctypes.c_void_p()
    cls_name = "Windows.Media.Internal.AudioPolicyConfig"
    applied = 0
    try:
        hr = combase.WindowsCreateString(cls_name, len(cls_name), ctypes.byref(cls_hstr))
        if hr != 0:
            return False, f"WindowsCreateString falhou ({hex(hr & 0xFFFFFFFF)})."

        iid = comtypes.GUID(IID_AUDIO_POLICY_CONFIG_FACTORY)
        hr = combase.RoGetActivationFactory(cls_hstr, ctypes.byref(iid), ctypes.byref(factory_ptr))
        if hr != 0 or not factory_ptr.value:
            return False, f"RoGetActivationFactory falhou ({hex(hr & 0xFFFFFFFF)})."

        vtbl = ctypes.cast(
            ctypes.cast(factory_ptr, ctypes.POINTER(ctypes.c_void_p))[0],
            ctypes.POINTER(ctypes.c_void_p),
        )
        # Slot 25: SetPersistedDefaultAudioEndpoint(uint32 pid, EDataFlow flow, ERole role, HSTRING devId)
        set_fn = ctypes.WINFUNCTYPE(
            ctypes.c_long,
            ctypes.c_void_p,
            ctypes.c_uint32,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_void_p,
        )(vtbl[25])

        targets: list[tuple[int, str]] = []
        if valid_render:
            swd_r = rf"\\?\SWD#MMDEVAPI#{valid_render}#{DEVINTERFACE_AUDIO_RENDER}"
            targets.append((0, swd_r))
        if valid_capture:
            swd_c = rf"\\?\SWD#MMDEVAPI#{valid_capture}#{DEVINTERFACE_AUDIO_CAPTURE}"
            targets.append((1, swd_c))

        for pid in pids:
            pid_ok = False
            for flow, swd in targets:
                dev_hstr = ctypes.c_void_p()
                try:
                    if combase.WindowsCreateString(swd, len(swd), ctypes.byref(dev_hstr)) == 0:
                        for role in (0, 1, 2):
                            if set_fn(factory_ptr, int(pid), flow, role, dev_hstr) == 0:
                                pid_ok = True
                finally:
                    if dev_hstr.value:
                        combase.WindowsDeleteString(dev_hstr)
            if pid_ok:
                applied += 1

        if applied > 0:
            return True, f"Roteamento nativo Windows 11 configurado com sucesso ({applied} processo(s))."
        return False, "AudioPolicyConfig não aceitou nenhum processo alvo."
    except Exception as exc:
        return False, f"Falha no roteamento WinRT AudioPolicyConfig: {exc}"
    finally:
        if cls_hstr.value:
            combase.WindowsDeleteString(cls_hstr)
        if factory_ptr.value:
            try:
                vtbl = ctypes.cast(
                    ctypes.cast(factory_ptr, ctypes.POINTER(ctypes.c_void_p))[0],
                    ctypes.POINTER(ctypes.c_void_p),
                )
                release_fn = ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(vtbl[2])
                release_fn(factory_ptr)
            except Exception:
                pass


def ensure_safe_windows_defaults_and_routes() -> dict[str, Any]:
    """Ensure Windows default mic is never Cable A (Zoom) and bind running Zoom/WhatsApp PIDs."""
    summary: dict[str, Any] = {"defaults_updated": False, "zoom_routed": False, "whatsapp_routed": False}
    if sys.platform != "win32":
        return summary

    try:
        from meeting_assistant.services.windows_core_audio import (
            ROLE_MESA_IN,
            ROLE_MESA_OUT_P2,
            ROLE_V_MIC_WAPP,
            ROLE_V_MIC_ZOOM,
            enumerate_endpoints,
            map_project_roles,
        )

        eps = enumerate_endpoints()
        roles = map_project_roles(eps)
        mesa_out = roles.get(ROLE_MESA_OUT_P2)
        mesa_in = roles.get(ROLE_MESA_IN)
        zoom_mic = roles.get(ROLE_V_MIC_ZOOM)
        wapp_mic = roles.get(ROLE_V_MIC_WAPP)

        # Keep Windows Default Playback on Mesa P2 and Default Mic on Mesa USB (never Cable A!)
        if mesa_out and mesa_out.is_active:
            if set_windows_default_endpoint(mesa_out.id):
                summary["defaults_updated"] = True
        if mesa_in and mesa_in.is_active:
            if set_windows_default_endpoint(mesa_in.id):
                summary["defaults_updated"] = True

        # Bind running Zoom processes -> Cable A Output (V-MIC Zoom) + Mesa P2
        zoom_pids = find_app_audio_pids(ZOOM_APP)
        if zoom_pids and (zoom_mic or mesa_out):
            ok_z, _ = set_app_endpoint_winrt(
                zoom_pids,
                render_id=mesa_out.id if mesa_out else None,
                capture_id=zoom_mic.id if zoom_mic else None,
            )
            summary["zoom_routed"] = ok_z

        # Bind running WhatsApp processes -> Cable B Output (V-MIC Wapp) + Mesa P2
        wapp_pids = find_app_audio_pids(WHATSAPP_APP)
        if wapp_pids and (wapp_mic or mesa_out):
            ok_w, _ = set_app_endpoint_winrt(
                wapp_pids,
                render_id=mesa_out.id if mesa_out else None,
                capture_id=wapp_mic.id if wapp_mic else None,
            )
            summary["whatsapp_routed"] = ok_w
    except Exception as exc:
        logger.debug("Auto audio isolation skipped: %s", exc)

    return summary


@dataclass
class AppAudioRoute:
    """Represents per-app audio routing configuration and status."""

    app_name: str
    target_render_id: str | None = None
    target_capture_id: str | None = None
    current_render_id: str | None = None
    current_capture_id: str | None = None
    status: str = "unconfigured"  # "configured", "active", "not_running", "unconfigured", "error"
    details: str = ""
    active_sessions: list[dict[str, Any]] = field(default_factory=list)


def find_cli_tool(tool_name: str = "svcl.exe") -> Path | None:
    """Locate automated audio configuration CLI utility if available.

    Checks PATH, project tools directory, and standard install locations.
    """
    found = shutil.which(tool_name)
    if found:
        return Path(found)

    # Check alternative name SoundVolumeView.exe if checking svcl.exe
    if tool_name.lower() in ("svcl.exe", "svcl"):
        alt_found = shutil.which("SoundVolumeView.exe") or shutil.which("SoundVolumeView")
        if alt_found:
            return Path(alt_found)

    # Project root tools/
    project_root = Path(__file__).resolve().parents[3]
    candidate = project_root / "tools" / tool_name
    if candidate.is_file():
        return candidate

    # Standard ProgramFiles / LocalAppData directories
    candidates = [
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "SoundVolumeView" / tool_name,
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "SoundVolumeView" / tool_name,
        Path(r"C:\Tools") / tool_name,
    ]
    for p in candidates:
        if p.is_file():
            return p

    return None


def launch_apps_volume_settings() -> tuple[bool, str]:
    """Tier 2: Launch Windows 11 'ms-settings:apps-volume' for manual per-app audio assignment.

    Returns:
        tuple[bool, str]: (Success flag, user guidance or error message).
    """
    if sys.platform != "win32":
        return False, "O painel de volume por aplicativo requer Windows 11."

    try:
        os.startfile("ms-settings:apps-volume")
        return (
            True,
            "Painel de volume por aplicativo aberto no Windows. "
            "Localize o Zoom e o WhatsApp para definir saída e entrada conforme o padrão.",
        )
    except Exception as exc:
        # Fallback via start command in shell
        try:
            subprocess.Popen(["cmd", "/c", "start", "ms-settings:apps-volume"], shell=True)
            return (
                True,
                "Comando de abertura do painel de volume por aplicativo enviado ao Windows.",
            )
        except Exception as fallback_exc:
            return False, f"Não foi possível abrir as configurações do Windows: {exc} ({fallback_exc})"


def read_policy_config_routes() -> dict[str, dict[str, str]]:
    """Query persisted per-app audio routing from the Windows PolicyConfig registry store.

    Returns:
        dict[str, dict[str, str]]: Map of app name (e.g. 'Zoom.exe') to device bindings.
    """
    if sys.platform != "win32":
        return {}

    try:
        import winreg
    except ImportError:
        return {}

    routes: dict[str, dict[str, str]] = {}
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, POLICY_CONFIG_REG_PATH) as key:
            num_subkeys, _, _ = winreg.QueryInfoKey(key)
            for i in range(num_subkeys):
                try:
                    sub_name = winreg.EnumKey(key, i)
                    with winreg.OpenKey(key, sub_name) as sub_key:
                        _, num_values, _ = winreg.QueryInfoKey(sub_key)
                        for j in range(num_values):
                            val_name, val_data, _ = winreg.EnumValue(sub_key, j)
                            if isinstance(val_data, str):
                                val_lower = val_data.casefold()
                                if "zoom" in val_lower or "whatsapp" in val_lower:
                                    app = ZOOM_APP if "zoom" in val_lower else WHATSAPP_APP
                                    routes.setdefault(app, {})
                                    # Parse endpoint reference and app path
                                    routes[app][f"{sub_name}:{val_name}"] = val_data
                except OSError:
                    continue
    except OSError:
        pass

    return routes


def get_active_sessions_for_app(app_target: str) -> list[dict[str, Any]]:
    """Query active Windows audio render sessions matching target app using pycaw.

    Args:
        app_target: Substring to match against process name, display name, or identifier.

    Returns:
        list[dict[str, Any]]: Detected session information summaries.
    """
    if sys.platform != "win32":
        return []

    try:
        from pycaw.pycaw import AudioUtilities
    except ImportError:
        return []

    target_norm = app_target.casefold().replace(".exe", "")
    target_pids = set(find_app_audio_pids(app_target, include_sessions=False))
    matches = []
    seen_keys: set[tuple[Any, str, str]] = set()
    try:
        sessions = None
        if callable(getattr(AudioUtilities, "GetDeviceEnumerator", None)):
            try:
                enum_obj = AudioUtilities.GetDeviceEnumerator()
                if isinstance(enum_obj.EnumAudioEndpoints(0, 1).GetCount(), int):
                    from pycaw.pycaw import (
                        AudioSession,
                        IAudioSessionControl2,
                        IAudioSessionManager2,
                    )

                    from meeting_assistant.services.windows_audio import _iter_active_render_sessions

                    sessions = _iter_active_render_sessions(
                        AudioUtilities, IAudioSessionManager2, IAudioSessionControl2, AudioSession
                    )
            except Exception:
                sessions = None
        if sessions is None:
            sessions = AudioUtilities.GetAllSessions()

        for s in sessions:
            proc = getattr(s, "Process", None)
            proc_name = getattr(proc, "name", lambda: "")() if proc else ""
            disp_name = getattr(s, "DisplayName", "") or ""
            ident = getattr(s, "Identifier", "") or ""
            pid = getattr(proc, "pid", None) if proc else None

            haystack = f"{proc_name} {disp_name} {ident}".casefold()
            if target_norm in haystack or (isinstance(pid, int) and pid in target_pids):
                dedup = (pid, ident, disp_name)
                if dedup in seen_keys:
                    continue
                seen_keys.add(dedup)
                state = getattr(s, "State", 0)
                muted = False
                vol = 1.0
                try:
                    simple = getattr(s, "SimpleAudioVolume", None)
                    if simple:
                        muted = bool(simple.GetMute())
                        vol = float(simple.GetMasterVolume())
                except Exception:
                    pass

                matches.append(
                    {
                        "process_name": proc_name,
                        "pid": pid,
                        "display_name": disp_name,
                        "identifier": ident,
                        "state": state,
                        "muted": muted,
                        "volume": vol,
                    }
                )
    except Exception as exc:
        logger.debug("Failed querying pycaw sessions: %s", exc)

    return matches


def check_app_routes() -> dict[str, dict[str, Any]]:
    """Tier 3: Check current audio routing status and active sessions for Zoom and WhatsApp.

    Returns:
        dict[str, dict[str, Any]]: Mapping of app names to route status dictionaries.
    """
    policy_routes = read_policy_config_routes()
    results: dict[str, dict[str, Any]] = {}

    for app, def_render, def_capture in (
        (ZOOM_APP, DEFAULT_ZOOM_RENDER_NAME, DEFAULT_ZOOM_CAPTURE_NAME),
        (WHATSAPP_APP, DEFAULT_WHATSAPP_RENDER_NAME, DEFAULT_WHATSAPP_CAPTURE_NAME),
    ):
        active = get_active_sessions_for_app(app)
        app_policies = policy_routes.get(app, {})

        is_running = len(active) > 0
        has_policy = len(app_policies) > 0

        if is_running and has_policy:
            status = "active_and_routed"
            details = (
                f"Sessão ativa detectada e roteamento persistido no Windows ({len(active)} sessão(ões))."
            )
        elif is_running:
            status = "active_default"
            details = f"Sessão ativa no dispositivo padrão ({len(active)} sessão(ões))."
        elif has_policy:
            status = "configured"
            details = "Roteamento persistido no registro do Windows (aplicativo não aberto no momento)."
        else:
            status = "unconfigured"
            details = "Nenhum direcionamento personalizado configurado para este aplicativo."

        results[app] = {
            "app_name": app,
            "target_render": def_render,
            "target_capture": def_capture,
            "configured_render": def_render if has_policy else None,
            "configured_capture": def_capture if has_policy else None,
            "is_running": is_running,
            "active_sessions": active,
            "status": status,
            "details": details,
            "policies": app_policies,
        }

    return results


def configure_app_route(
    app_name: str,
    render_id: str | None = None,
    capture_id: str | None = None,
    cli_path: Path | str | None = None,
) -> tuple[bool, str]:
    """Tier 1 with fallback to Tier 2: Configure independent audio devices for an application.

    Attempts automated CLI assignment via SoundVolumeView / svcl. If not present,
    provides informative guidance and launches Tier 2 Settings.

    Args:
        app_name: Target application (e.g. 'Zoom.exe' or 'WhatsApp.exe').
        render_id: Device ID or friendly name for playback/speaker.
        capture_id: Device ID or friendly name for recording/mic.
        cli_path: Optional explicit path to svcl/SoundVolumeView executable.

    Returns:
        tuple[bool, str]: (Success flag, result explanation or guidance).
    """
    if not render_id and not capture_id:
        return False, "Nenhum dispositivo de reprodução ou gravação informado."

    # Locate CLI tool (Tier 1)
    tool = Path(cli_path) if cli_path else find_cli_tool()
    if tool and tool.is_file():
        successes = []
        errors = []

        # svcl /SetAppDefault <Device Name or ID> <Type> <AppName>
        # Type: 1 = Playback (render), 2 = Capture (recording), all = Both
        if render_id:
            cmd = [str(tool), "/SetAppDefault", str(render_id), "1", app_name]
            try:
                res = subprocess.run(cmd, capture_output=True, text=True, timeout=5, check=False)
                if res.returncode == 0:
                    successes.append(f"Saída definida para '{render_id}'")
                else:
                    errors.append(f"Erro ao definir saída: {res.stderr.strip() or res.stdout.strip()}")
            except Exception as exc:
                errors.append(f"Falha ao executar ferramenta de saída: {exc}")

        if capture_id:
            cmd = [str(tool), "/SetAppDefault", str(capture_id), "2", app_name]
            try:
                res = subprocess.run(cmd, capture_output=True, text=True, timeout=5, check=False)
                if res.returncode == 0:
                    successes.append(f"Entrada definida para '{capture_id}'")
                else:
                    errors.append(f"Erro ao definir entrada: {res.stderr.strip() or res.stdout.strip()}")
            except Exception as exc:
                errors.append(f"Falha ao executar ferramenta de entrada: {exc}")

        if successes and not errors:
            return True, f"Roteamento de {app_name} configurado com sucesso via CLI: " + ", ".join(successes)
        if successes and errors:
            msg = f"Roteamento parcial de {app_name}: " + ", ".join(successes) + ". " + "; ".join(errors)
            return False, msg
        return False, f"Falha na configuração CLI para {app_name}: " + "; ".join(errors)

    # Tier 1B: Native Windows 11 COM/WinRT AudioPolicyConfig (no external svcl.exe required)
    has_mmdevice_id = "{0.0." in str(render_id or "") or "{0.0." in str(capture_id or "")
    if sys.platform == "win32" and has_mmdevice_id:
        ensure_safe_windows_defaults_and_routes()
        pids = find_app_audio_pids(app_name)
        if pids:
            ok_native, native_msg = set_app_endpoint_winrt(pids, render_id=render_id, capture_id=capture_id)
            if ok_native:
                return True, f"Roteamento de {app_name} configurado com sucesso: {native_msg}"
        else:
            return (
                False,
                f"Abra o {app_name} primeiro (e inicie um teste rápido de áudio/chamada nele) "
                f"para que o Windows permita gravar a rota automática sem precisar do svcl/SoundVolumeView, "
                f"ou use o painel 'ms-settings:apps-volume'.",
            )

    # Tier 1 CLI not available: Fallback to Tier 2 guidance
    msg = (
        f"Ferramenta de automação CLI (svcl/SoundVolumeView) não encontrada no sistema. "
        f"Configuração automática direta indisponível. "
        f"Para definir {app_name} manualmente, use o painel do Windows ('ms-settings:apps-volume'). "
        f"Recomendado para {app_name}: Saída='{render_id or DEFAULT_ZOOM_RENDER_NAME}', "
        f"Entrada='{capture_id or DEFAULT_ZOOM_CAPTURE_NAME}'."
    )
    return False, msg


def configure_all_routes(
    zoom_render: str = DEFAULT_ZOOM_RENDER_NAME,
    zoom_capture: str = DEFAULT_ZOOM_CAPTURE_NAME,
    whatsapp_render: str = DEFAULT_WHATSAPP_RENDER_NAME,
    whatsapp_capture: str = DEFAULT_WHATSAPP_CAPTURE_NAME,
    cli_path: Path | str | None = None,
) -> dict[str, tuple[bool, str]]:
    """Configure standardized audio routes for both Zoom and WhatsApp.

    Returns:
        dict[str, tuple[bool, str]]: Results per application.
    """
    results = {
        ZOOM_APP: configure_app_route(ZOOM_APP, zoom_render, zoom_capture, cli_path=cli_path),
        WHATSAPP_APP: configure_app_route(
            WHATSAPP_APP, whatsapp_render, whatsapp_capture, cli_path=cli_path
        ),
    }
    return results


def is_virtual_camera_supported() -> tuple[bool, str]:
    """Check whether the Windows 11 Media Foundation native virtual camera is supported."""
    return camera_support()


def get_virtual_cam_status(obs_client: Any = None) -> dict[str, Any]:
    """Query status of both OBS Virtual Camera and Native Meeting Assistant Virtual Camera.

    Args:
        obs_client: Optional obsws_python.ReqClient instance.

    Returns:
        dict[str, Any]: Diagnostic status of both virtual camera systems.
    """
    obs_cam_active = False
    obs_cam_available = False
    obs_cam_error = None

    if obs_client is not None:
        try:
            res = obs_client.send("GetVirtualCamStatus", raw=True)
            obs_cam_active = bool(res.get("outputActive", False))
            obs_cam_available = True
        except Exception as exc:
            obs_cam_error = str(exc)
    else:
        obs_cam_error = "Cliente OBS não conectado."

    native_supported, native_reason = camera_support()
    native_exec = (
        Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
        / "MeetingAssistant"
        / "VirtualCamera"
        / "meeting-assistant-camera.exe"
    )
    native_installed = native_exec.is_file()

    return {
        "obs_virtual_cam": {
            "active": obs_cam_active,
            "available": obs_cam_available,
            "error": obs_cam_error,
        },
        "native_virtual_cam": {
            "supported": native_supported,
            "reason": native_reason,
            "installed": native_installed,
            "executable_path": str(native_exec) if native_installed else None,
        },
    }


def start_obs_virtual_cam(obs_client: Any = None) -> tuple[bool, str]:
    """Start OBS Virtual Camera via obs-websocket.

    Args:
        obs_client: Connected obsws_python.ReqClient instance.

    Returns:
        tuple[bool, str]: (Success flag, message).
    """
    if obs_client is None:
        return False, "OBS não conectado. Conecte ao OBS antes de iniciar a Câmera Virtual."

    try:
        status = obs_client.send("GetVirtualCamStatus", raw=True)
        if status.get("outputActive"):
            return True, "Câmera Virtual do OBS já está em execução."

        obs_client.send("StartVirtualCam", raw=True)
        status_after = obs_client.send("GetVirtualCamStatus", raw=True)
        if status_after.get("outputActive"):
            return True, "Câmera Virtual do OBS iniciada com sucesso."
        return False, "Comando enviado, mas o OBS não confirmou ativação da Câmera Virtual."
    except Exception as exc:
        return False, f"Falha ao iniciar Câmera Virtual do OBS: {exc}"


def stop_obs_virtual_cam(obs_client: Any = None) -> tuple[bool, str]:
    """Stop OBS Virtual Camera via obs-websocket.

    Args:
        obs_client: Connected obsws_python.ReqClient instance.

    Returns:
        tuple[bool, str]: (Success flag, message).
    """
    if obs_client is None:
        return False, "OBS não conectado."

    try:
        status = obs_client.send("GetVirtualCamStatus", raw=True)
        if not status.get("outputActive"):
            return True, "Câmera Virtual do OBS já está parada."

        obs_client.send("StopVirtualCam", raw=True)
        status_after = obs_client.send("GetVirtualCamStatus", raw=True)
        if not status_after.get("outputActive"):
            return True, "Câmera Virtual do OBS parada com sucesso."
        return False, "Comando enviado, mas o OBS não confirmou parada da Câmera Virtual."
    except Exception as exc:
        return False, f"Falha ao parar Câmera Virtual do OBS: {exc}"
