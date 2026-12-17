import base64
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from meeting_assistant.services import packaged_native as service
from meeting_assistant.services.settings import AppSettings


def test_source_install_directs_to_python_launcher(monkeypatch):
    monkeypatch.setattr(service.sys, "frozen", False, raising=False)
    with pytest.raises(ValueError, match="run.ps1"):
        service.bundled_package()


def test_bundle_is_beside_installed_executable(monkeypatch, tmp_path):
    package = tmp_path / "native"
    package.mkdir()
    (package / "install-video-native.ps1").write_text("param()")
    monkeypatch.setattr(service.sys, "frozen", True, raising=False)
    monkeypatch.setattr(service.sys, "executable", str(tmp_path / "MeetingAssistant.exe"))
    assert service.bundled_package() == package


def test_elevation_preserves_spaces_and_literal_apostrophe():
    script = service.installation_script(Path("C:/Users/O'Brien/App/native"), "D:/OBS Studio")
    assert "O''Brien" in script
    assert "D:/OBS Studio" in script
    assert "-Verb RunAs" in script
    assert "-Wait -PassThru" in script


def test_jwl_bundle_is_beside_installed_executable(monkeypatch, tmp_path):
    package = tmp_path / "jwl-capture"
    package.mkdir()
    (package / "install-jwl-capture.ps1").write_text("param()")
    monkeypatch.setattr(service.sys, "frozen", True, raising=False)
    monkeypatch.setattr(service.sys, "executable", str(tmp_path / "MeetingAssistant.exe"))
    assert service.jwl_bundled_package() == package


def test_jwl_elevation_preserves_spaces_and_is_valid_powershell(tmp_path):
    script = service.jwl_installation_script(Path("C:/Users/O'Brien/App/jwl-capture"), "D:/OBS Studio")
    assert "O''Brien" in script
    assert "D:/OBS Studio" in script
    assert "install-jwl-capture.ps1" in script
    assert "-Verb RunAs" in script
    assert "-Wait -PassThru" in script
    if sys.platform == "win32":
        file = tmp_path / "parse-jwl.ps1"
        file.write_text(script, encoding="utf-8-sig")
        command = (
            "$tokens=$null; $errors=$null; "
            "[System.Management.Automation.Language.Parser]::ParseFile("
            + service._literal(file)
            + ",[ref]$tokens,[ref]$errors) | Out-Null; if ($errors.Count) { $errors; exit 1 }"
        )
        encoded = base64.b64encode(command.encode("utf-16le")).decode("ascii")
        parsed = subprocess.run(
            ["powershell.exe", "-NoProfile", "-EncodedCommand", encoded],
            capture_output=True,
            text=True,
            timeout=20,
        )
        assert parsed.returncode == 0, parsed.stdout + parsed.stderr


def test_install_bundled_jwl_runs_elevated_installer_and_handles_failure(monkeypatch, tmp_path):
    package = tmp_path / "jwl-capture"
    package.mkdir()
    (package / "install-jwl-capture.ps1").write_text("param()")
    obs_exe = tmp_path / "OBS" / "bin" / "64bit" / "obs64.exe"
    obs_exe.parent.mkdir(parents=True)
    obs_exe.write_bytes(b"")
    monkeypatch.setattr(service.sys, "frozen", True, raising=False)
    monkeypatch.setattr(service.sys, "executable", str(tmp_path / "MeetingAssistant.exe"))
    monkeypatch.setattr(service, "os", SimpleNamespace(name="nt"))
    monkeypatch.setattr(service, "find_obs_executable", lambda _: obs_exe)

    run_ok = Mock(return_value=SimpleNamespace(returncode=0))
    monkeypatch.setattr(service, "subprocess", SimpleNamespace(run=run_ok, CREATE_NO_WINDOW=0))
    assert "Plugin JWL instalado" in service.install_bundled_jwl(AppSettings())
    run_ok.assert_called_once()

    run_fail = Mock(return_value=SimpleNamespace(returncode=1))
    monkeypatch.setattr(service, "subprocess", SimpleNamespace(run=run_fail, CREATE_NO_WINDOW=0))
    with pytest.raises(ValueError, match="Plugin JWL|plugin JWL"):
        service.install_bundled_jwl(AppSettings())
