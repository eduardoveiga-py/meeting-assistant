"""Install the bundled native package after OBS is installed or relocated."""

from __future__ import annotations

import base64
import os
import subprocess
import sys
from pathlib import Path

from meeting_assistant.services.obs_setup import find_obs_executable


def _literal(value):
    return "'" + str(value).replace("'", "''") + "'"


def _elevated_script(installer_path, extra_arguments):
    installer = _literal(installer_path)
    # Start-Process joins ArgumentList strings; explicitly quote paths.
    arguments = f"'-NoProfile -ExecutionPolicy Bypass -File \"' + {installer} + '\" {extra_arguments}'"
    return (
        "$ErrorActionPreference = 'Stop'; "
        "try { $p = Start-Process -FilePath powershell.exe -Verb RunAs "
        f"-ArgumentList ({arguments}) -Wait -PassThru; exit $p.ExitCode "
        "} catch { exit 1 }"
    )


def bundled_package():
    if not getattr(sys, "frozen", False):
        raise ValueError("No modo Python, use scripts/run.ps1 -Refresh para os componentes nativos.")
    package = Path(sys.executable).parent / "native"
    if not (package / "install-video-native.ps1").is_file():
        raise ValueError("Pacote nativo ausente. Reinstale usando o instalador completo.")
    return package


def jwl_bundled_package():
    if not getattr(sys, "frozen", False):
        raise ValueError("No modo Python, use scripts/run.ps1 para o plugin JWL.")
    package = Path(sys.executable).parent / "jwl-capture"
    if not (package / "install-jwl-capture.ps1").is_file():
        raise ValueError("Pacote do plugin JWL ausente. Reinstale usando o instalador completo.")
    return package


def installation_script(package, obs_directory):
    directory = _literal(obs_directory)
    return _elevated_script(
        Path(package) / "install-video-native.ps1",
        f"-Component All -ObsDirectory \"' + {directory} + '\"",
    )


def jwl_installation_script(package, obs_directory):
    directory = _literal(obs_directory)
    return _elevated_script(
        Path(package) / "install-jwl-capture.ps1",
        f"-ObsDirectory \"' + {directory} + '\"",
    )


def install_bundled(settings):
    if os.name != "nt":
        raise ValueError("Instalação nativa disponível somente no Windows 11.")
    package = bundled_package()
    executable = find_obs_executable(settings.obs_executable)
    if executable is None:
        raise ValueError("Instale ou localize o OBS primeiro e salve os ajustes.")
    script = installation_script(package, executable.parent.parent.parent)
    encoded = base64.b64encode(script.encode("utf-16le")).decode("ascii")
    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
        capture_output=True,
        timeout=300,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    if result.returncode:
        raise ValueError(
            "Instalação nativa não concluída. Feche OBS, WhatsApp e a câmera do app, "
            "aceite a permissão do Windows e tente novamente."
        )
    return "Câmera e ponte instaladas. Abra o OBS e reinicie o app para verificar o vídeo."


def install_bundled_jwl(settings):
    if os.name != "nt":
        raise ValueError("Instalação do plugin JWL disponível somente no Windows 11.")
    package = jwl_bundled_package()
    executable = find_obs_executable(settings.obs_executable)
    if executable is None:
        raise ValueError("Instale ou localize o OBS primeiro e salve os ajustes.")
    script = jwl_installation_script(package, executable.parent.parent.parent)
    encoded = base64.b64encode(script.encode("utf-16le")).decode("ascii")
    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
        capture_output=True,
        timeout=300,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    if result.returncode:
        raise ValueError(
            "Instalação do plugin JWL não concluída. Confira OBS 31.0.3+ fechado, "
            "aceite a permissão do Windows e tente novamente."
        )
    return "Plugin JWL instalado e verificado. Abra o OBS e verifique em OBS e vídeo → Fontes."
