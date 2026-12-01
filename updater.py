"""Cross-platform update helpers for MiniNotes.

Updates are fetched only from the official GitHub Releases page for this project.
"""
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path


REPOSITORY = "shimiamos19/MiniNotes"
LATEST_RELEASE_API = (
    f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
)
USER_AGENT = "MiniNotes-Updater"


def _version_tuple(value):
    parts = str(value).strip().lstrip("vV").split(".")
    result = []
    for part in parts:
        digits = ""
        for char in part:
            if not char.isdigit():
                break
            digits += char
        if not digits:
            break
        result.append(int(digits))
    return tuple(result)


def _platform_asset_name():
    system = platform.system()
    if system == "Windows":
        return "MiniNotes-Setup.exe"
    if system == "Darwin":
        machine = platform.machine().lower()
        architecture = "Apple-Silicon" if machine in ("arm64", "aarch64") else "Intel"
        return f"MiniNotes-macOS-{architecture}.zip"
    return None


def check_for_update(current_version):
    """Return release metadata when a newer compatible release is available."""
    request = urllib.request.Request(
        LATEST_RELEASE_API,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": USER_AGENT,
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        release = json.loads(response.read().decode("utf-8"))

    if release.get("draft") or release.get("prerelease"):
        return None

    latest_version = str(release.get("tag_name", "")).lstrip("vV")
    if not latest_version:
        return None

    if _version_tuple(latest_version) <= _version_tuple(current_version):
        return None

    expected_name = _platform_asset_name()
    if not expected_name:
        return None

    asset = next(
        (
            item for item in release.get("assets", [])
            if item.get("name") == expected_name
        ),
        None,
    )
    if not asset or not asset.get("browser_download_url"):
        return None

    return {
        "version": latest_version,
        "name": expected_name,
        "url": asset["browser_download_url"],
        "release_url": release.get("html_url", ""),
        "notes": release.get("body", ""),
        "size": asset.get("size", 0),
    }


def download_update(update_info, should_cancel=None):
    """Download the selected official release asset to a private temp folder."""
    suffix = ".exe" if update_info["name"].lower().endswith(".exe") else ".zip"
    folder = tempfile.mkdtemp(prefix="mininotes-update-")
    destination = os.path.join(folder, "MiniNotes-update" + suffix)

    download_url = update_info["url"]
    if not download_url.startswith(
        f"https://github.com/{REPOSITORY}/releases/download/"
    ):
        raise ValueError("The update URL is not an official MiniNotes release asset.")

    request = urllib.request.Request(
        download_url,
        headers={"User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        expected_size = response.headers.get("Content-Length")
        total = 0
        with open(destination, "wb") as output:
            while True:
                if should_cancel and should_cancel():
                    raise InterruptedError("Update download was cancelled.")
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > 500 * 1024 * 1024:
                    raise ValueError("The update file is unexpectedly large.")
                output.write(chunk)

    if expected_size and total != int(expected_size):
        raise IOError("The downloaded update is incomplete.")

    if total == 0:
        raise IOError("The downloaded update is empty.")

    return destination


def _validate_zip_paths(zip_path, destination):
    destination = Path(destination).resolve()
    with zipfile.ZipFile(zip_path, "r") as archive:
        for member in archive.infolist():
            target = (destination / member.filename).resolve()
            if target != destination and destination not in target.parents:
                raise ValueError("Unsafe path in update archive.")


def install_update(installer_path, expected_version=None):
    """Launch the platform installer and report its actual result."""
    system = platform.system()

    if system == "Windows":
        process_id = os.getpid()
        installer = str(Path(installer_path).resolve()).replace("'", "''")
        install_key = (
            "HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\"
            "{B8D1F70D-3E4D-4C8A-9F4A-7C3A2D8E1F50}_is1"
        )
        script = r"""
$ErrorActionPreference = 'Stop'
$logDirectory = Join-Path $env:LOCALAPPDATA 'MiniNotes'
$logPath = Join-Path $logDirectory 'update.log'
$installer = '__INSTALLER_PATH__'
$installKey = '__INSTALL_KEY__'
$readyPath = '__READY_PATH__'
$appProcessId = __APP_PROCESS_ID__
$expectedVersion = '__EXPECTED_VERSION__'
$scriptRevision = '1.6.1-diagnostics'

function Write-UpdateLog {
    param([string]$Message)
    $timestamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
    $line = "[$timestamp] $Message"
    try {
        Add-Content -LiteralPath $logPath -Value $line -Encoding UTF8 -ErrorAction Stop
    } catch {
        $fallback = Join-Path $env:TEMP 'MiniNotes-update-helper.log'
        Add-Content -LiteralPath $fallback -Value $line -Encoding UTF8
    }
}

try {
    New-Item -ItemType Directory -Path $logDirectory -Force | Out-Null
    Write-UpdateLog "Update helper started. Script revision: $scriptRevision. Target version: $expectedVersion."
    Add-Type -AssemblyName System.Windows.Forms
    Set-Content -LiteralPath $readyPath -Value 'ready' -Encoding ASCII
    Write-UpdateLog 'Update helper initialization confirmed to the application.'

    # Ask every running MiniNotes instance to close normally first.
    $processDeadline = (Get-Date).AddSeconds(25)
    while ((Get-Date) -lt $processDeadline) {
        $running = @(Get-Process -Name 'MiniNotes' -ErrorAction SilentlyContinue)
        if ($running.Count -eq 0) {
            break
        }

        foreach ($process in $running) {
            try {
                if ($process.MainWindowHandle -ne 0) {
                    [void]$process.CloseMainWindow()
                }
            } catch {
                Write-UpdateLog "Could not request graceful close for process $($process.Id): $($_.Exception.Message)"
            }
        }
        Start-Sleep -Seconds 1
    }

    # Do not let a hidden/tray instance keep the installer from replacing files.
    $remaining = @(Get-Process -Name 'MiniNotes' -ErrorAction SilentlyContinue)
    if ($remaining.Count -gt 0) {
        $remainingIds = ($remaining | ForEach-Object { $_.Id }) -join ', '
        Write-UpdateLog "Graceful close timed out. Force-stopping remaining MiniNotes process IDs: $remainingIds"
        foreach ($process in $remaining) {
            try {
                Stop-Process -Id $process.Id -Force -ErrorAction Stop
            } catch {
                Write-UpdateLog "Could not stop process $($process.Id): $($_.Exception.Message)"
            }
        }
        Start-Sleep -Seconds 2
    }

    $remaining = @(Get-Process -Name 'MiniNotes' -ErrorAction SilentlyContinue)
    if ($remaining.Count -gt 0) {
        $remainingIds = ($remaining | ForEach-Object { $_.Id }) -join ', '
        throw "MiniNotes processes are still running after close attempts. Process IDs: $remainingIds"
    }

    Write-UpdateLog "All MiniNotes processes are closed. Previous app process ID: $appProcessId. Starting installer."
    $result = Start-Process -FilePath $installer -ArgumentList @('/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART') -Wait -PassThru
    Write-UpdateLog "Installer finished with exit code $($result.ExitCode)."
    if ($result.ExitCode -ne 0) {
        throw "Installer exited with code $($result.ExitCode)."
    }

    $entry = Get-ItemProperty -Path $installKey -Name InstallLocation -ErrorAction SilentlyContinue
    $installDir = $entry.InstallLocation
    if (-not $installDir) {
        $installDir = Join-Path $env:LOCALAPPDATA 'Programs\MiniNotes'
    }
    $appPath = Join-Path $installDir 'MiniNotes.exe'
    if (-not (Test-Path -LiteralPath $appPath -PathType Leaf)) {
        throw "MiniNotes.exe was not found at the expected location: $appPath"
    }

    $installedVersion = $null
    for ($attempt = 0; $attempt -lt 10; $attempt++) {
        $entry = Get-ItemProperty -Path $installKey -Name DisplayVersion -ErrorAction SilentlyContinue
        if ($entry -and $entry.DisplayVersion) {
            $installedVersion = [string]$entry.DisplayVersion
            if ($installedVersion -eq $expectedVersion) { break }
        }
        Start-Sleep -Seconds 1
    }
    if (-not $installedVersion) {
        throw "Could not read the installed version from the Windows uninstall registry entry."
    }
    if ($installedVersion -ne $expectedVersion) {
        throw "Version verification failed. Expected $expectedVersion but found $installedVersion."
    }

    $installedFile = Get-Item -LiteralPath $appPath
    Write-UpdateLog "Verified application file: $appPath (modified $($installedFile.LastWriteTime))."
    Write-UpdateLog "Verified installed version: $installedVersion."
    Write-UpdateLog 'Update completed. Launching MiniNotes.'
    [System.Windows.Forms.MessageBox]::Show('MiniNotes was updated successfully.', 'MiniNotes update', 'OK', 'Information') | Out-Null
    Start-Process -FilePath $appPath
} catch {
    $errorText = $_.Exception.Message
    try {
        Write-UpdateLog "UPDATE FAILED: $errorText"
        Write-UpdateLog "PowerShell error details: $($_ | Out-String)"
    } catch {}
    $message = 'MiniNotes could not be updated.' + [Environment]::NewLine + $errorText + [Environment]::NewLine + [Environment]::NewLine + 'Log: ' + $logPath
    try {
        [System.Windows.Forms.MessageBox]::Show($message, 'MiniNotes update', 'OK', 'Error') | Out-Null
    } catch {}
    exit 1
} finally {
    # The Python parent removes the ready marker after acknowledging startup.
    Remove-Item -LiteralPath $installer -Force -ErrorAction SilentlyContinue
}
exit 0
"""
        target_version = str(expected_version or "").strip()
        if not re.fullmatch(r"\d+\.\d+\.\d+", target_version):
            raise ValueError("A valid target version is required to install this update.")
        ready_path = str(Path(installer_path).with_name("update-helper.ready")).replace("'", "''")
        script = script.replace("__APP_PROCESS_ID__", str(process_id))
        script = script.replace("__INSTALLER_PATH__", installer)
        script = script.replace("__INSTALL_KEY__", install_key)
        script = script.replace("__READY_PATH__", ready_path)
        script = script.replace("__EXPECTED_VERSION__", target_version)
        script_path = Path(installer_path).with_name("install-update.ps1")
        script_path.write_text(script, encoding="utf-8-sig")
        powershell_path = Path(os.environ.get("SystemRoot", r"C:\\Windows")) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
        if not powershell_path.is_file():
            raise RuntimeError("Windows PowerShell was not found.")

        creation_flags = (
            getattr(subprocess, "DETACHED_PROCESS", 0)
            | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        )
        # Capture PowerShell startup/parser errors even if the script never
        # reaches its own logging code.
        local_log_dir = Path(os.environ.get("LOCALAPPDATA", tempfile.gettempdir())) / "MiniNotes"
        local_log_dir.mkdir(parents=True, exist_ok=True)
        diagnostic_log = local_log_dir / "update.log"
        fallback_log = Path(tempfile.gettempdir()) / "MiniNotes-update-helper.log"
        startup_message = (
            f"\n[{__import__('datetime').datetime.now():%Y-%m-%d %H:%M:%S}] "
            f"Launching PowerShell helper for version {target_version}.\n"
            f"Script: {script_path}\nPowerShell: {powershell_path}\n"
        )
        for log_path in (diagnostic_log, fallback_log):
            with log_path.open("a", encoding="utf-8") as log_file:
                log_file.write(startup_message)

        with fallback_log.open("a", encoding="utf-8") as helper_output:
            update_process = subprocess.Popen(
                [
                    str(powershell_path),
                    "-NoProfile",
                    "-WindowStyle",
                    "Hidden",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-File",
                    str(script_path),
                ],
                creationflags=creation_flags,
                close_fds=True,
                stdout=helper_output,
                stderr=subprocess.STDOUT,
            )

        # Wait for the helper to initialize its logging and load the required
        # Windows components before allowing the application to close.
        import time
        ready_file = Path(ready_path)
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            if ready_file.is_file():
                # A ready marker confirms startup even if the helper has already
                # completed its work. Do not require the process to remain alive.
                try:
                    ready_file.unlink()
                except OSError:
                    pass
                return True
            if update_process.poll() is not None:
                break
            time.sleep(0.1)

        exit_code = update_process.poll()
        if exit_code is None:
            try:
                update_process.terminate()
                update_process.wait(timeout=3)
            except Exception:
                pass
            raise RuntimeError("The update helper did not finish its startup check within 10 seconds.")
        diagnostic_tail = ""
        try:
            diagnostic_tail = fallback_log.read_text(encoding="utf-8", errors="replace")[-3000:]
        except OSError:
            pass
        raise RuntimeError(
            f"Update helper exited before confirming startup (exit code {exit_code}). "
            f"Diagnostic log: {fallback_log}. Details: {diagnostic_tail[-1200:]}"
        )

    if system == "Darwin":
        if not getattr(sys, "frozen", False):
            raise RuntimeError("Automatic macOS installation requires the packaged app.")
        current_executable = Path(sys.executable).resolve()
        app_bundle = current_executable.parents[2]
        if app_bundle.suffix != ".app" or not app_bundle.exists():
            raise RuntimeError("Could not locate the installed MiniNotes.app bundle.")
        work_dir = Path(installer_path).parent
        extracted_dir = work_dir / "extracted"
        extracted_dir.mkdir(exist_ok=True)
        _validate_zip_paths(installer_path, extracted_dir)
        subprocess.run(["/usr/bin/ditto", "-x", "-k", installer_path, str(extracted_dir)], check=True)
        candidates = list(extracted_dir.rglob("MiniNotes.app"))
        if not candidates:
            raise RuntimeError("The downloaded update does not contain MiniNotes.app.")
        new_bundle = candidates[0]
        pid = os.getpid()
        target, source, cleanup = str(app_bundle), str(new_bundle), str(work_dir)
        shell_command = (
            f"while kill -0 {pid} 2>/dev/null; do sleep 1; done; "
            f"/usr/bin/ditto {_shell_quote(source)} {_shell_quote(target)}.new && "
            f"/bin/rm -rf {_shell_quote(target)} && "
            f"/bin/mv {_shell_quote(target)}.new {_shell_quote(target)} && "
            f"/usr/bin/open {_shell_quote(target)}; /bin/rm -rf {_shell_quote(cleanup)}"
        )
        if os.access(str(app_bundle.parent), os.W_OK):
            script_path = work_dir / "install-update.sh"
            script_path.write_text("#!/bin/bash\n" + shell_command + "\n", encoding="utf-8")
            script_path.chmod(0o700)
            subprocess.Popen(["/bin/bash", str(script_path)], start_new_session=True)
        else:
            applescript_command = 'do shell script "' + shell_command.replace("\\", "\\\\").replace('"', '\\"') + '" with administrator privileges'
            subprocess.Popen(["/usr/bin/osascript", "-e", applescript_command], start_new_session=True)
        return True

    raise RuntimeError("Automatic updates are not supported on this operating system.")
def _shell_quote(value):
    """Quote a path for a POSIX shell command."""
    return "'" + str(value).replace("'", "'\\''") + "'"
