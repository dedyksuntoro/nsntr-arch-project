<div align="center">

<img src="docs/screenshots/banner-logo.png" alt="NSNTR Linux" width="320" />

<h3>Modern Arch-Based Linux Distribution with 1-Click Windows 11 &amp; macOS Tahoe Experiences</h3>

<p>
  <a href="https://artmediadeveloper.web.id/nsntr"><img src="https://img.shields.io/badge/Website-artmediadeveloper.web.id-1793d1?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Website" /></a>
  <img src="https://img.shields.io/badge/Base-Arch%20Linux-1793d1?style=for-the-badge&logo=archlinux&logoColor=white" alt="Arch Linux" />
  <img src="https://img.shields.io/badge/Desktop-GNOME%2051%20Wayland-4A86CF?style=for-the-badge&logo=gnome&logoColor=white" alt="GNOME 51" />
  <img src="https://img.shields.io/badge/Installer-Calamares%20Offline-22c55e?style=for-the-badge&logo=linux&logoColor=white" alt="Calamares" />
  <img src="https://img.shields.io/badge/License-MIT-8b5cf6?style=for-the-badge" alt="License" />
</p>

<br />

<img src="docs/screenshots/hero.png" alt="NSNTR Linux Desktop" width="100%" />

</div>

---

## ✨ Why NSNTR Linux?

**NSNTR Linux** brings the rolling-release speed and power of **Arch Linux** together with a refined, out-of-the-box **GNOME 51 (Wayland)** desktop built for everyday users, creators, and developers.

Switch effortlessly between a **Windows 11-inspired desktop** and a **macOS Tahoe Liquid Glass desktop** in a single click via **NSNTR Hub** — no manual tweaking required.

- **Two Complete Desktop Styles in One Click** — Switch between **NSNTR Fluent** (Windows 11) and **NSNTR Aqua** (macOS Tahoe) anytime via **NSNTR Hub**.
- **Clean, Familiar App Menu** — Stripped of confusing technical clutter so everyday users immediately feel at home.
- **Ready Out of the Box** — Pre-configured with **ArtCraft Office** (WordCraft, GridCraft, DeckCraft), **Firefox**, **Mister Download Manager** (+ Firefox integration), **VLC**, and **GNOME Software + Flathub**.
- **100% Offline Calamares Installer** — Install directly from the Live ISO with full branding from GRUB and Plymouth to GDM and GNOME Settings.
- **Developer-Ready Foundation** — PipeWire audio, Btrfs support, Fastfetch with custom NSNTR ASCII art, Docker/Podman, Git, and Zsh ready to go.

---

## 🎨 Desktop Showcase

### 🪟 NSNTR Fluent — Windows 11 Style *(Default)*
Centered translucent bottom taskbar, Windows 11 Start Menu (`ArcMenu`), `Fluent-round-Dark` rounded windows, `Win11-dark` icons, right-side window controls, weather widget, and desktop icons.

<img src="docs/screenshots/fluent.png" alt="NSNTR Fluent Windows 11 Style" width="100%" />

---

### 🍎 NSNTR Aqua — macOS Tahoe Style *(Liquid Glass)*
Frosted Liquid Glass windows (`MacTahoe-Light`), authentic left traffic-light buttons, sleek top bar with NSNTR logo menu on the left and clock on the right, floating auto-hide glass dock (*dodge windows*), `MacTahoe` icons, and Genie minimize animation.

<img src="docs/screenshots/aqua.png" alt="NSNTR Aqua macOS Tahoe Style" width="100%" />

---

### 🎛️ NSNTR Hub — 1-Click Theme Switcher & Quick Actions
Automatically adapts to your system language (**English / Bahasa Indonesia**) and Dark/Light mode, with instant theme switching and system shortcuts.

<img src="docs/screenshots/hub.png" alt="NSNTR Hub" width="100%" />

---

## 📦 What's Included

| Category | Included Software |
| :--- | :--- |
| **Desktop & Core** | GNOME 51 (Wayland), GDM, Nautilus (Files), Console, Text Editor, Loupe (Image Viewer), Papers (PDF), Calculator, File Roller, System Monitor |
| **Office Suite** | **ArtCraft Office** — WordCraft, GridCraft, DeckCraft |
| **Internet & Media** | Firefox, **Mister Download Manager** (+ Firefox Extension), VLC Media Player |
| **Software Store** | GNOME Software pre-configured with **Flathub (Flatpak)** |
| **Developer Tools** | Git, GitHub CLI, Lazygit, Docker, Docker Compose, Podman, Buildah, Distrobox, Toolbox, `base-devel` |
| **System & Boot** | GRUB (UEFI) & Syslinux (BIOS) themed, Plymouth animated splash, Calamares Offline Installer, PipeWire, TLP, `zram-generator`, `spice-vdagent` |

---

## 🚀 Building the ISO

### Prerequisites
- An Arch Linux (or Arch-based) host system
- `archiso`, `git`, `python`, `imagemagick`, and `qemu-system-x86_64` (optional for testing)
- At least **20 GB** free disk space and **8 GB+ RAM**

```bash
sudo pacman -S archiso git python imagemagick qemu-system-x86_64 edk2-ovmf
```

### Build Commands

```bash
# Clone the repository
git clone https://github.com/<username>/nsntr-arch-project.git
cd nsntr-arch-project

# Fast development build (zstd level 1 — ~5–10x faster for testing)
sudo ./build.sh --fast

# Fast build + check & update latest ArtCraft Office, MDM, and GNOME extensions
sudo ./build.sh --fast --update-apps

# Full release build (maximum zstd level 19 compression for smallest ISO)
sudo ./build.sh

# Build and immediately test in QEMU (UEFI)
sudo ./build.sh --fast -t
```

### Build Options

| Flag | Description |
| :--- | :--- |
| `-f, --fast` | Fast dev build (`zstd` level 1 + reuses cached Plymouth frames) |
| `-u, --update-apps` | Checks and downloads the latest ArtCraft Office, MDM, and GNOME extension releases |
| `-t, --test` | Launches the built ISO in QEMU (UEFI mode) right after build |
| `-v, --verbose` | Enables verbose `mkarchiso` output |
| `-p, --profile DIR` | Custom archiso profile directory (default: `./distro/profile`) |
| `-w, --work DIR` | Custom build work directory (default: `./build`) |
| `-o, --output DIR` | Custom ISO output directory (default: `./out`) |

### Live ISO Credentials
- **Username**: `liveuser` *(auto-login enabled in Live session; disabled automatically after installation)*
- **Password**: *(empty — passwordless `sudo` enabled in Live session)*

---

## 🗂️ Project Structure

```text
nsntr-arch-project/
├── build.sh                        # Main ISO builder (auto-stages themes, icons, extensions & apps)
├── tools/
│   ├── fetch_gnome_assets.py       # Fetches & caches GNOME 51 extensions, Fluent & MacTahoe themes
│   └── fetch_extra_apps.py         # Fetches & caches ArtCraft Office & Mister Download Manager
├── branding/
│   ├── logo/                       # Official NSNTR logos, boot animations & GRUB background
│   ├── wallpaper/                  # Official NSNTR wallpapers
│   └── ilustrasi/                  # Calamares installer slideshow illustrations
├── docs/
│   └── screenshots/                # Live ISO desktop screenshots
└── distro/
    └── profile/                    # Archiso profile
        ├── profiledef.sh           # ISO metadata, permissions & compression settings
        ├── packages.x86_64         # Curated GNOME 51 package list
        ├── grub/ & syslinux/       # Bootloader themes & configurations
        └── airootfs/               # Root filesystem overlay
            ├── usr/bin/            # nsntr-hub, nsntr-theme, nsntrlinux-installer, scripts
            ├── usr/share/          # GSettings overrides, branding, icons, desktop entries
            └── etc/                # GDM, Calamares, Flathub, Firefox policies, Polkit, pacman hooks
```

---

## 🔗 Links & Community

- 🌐 **Official Website**: [https://artmediadeveloper.web.id/nsntr](https://artmediadeveloper.web.id/nsntr)
- 📖 **Documentation**: [https://artmediadeveloper.web.id/nsntr/doc](https://artmediadeveloper.web.id/nsntr/doc)
- 💬 **Support**: [https://artmediadeveloper.web.id/nsntr/support](https://artmediadeveloper.web.id/nsntr/support)

---

## 📄 License

Project scripts and configuration files are licensed under the **MIT License**.  
NSNTR Linux logos, illustrations, and branding assets remain the property of **NSNTR Linux / Art Media Developer**.
