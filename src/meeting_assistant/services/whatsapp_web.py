"""Dedicated, isolated Chromium/Edge launcher and audio PID discovery for WhatsApp Web."""

from __future__ import annotations

import json
import logging
import os
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

import psutil

logger = logging.getLogger(__name__)

DEFAULT_WHATSAPP_WEB_URL = "https://web.whatsapp.com"
PROFILE_FOLDER_NAME = "WhatsAppWebProfile"


def whatsapp_web_profile_dir() -> Path:
    """Return the dedicated user-data-dir so WhatsApp login/permissions persist separately."""
    local = os.environ.get("LOCALAPPDATA")
    if local:
        return Path(local) / "MeetingAssistant" / PROFILE_FOLDER_NAME
    return Path.home() / ".meeting-assistant" / PROFILE_FOLDER_NAME


def normalize_whatsapp_web_url(value: str) -> str:
    raw = str(value or "").strip()
    if not raw:
        return DEFAULT_WHATSAPP_WEB_URL
    parsed = urlparse(raw)
    if parsed.scheme in {"http", "https"} and parsed.netloc:
        return raw
    if "://" not in raw and ("whatsapp.com" in raw.casefold() or "." in raw):
        return f"https://{raw}"
    return DEFAULT_WHATSAPP_WEB_URL


def find_whatsapp_browser(configured: str = "") -> Path | None:
    """Locate a Chromium-family browser dedicated for WhatsApp Web."""
    if configured:
        path = Path(os.path.expandvars(configured)).expanduser()
        if path.is_file():
            return path

    local = Path(os.environ.get("LOCALAPPDATA", ""))
    program_files = Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
    program_files_x86 = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))

    candidates = [
        # Prefer Chromium / Edge / Chrome / Brave if installed
        local / "Chromium" / "Application" / "chrome.exe",
        program_files / "Chromium" / "Application" / "chrome.exe",
        program_files_x86 / "Microsoft" / "Edge" / "Application" / "msedge.exe",
        program_files / "Microsoft" / "Edge" / "Application" / "msedge.exe",
        program_files / "Google" / "Chrome" / "Application" / "chrome.exe",
        program_files_x86 / "Google" / "Chrome" / "Application" / "chrome.exe",
        local / "Google" / "Chrome" / "Application" / "chrome.exe",
        program_files / "BraveSoftware" / "Brave-Browser" / "Application" / "brave.exe",
    ]
    for path in candidates:
        if path.is_file():
            return path

    for exe_name in ("chromium.exe", "msedge.exe", "chrome.exe", "brave.exe"):
        found = shutil.which(exe_name)
        if found:
            return Path(found)
    return None


def ensure_whatsapp_web_permissions(profile_dir: Path) -> None:
    """Pre-grant camera and microphone permissions for WhatsApp Web in the isolated profile."""
    try:
        default_dir = profile_dir / "Default"
        default_dir.mkdir(parents=True, exist_ok=True)
        prefs_path = default_dir / "Preferences"
        data: dict = {}
        if prefs_path.is_file():
            try:
                loaded = json.loads(prefs_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    data = loaded
            except (OSError, ValueError):
                data = {}

        profile_node = data.setdefault("profile", {})
        if not isinstance(profile_node, dict):
            profile_node = {}
            data["profile"] = profile_node
        content_settings = profile_node.setdefault("content_settings", {})
        if not isinstance(content_settings, dict):
            content_settings = {}
            profile_node["content_settings"] = content_settings
        exceptions = content_settings.setdefault("exceptions", {})
        if not isinstance(exceptions, dict):
            exceptions = {}
            content_settings["exceptions"] = exceptions

        for media_key in ("media_stream_mic", "media_stream_camera", "notifications"):
            bucket = exceptions.setdefault(media_key, {})
            if isinstance(bucket, dict):
                for origin in ("https://web.whatsapp.com:443,*", "https://call.whatsapp.com:443,*"):
                    entry = bucket.get(origin)
                    if not isinstance(entry, dict) or entry.get("setting") != 1:
                        bucket[origin] = {"setting": 1}

        tmp = prefs_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        tmp.replace(prefs_path)
    except Exception as exc:
        logger.debug("Could not pre-seed WhatsApp Web profile permissions: %s", exc)


def find_whatsapp_web_pids(profile_dir: Path | None = None) -> list[int]:
    """Return PIDs belonging strictly to our isolated WhatsApp Web browser profile."""
    if sys.platform != "win32":
        return []
    profile = profile_dir or whatsapp_web_profile_dir()
    marker = str(profile).casefold()
    folder_marker = PROFILE_FOLDER_NAME.casefold()

    matched_roots: set[int] = set()
    all_procs: list[tuple[int, int]] = []
    try:
        for proc in psutil.process_iter(["pid", "ppid", "cmdline"]):
            try:
                info = proc.info
                pid = int(info["pid"])
                ppid = int(info.get("ppid") or 0)
                all_procs.append((pid, ppid))
                cmdline = " ".join(info.get("cmdline") or ()).casefold()
                if marker in cmdline or folder_marker in cmdline:
                    matched_roots.add(pid)
            except (psutil.Error, OSError, TypeError, ValueError):
                continue
    except Exception as exc:
        logger.debug("WhatsApp Web PID scan failed: %s", exc)
        return []

    if not matched_roots:
        return []

    # Include child renderer/audio utility processes spawned from that browser instance
    expanded = set(matched_roots)
    changed = True
    while changed:
        changed = False
        for pid, ppid in all_procs:
            if ppid in expanded and pid not in expanded:
                expanded.add(pid)
                changed = True
    return sorted(expanded)


def launch_whatsapp_web(settings) -> tuple[bool, str]:
    """Launch WhatsApp Web in an isolated browser window with saved login & media routing."""
    if sys.platform != "win32":
        return False, "WhatsApp Web dedicado disponível somente no Windows 11."

    profile = whatsapp_web_profile_dir()
    if find_whatsapp_web_pids(profile):
        return True, "WhatsApp Web dedicado já está aberto."

    browser = find_whatsapp_browser(getattr(settings, "whatsapp_browser_executable", ""))
    if browser is None:
        return False, "Navegador Edge/Chrome/Chromium não encontrado para o WhatsApp Web."

    ensure_whatsapp_web_permissions(profile)
    url = normalize_whatsapp_web_url(getattr(settings, "whatsapp_web_url", ""))

    args = [
        str(browser),
        f"--user-data-dir={profile}",
        f"--app={url}",
        "--no-first-run",
        "--no-default-browser-check",
    ]
    try:
        subprocess.Popen(args, cwd=str(browser.parent), close_fds=True)
        return True, f"WhatsApp Web aberto em {browser.name}."
    except OSError as exc:
        return False, f"Falha ao abrir WhatsApp Web: {exc}"
