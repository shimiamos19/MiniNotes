"""Cross-platform update checker for MiniNotes.

The app only checks GitHub Releases and opens the official download link.
Updates are downloaded and installed manually by the user.
"""
import json
import platform
import urllib.request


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
        architecture = (
            "Apple-Silicon"
            if machine in ("arm64", "aarch64")
            else "Intel"
        )
        return f"MiniNotes-macOS-{architecture}.zip"
    return None


def check_for_update(current_version):
    """Return official release metadata when a newer compatible release exists."""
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
