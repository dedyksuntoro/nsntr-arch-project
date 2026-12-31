#!/usr/bin/env python3
"""
Fetch & cache GNOME Shell extensions (Dash to Panel, Dash to Dock, ArcMenu)
and GTK/Shell themes (Fluent-gtk-theme, WhiteSur-gtk-theme) for NSNTR Linux.

All downloads are cached locally under ./branding/ so subsequent ISO builds
work fast and offline. Any network failure degrades gracefully with warnings.
"""

import json
import os
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AIROOTFS = ROOT / "distro" / "profile" / "airootfs"
EXT_CACHE = ROOT / "branding" / "gnome-extensions-cache"
EXT_TARGET = AIROOTFS / "usr" / "share" / "gnome-shell" / "extensions"
SCHEMAS_TARGET = AIROOTFS / "usr" / "share" / "glib-2.0" / "schemas"
THEMES_CACHE = ROOT / "branding" / "themes-cache"
THEMES_TARGET = AIROOTFS / "usr" / "share" / "themes"
ICONS_CACHE = ROOT / "branding" / "icons-cache"
ICONS_TARGET = AIROOTFS / "usr" / "share" / "icons"

EXTENSIONS = [
    "dash-to-panel@jderose9.github.com",
    "dash-to-dock@micxgx.gmail.com",
    "arcmenu@arcmenu.com",
    "blur-my-shell@aunetx",
    "ding@rastersoft.com",
    "simple-weather@romanlefler.com",
    "just-perfection-desktop@just-perfection",
    "logomenu@aryan_k",
    "compiz-alike-magic-lamp-effect@hermes83.github.com",
]

USER_AGENT = "NSNTR-Linux-Builder/1.0 (+https://artmediadeveloper.web.id/)"


def http_get_bytes(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def parse_shell_ver(ver_str: str):
    parts = []
    for p in str(ver_str).split("."):
        try:
            parts.append(int(p))
        except ValueError:
            parts.append(0)
    return tuple(parts)


def stage_extension(uuid: str, force_update: bool = False) -> None:
    EXT_CACHE.mkdir(parents=True, exist_ok=True)
    EXT_TARGET.mkdir(parents=True, exist_ok=True)
    SCHEMAS_TARGET.mkdir(parents=True, exist_ok=True)

    cached_zip = EXT_CACHE / f"{uuid}.zip"
    dest_dir = EXT_TARGET / uuid

    if not cached_zip.is_file() or force_update:
        print(f"[GNOME] Checking latest extension: {uuid}")
        try:
            info_url = f"https://extensions.gnome.org/extension-info/?uuid={urllib.parse.quote(uuid)}"
            info = json.loads(http_get_bytes(info_url).decode("utf-8"))
            sv_map = info.get("shell_version_map", {})
            if not sv_map:
                print(f"[WARN] No shell_version_map for {uuid}")
                if not cached_zip.is_file():
                    return
            else:
                best_ver = max(sv_map.keys(), key=parse_shell_ver)
                pk = sv_map[best_ver]["pk"]
                dl_url = f"https://extensions.gnome.org/download-extension/{urllib.parse.quote(uuid)}.shell-extension.zip?version_tag={pk}"
                print(f"[GNOME] Downloading {uuid} (shell {best_ver}, pk={pk})...")
                data = http_get_bytes(dl_url, timeout=60)
                cached_zip.write_bytes(data)
        except Exception as exc:
            print(f"[WARN] Failed to fetch {uuid} (offline?): {exc}")
            if not cached_zip.is_file():
                return

    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    try:
        with zipfile.ZipFile(cached_zip, "r") as zf:
            zf.extractall(dest_dir)
            # Restore Unix execute permissions from zip external_attr (required for e.g. ding/app/ding.js)
            for info in zf.infolist():
                mode = info.external_attr >> 16
                extracted = dest_dir / info.filename
                if extracted.is_file():
                    if mode & 0o111:
                        extracted.chmod(mode & 0o777)
                    elif extracted.name == "ding.js":
                        extracted.chmod(0o755)
    except Exception as exc:
        print(f"[WARN] Failed to extract {cached_zip}: {exc}")
        cached_zip.unlink(missing_ok=True)
        return

    # Ensure GNOME 50/51 compatibility in metadata.json
    meta_path = dest_dir / "metadata.json"
    if meta_path.is_file():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            svs = [str(v) for v in meta.get("shell-version", [])]
            for v in ("48", "49", "50", "51"):
                if v not in svs:
                    svs.append(v)
            meta["shell-version"] = svs
            meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        except Exception as exc:
            print(f"[WARN] Could not patch metadata.json for {uuid}: {exc}")

    # Compile extension schemas & copy to global schemas dir for gsettings CLI
    ext_schemas = dest_dir / "schemas"
    if ext_schemas.is_dir():
        for xml in ext_schemas.glob("*.gschema.xml"):
            shutil.copy2(xml, SCHEMAS_TARGET / xml.name)
        if shutil.which("glib-compile-schemas"):
            subprocess.run(["glib-compile-schemas", str(ext_schemas)], check=False)

    print(f"[GNOME] Staged extension: {uuid}")


def stage_gtk_theme(name: str, repo_url: str, check_dir: str, install_args: list[str]) -> None:
    THEMES_CACHE.mkdir(parents=True, exist_ok=True)
    THEMES_TARGET.mkdir(parents=True, exist_ok=True)

    if (THEMES_TARGET / check_dir).is_dir():
        print(f"[GNOME] Theme already staged: {check_dir}")
        return

    repo_dir = THEMES_CACHE / name
    if not repo_dir.is_dir():
        print(f"[GNOME] Cloning {name}...")
        res = subprocess.run(
            ["git", "clone", "--depth=1", repo_url, str(repo_dir)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
        if res.returncode != 0:
            print(f"[WARN] Could not clone {name} (offline?): {res.stderr.strip()}")
            return

    installer = repo_dir / "install.sh"
    if not installer.is_file():
        print(f"[WARN] Installer not found for {name}: {installer}")
        return

    print(f"[GNOME] Installing {name} into ISO...")
    cmd = ["bash", str(installer), "-d", str(THEMES_TARGET)] + install_args
    res = subprocess.run(cmd, cwd=str(repo_dir), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        print(f"[WARN] {name} install.sh exited {res.returncode}: {res.stderr.strip()[:300]}")
    else:
        print(f"[GNOME] Staged theme: {name}")


def stage_whitesur_release() -> None:
    THEMES_CACHE.mkdir(parents=True, exist_ok=True)
    THEMES_TARGET.mkdir(parents=True, exist_ok=True)

    if (THEMES_TARGET / "WhiteSur-Light").is_dir() and (THEMES_TARGET / "WhiteSur-Dark").is_dir():
        print("[GNOME] Theme already staged: WhiteSur-Light / WhiteSur-Dark")
        return

    repo_dir = THEMES_CACHE / "WhiteSur-gtk-theme"
    if not repo_dir.is_dir():
        print("[GNOME] Cloning WhiteSur-gtk-theme...")
        res = subprocess.run(
            ["git", "clone", "--depth=1", "https://github.com/vinceliuice/WhiteSur-gtk-theme.git", str(repo_dir)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
        if res.returncode != 0:
            print(f"[WARN] Could not clone WhiteSur-gtk-theme (offline?): {res.stderr.strip()}")
            return

    release_dir = repo_dir / "release"
    extracted = 0
    for variant in ("WhiteSur-Light.tar.xz", "WhiteSur-Dark.tar.xz"):
        archive = release_dir / variant
        if archive.is_file():
            print(f"[GNOME] Extracting prebuilt {variant}...")
            res = subprocess.run(
                ["tar", "-xJf", str(archive), "-C", str(THEMES_TARGET)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True,
            )
            if res.returncode == 0:
                extracted += 1
            else:
                print(f"[WARN] Failed extracting {variant}: {res.stderr.strip()}")
    if extracted:
        print(f"[GNOME] Staged WhiteSur-gtk-theme ({extracted} variants)")
    else:
        print("[WARN] No prebuilt WhiteSur release archives found")


def stage_mactahoe() -> None:
    THEMES_CACHE.mkdir(parents=True, exist_ok=True)
    THEMES_TARGET.mkdir(parents=True, exist_ok=True)

    if (THEMES_TARGET / "MacTahoe-Light").is_dir() and (THEMES_TARGET / "MacTahoe-Dark").is_dir():
        print("[GNOME] Theme already staged: MacTahoe-Light / MacTahoe-Dark")
        return

    repo_dir = THEMES_CACHE / "MacTahoe-gtk-theme"
    if not repo_dir.is_dir():
        print("[GNOME] Cloning MacTahoe-gtk-theme...")
        res = subprocess.run(
            ["git", "clone", "--depth=1", "https://github.com/vinceliuice/MacTahoe-gtk-theme.git", str(repo_dir)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
        if res.returncode != 0:
            print(f"[WARN] Could not clone MacTahoe-gtk-theme (offline?): {res.stderr.strip()}")
            return

    # Prefer prebuilt release tarballs if shipped (fast, no sassc/sudo)
    release_dir = repo_dir / "release"
    extracted = 0
    if release_dir.is_dir():
        for variant in ("MacTahoe-Light.tar.xz", "MacTahoe-Dark.tar.xz"):
            archive = release_dir / variant
            if archive.is_file():
                print(f"[GNOME] Extracting prebuilt {variant}...")
                res = subprocess.run(
                    ["tar", "-xJf", str(archive), "-C", str(THEMES_TARGET)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE,
                    text=True,
                )
                if res.returncode == 0:
                    extracted += 1
    if extracted:
        print(f"[GNOME] Staged MacTahoe-gtk-theme ({extracted} prebuilt variants)")
        return

    installer = repo_dir / "install.sh"
    if installer.is_file():
        print("[GNOME] Installing MacTahoe-gtk-theme via install.sh...")
        res = subprocess.run(
            ["bash", str(installer), "-d", str(THEMES_TARGET), "-c", "light", "-c", "dark", "-b"],
            cwd=str(repo_dir),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
        if res.returncode == 0:
            print("[GNOME] Staged MacTahoe-gtk-theme (blur variants)")
        else:
            print(f"[WARN] MacTahoe install.sh exited {res.returncode}: {res.stderr.strip()[:300]}")


def stage_mactahoe_icons() -> None:
    ICONS_CACHE.mkdir(parents=True, exist_ok=True)
    ICONS_TARGET.mkdir(parents=True, exist_ok=True)

    if (ICONS_TARGET / "MacTahoe").is_dir():
        print("[GNOME] Icon theme already staged: MacTahoe")
        return

    repo_dir = ICONS_CACHE / "MacTahoe-icon-theme"
    if not repo_dir.is_dir():
        print("[GNOME] Cloning MacTahoe-icon-theme...")
        res = subprocess.run(
            ["git", "clone", "--depth=1", "https://github.com/vinceliuice/MacTahoe-icon-theme.git", str(repo_dir)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
        if res.returncode != 0:
            print(f"[WARN] Could not clone MacTahoe-icon-theme (offline?): {res.stderr.strip()}")
            return

    installer = repo_dir / "install.sh"
    if installer.is_file():
        print("[GNOME] Installing MacTahoe-icon-theme into ISO...")
        res = subprocess.run(
            ["bash", str(installer), "-d", str(ICONS_TARGET)],
            cwd=str(repo_dir),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
        if res.returncode == 0:
            print("[GNOME] Staged icon theme: MacTahoe")
        else:
            print(f"[WARN] MacTahoe-icon-theme install.sh exited {res.returncode}: {res.stderr.strip()[:300]}")


def main() -> int:
    force_update = "--update" in sys.argv
    for uuid in EXTENSIONS:
        stage_extension(uuid, force_update=force_update)

    # Windows 11 style GTK/Shell theme (rounded corners ala AnduinOS: Fluent-round-Dark & Fluent-round-Light)
    stage_gtk_theme(
        "Fluent-gtk-theme",
        "https://github.com/vinceliuice/Fluent-gtk-theme.git",
        "Fluent-round-Dark",
        ["-c", "dark", "-c", "light", "--tweaks", "round"],
    )

    # macOS Tahoe style GTK/Shell theme & icons (Liquid Glass + traffic-light buttons)
    stage_mactahoe()
    stage_mactahoe_icons()

    # WhiteSur fallback (prebuilt release archives)
    stage_whitesur_release()

    return 0


if __name__ == "__main__":
    sys.exit(main())
