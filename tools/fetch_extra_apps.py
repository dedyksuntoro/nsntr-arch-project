#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Downloads and stages Linux x86_64 releases of:
  - ArtCraft Office Suite (WordCraft, GridCraft, DeckCraft)
  - Mister Download Manager (MDM)
into distro/profile/airootfs/opt/ and /usr/bin + .desktop entries, cached in ./branding/apps-cache/.
"""

import json
import os
import shutil
import stat
import sys
import tarfile
import urllib.request

CACHE_DIR = "./branding/apps-cache"
AIROOTFS = "./distro/profile/airootfs"

APPS = [
    {
        "repo": "storytold/wordcraft",
        "bin": "wordcraft",
        "name": "WordCraft",
        "comment": "Modern Rust Word Processor by ArtCraft",
        "categories": "Office;WordProcessor;",
        "icon": "libreoffice-writer",
    },
    {
        "repo": "storytold/gridcraft",
        "bin": "gridcraft",
        "name": "GridCraft",
        "comment": "Modern Rust Spreadsheet by ArtCraft",
        "categories": "Office;Spreadsheet;",
        "icon": "libreoffice-calc",
    },
    {
        "repo": "storytold/deckcraft",
        "bin": "deckcraft",
        "name": "DeckCraft",
        "comment": "Modern Rust Presentation App by ArtCraft",
        "categories": "Office;Presentation;",
        "icon": "libreoffice-impress",
    },
    {
        "repo": "anefzaoui/misterdownloadmanager",
        "bin": "misterdownloadmanager",
        "name": "Mister Download Manager",
        "comment": "High-speed multi-connection download manager",
        "categories": "Network;FileTransfer;",
        "icon": "folder-download",
    },
]


def fetch_latest_asset(repo):
    url = f"https://api.github.com/repos/{repo}/releases/latest"
    req = urllib.request.Request(url, headers={"User-Agent": "NSNTR-Builder/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    assets = data.get("assets", [])
    # Prefer AppImage first, then linux x86_64 tar.gz
    for suffix in (".AppImage", "x86_64.tar.gz", "linux-x64.tar.gz", "linux.tar.gz", ".tar.gz"):
        for a in assets:
            name = a.get("name", "")
            low = name.lower()
            if "arm" in low or "aarch64" in low or "mac" in low or "win" in low or "sha256" in low or ".sig" in low:
                continue
            if low.endswith(suffix.lower()):
                return name, a["browser_download_url"]
    return None, None


def stage_app(app, force_update=False):
    bin_name = app["bin"]
    app_cache = os.path.join(CACHE_DIR, bin_name)
    opt_dir = os.path.join(AIROOTFS, "opt", bin_name)
    usr_bin = os.path.join(AIROOTFS, "usr/bin", bin_name)
    desktop_path = os.path.join(AIROOTFS, "usr/share/applications", f"{bin_name}.desktop")

    os.makedirs(app_cache, exist_ok=True)
    os.makedirs(os.path.dirname(usr_bin), exist_ok=True)
    os.makedirs(os.path.dirname(desktop_path), exist_ok=True)

    # Check if already cached
    cached_files = [f for f in os.listdir(app_cache) if not f.startswith(".")]
    asset_path = os.path.join(app_cache, cached_files[0]) if cached_files else None

    if not asset_path or force_update:
        try:
            name, dl_url = fetch_latest_asset(app["repo"])
            if not dl_url:
                print(f"[WARN] No Linux x86_64 release asset found for {app['repo']}")
                if not asset_path:
                    return
            else:
                target_cache = os.path.join(app_cache, name)
                if asset_path and os.path.abspath(asset_path) == os.path.abspath(target_cache):
                    print(f"[UP-TO-DATE] {app['name']} ({name})")
                else:
                    # Remove older cached versions before downloading newer release
                    for old in cached_files:
                        try:
                            os.remove(os.path.join(app_cache, old))
                        except OSError:
                            pass
                    asset_path = target_cache
                    print(f"[UPDATE] Downloading {app['name']} ({name})...")
                    req = urllib.request.Request(dl_url, headers={"User-Agent": "NSNTR-Builder/1.0"})
                    with urllib.request.urlopen(req, timeout=180) as r, open(asset_path, "wb") as out:
                        shutil.copyfileobj(r, out)
        except Exception as exc:
            print(f"[WARN] Failed to fetch {app['repo']}: {exc}")
            if not asset_path:
                return

    if os.path.isdir(opt_dir):
        shutil.rmtree(opt_dir, ignore_errors=True)
    os.makedirs(opt_dir, exist_ok=True)

    if asset_path.lower().endswith(".appimage"):
        target_app = os.path.join(opt_dir, f"{bin_name}.AppImage")
        shutil.copy2(asset_path, target_app)
        os.chmod(target_app, 0o755)
        wrapper = f"#!/usr/bin/env bash\nexec /opt/{bin_name}/{bin_name}.AppImage --no-sandbox \"$@\"\n"
        with open(usr_bin, "w", encoding="utf-8") as f:
            f.write(wrapper)
        os.chmod(usr_bin, 0o755)
    elif asset_path.lower().endswith(".tar.gz"):
        with tarfile.open(asset_path, "r:gz") as tf:
            tf.extractall(opt_dir)
        # Find main executable inside extracted directory
        exe_rel = None
        for root_d, _dirs, files in os.walk(opt_dir):
            for fn in files:
                full = os.path.join(root_d, fn)
                if fn.lower() in (bin_name, "mdm", "mister-download-manager", f"{bin_name}.bin") or (
                    os.access(full, os.X_OK) and not fn.endswith(".so") and not fn.endswith(".sh")
                ):
                    exe_rel = os.path.relpath(full, opt_dir)
                    os.chmod(full, 0o755)
                    break
            if exe_rel:
                break
        if not exe_rel:
            print(f"[WARN] Could not locate executable inside {asset_path}")
            return
        wrapper = f"#!/usr/bin/env bash\nexec /opt/{bin_name}/{exe_rel} \"$@\"\n"
        with open(usr_bin, "w", encoding="utf-8") as f:
            f.write(wrapper)
        os.chmod(usr_bin, 0o755)

    # Create .desktop launcher
    desktop_content = (
        "[Desktop Entry]\n"
        f"Name={app['name']}\n"
        f"Comment={app['comment']}\n"
        f"Exec=/usr/bin/{bin_name} %U\n"
        f"Icon={app['icon']}\n"
        "Terminal=false\n"
        "Type=Application\n"
        f"Categories={app['categories']}\n"
        "StartupNotify=true\n"
    )
    with open(desktop_path, "w", encoding="utf-8") as f:
        f.write(desktop_content)
    print(f"[OK] Staged {app['name']} -> /usr/bin/{bin_name}")


def main():
    force_update = "--update" in sys.argv
    os.makedirs(CACHE_DIR, exist_ok=True)
    for app in APPS:
        stage_app(app, force_update=force_update)


if __name__ == "__main__":
    main()
