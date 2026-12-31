#!/usr/bin/env bash
# NSNTR Linux ISO Build Script
# Usage: ./build.sh [options]

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default values
PROFILE_DIR="./distro/profile"
WORK_DIR="./build"
OUTPUT_DIR="./out"
VERBOSE=false
TEST_ISO=false
FAST_BUILD=false
UPDATE_APPS=false

# Function to print colored output
print_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
print_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
print_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
print_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# Help function
show_help() {
    cat << EOF
NSNTR Linux ISO Build Script

Usage: $0 [OPTIONS]

OPTIONS:
    -h, --help          Show this help message
    -p, --profile DIR   Profile directory (default: ./distro/profile)
    -w, --work DIR      Work directory (default: ./build)
    -o, --output DIR    Output directory (default: ./out)
    -v, --verbose       Enable verbose output
    -f, --fast          Fast dev build (zstd level 1, skip GIF re-extract; ~5-10x faster)
    -u, --update-apps   Check & download latest ArtCraft Office, MDM, and GNOME assets
    -t, --test          Test ISO with QEMU after build

EXAMPLES:
    $0                          # Full release build (high compression)
    $0 --fast                   # Fast dev/test build (recommended for testing)
    $0 --fast -t                # Fast build and test immediately in QEMU

EOF
}

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_help
            exit 0
            ;;
        -p|--profile)
            PROFILE_DIR="$2"
            shift 2
            ;;
        -w|--work)
            WORK_DIR="$2"
            shift 2
            ;;
        -o|--output)
            OUTPUT_DIR="$2"
            shift 2
            ;;
        -v|--verbose)
            VERBOSE=true
            shift
            ;;
        -f|--fast)
            FAST_BUILD=true
            shift
            ;;
        -u|--update-apps)
            UPDATE_APPS=true
            shift
            ;;
        -t|--test)
            TEST_ISO=true
            shift
            ;;
        *)
            print_error "Unknown option: $1"
            show_help
            exit 1
            ;;
    esac
done

# Check if running as root
if [[ $EUID -ne 0 ]]; then
    print_error "This script must be run as root (use sudo)"
    exit 1
fi

# Check if archiso is installed
if ! command -v mkarchiso &> /dev/null; then
    print_error "archiso is not installed. Please install it with: pacman -S archiso"
    exit 1
fi

# Check if profile directory exists
if [[ ! -d "$PROFILE_DIR" ]]; then
    print_error "Profile directory not found: $PROFILE_DIR"
    exit 1
fi

# Check if profiledef.sh exists
if [[ ! -f "$PROFILE_DIR/profiledef.sh" ]]; then
    print_error "profiledef.sh not found in profile directory"
    exit 1
fi

print_info "Starting NSNTR Linux ISO build..."
print_info "Profile: $PROFILE_DIR"
print_info "Work directory: $WORK_DIR"
print_info "Output directory: $OUTPUT_DIR"

# Function to cleanly unmount any active mounts in WORK_DIR
cleanup_workdir_mounts() {
    local target_dir
    target_dir="$(realpath -m "$WORK_DIR" 2>/dev/null || echo "$WORK_DIR")"
    if [[ -d "$target_dir" || -d "$WORK_DIR" ]]; then
        for sub in x86_64/airootfs/proc x86_64/airootfs/sys x86_64/airootfs/dev/pts x86_64/airootfs/dev x86_64/airootfs/run; do
            if mountpoint -q "$target_dir/$sub" 2>/dev/null; then
                umount -l "$target_dir/$sub" 2>/dev/null || true
            fi
        done
        local mounts
        mounts="$(awk '{print $2}' /proc/mounts 2>/dev/null | grep -E "^$target_dir(/|$)" || true)"
        if [[ -n "$mounts" ]]; then
            echo "$mounts" | sort -r | while read -r mp; do
                mp="$(printf '%b' "$mp")"
                if [[ -n "$mp" ]]; then
                    umount -l "$mp" 2>/dev/null || true
                fi
            done
        fi
        umount -Rfl "$target_dir" 2>/dev/null || true
        sleep 0.5
    fi
}

trap cleanup_workdir_mounts EXIT INT TERM

# Always clean old build and output before building
print_warning "Cleaning old build files..."
cleanup_workdir_mounts
rm -rf "$WORK_DIR"
rm -f "$OUTPUT_DIR"/*.iso
rm -f "$PROFILE_DIR/airootfs/etc/skel/.bashrc"

# Create directories
mkdir -p "$WORK_DIR" "$OUTPUT_DIR"

# Extract boot animation GIF to frames
BRANDING_DIR="./branding/logo"
BOOT_ANIM_GIF="$BRANDING_DIR/boot-animation-1920-1080.gif"
PLYMOUTH_THEME_DIR="$PROFILE_DIR/airootfs/usr/share/plymouth/themes/nsntrlinux"

if [[ -f "$BOOT_ANIM_GIF" ]]; then
    if [[ "$FAST_BUILD" == true && -f "$PLYMOUTH_THEME_DIR/frames/frame-0.png" ]]; then
        print_info "Fast mode: reusing existing Plymouth boot animation frames"
    else
        print_info "Extracting boot animation from GIF..."
        rm -rf "$PLYMOUTH_THEME_DIR/frames"
        mkdir -p "$PLYMOUTH_THEME_DIR/frames"
        magick "$BOOT_ANIM_GIF" -coalesce "$PLYMOUTH_THEME_DIR/frames/frame-%d.png"
        FRAME_COUNT=$(ls "$PLYMOUTH_THEME_DIR/frames/"*.png 2>/dev/null | wc -l)
        print_success "Boot animation extracted: $FRAME_COUNT frames"
    fi
else
    print_warning "Boot animation GIF not found: $BOOT_ANIM_GIF"
fi

# Copy GRUB background from branding and sync GRUB theme to /usr/share/grub/themes (survives mkarchiso /boot cleanup)
GRUB_BG="$BRANDING_DIR/latar_belakang_grub.png"
GRUB_THEME_DIR="$PROFILE_DIR/airootfs/boot/grub/nsntr-grub-theme"
GRUB_THEME_USR_DIR="$PROFILE_DIR/airootfs/usr/share/grub/themes/nsntr-grub-theme"
GRUB_THEME_PROFILE_DIR="$PROFILE_DIR/grub/nsntr-grub-theme"

if [[ -f "$GRUB_BG" && -d "$GRUB_THEME_PROFILE_DIR" ]]; then
    print_info "Copying GRUB background and syncing GRUB theme..."
    cp "$GRUB_BG" "$GRUB_THEME_PROFILE_DIR/background.png"
    if [[ -f "$BRANDING_DIR/logo_untuk_about.png" ]] && command -v magick &>/dev/null; then
        magick "$BRANDING_DIR/logo_untuk_about.png" -resize 32x32 "$GRUB_THEME_PROFILE_DIR/icons/nsntr.png" 2>/dev/null || true
        cp -f "$GRUB_THEME_PROFILE_DIR/icons/nsntr.png" "$GRUB_THEME_PROFILE_DIR/icons/nsntrlinux.png" 2>/dev/null || true
    fi
    mkdir -p "$PROFILE_DIR/airootfs/usr/share/grub/themes" "$PROFILE_DIR/airootfs/boot/grub"
    cp -rf "$GRUB_THEME_PROFILE_DIR" "$GRUB_THEME_USR_DIR"
    cp -rf "$GRUB_THEME_PROFILE_DIR" "$GRUB_THEME_DIR"
    if [[ -f "$PROFILE_DIR/grub/fonts/unicode.pf2" ]]; then
        cp -f "$PROFILE_DIR/grub/fonts/unicode.pf2" "$GRUB_THEME_USR_DIR/unicode.pf2"
    fi
    # Also update Syslinux splash background for BIOS mode
    if [[ -d "$PROFILE_DIR/syslinux" ]]; then
        magick "$GRUB_BG" -resize 640x480! "$PROFILE_DIR/syslinux/splash.png" 2>/dev/null || true
    fi
    print_success "GRUB background and theme synced"
elif [[ ! -f "$GRUB_BG" ]]; then
    print_warning "GRUB background not found: $GRUB_BG"
elif [[ ! -d "$GRUB_THEME_PROFILE_DIR" ]]; then
    print_warning "GRUB theme directory not found: $GRUB_THEME_PROFILE_DIR"
fi

# Copy OS Logo (square emblem) to Freedesktop icon theme paths for GNOME About & wide wordmark for GDM
OS_LOGO="$BRANDING_DIR/logo_untuk_about.png"
OS_WORDMARK="$BRANDING_DIR/logo_boot_screen.png"
if [[ -f "$OS_LOGO" ]]; then
    print_info "Updating OS logo in hicolor icon theme and pixmaps..."
    rm -f "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/scalable/apps/nsntrlinux"*.png \
          "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/scalable/apps/distro-nsntrlinux.png" \
          "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/"*/apps/nsntrlinux-logo-text*.png \
          "$PROFILE_DIR/airootfs/usr/share/pixmaps/nsntrlinux-logo-text"*.png 2>/dev/null || true
    for size in 48x48 64x64 96x96 128x128 256x256 512x512; do
        mkdir -p "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/$size/apps"
        if command -v magick &>/dev/null; then
            magick "$OS_LOGO" -background none -gravity center -resize "$size" -extent "$size" \
                "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/$size/apps/nsntrlinux-logo.png" 2>/dev/null || \
                cp -f "$OS_LOGO" "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/$size/apps/nsntrlinux-logo.png"
        else
            cp -f "$OS_LOGO" "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/$size/apps/nsntrlinux-logo.png"
        fi
        cp -f "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/$size/apps/nsntrlinux-logo.png" "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/$size/apps/nsntrlinux-logo-dark.png"
        cp -f "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/$size/apps/nsntrlinux-logo.png" "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/$size/apps/nsntrlinux.png"
        cp -f "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/$size/apps/nsntrlinux-logo.png" "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/$size/apps/distro-nsntrlinux.png"
    done
    mkdir -p "$PROFILE_DIR/airootfs/usr/share/pixmaps"
    mkdir -p "$PROFILE_DIR/airootfs/usr/share/nsntrlinux"
    cp -f "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/256x256/apps/nsntrlinux-logo.png" "$PROFILE_DIR/airootfs/usr/share/pixmaps/nsntrlinux-logo.png"
    cp -f "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/256x256/apps/nsntrlinux-logo.png" "$PROFILE_DIR/airootfs/usr/share/pixmaps/nsntrlinux-logo-dark.png"
    cp -f "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/256x256/apps/nsntrlinux-logo.png" "$PROFILE_DIR/airootfs/usr/share/pixmaps/nsntrlinux-logo"
    cp -f "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/256x256/apps/nsntrlinux-logo.png" "$PROFILE_DIR/airootfs/usr/share/pixmaps/nsntrlinux.png"
    cp -f "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/256x256/apps/nsntrlinux-logo.png" "$PROFILE_DIR/airootfs/usr/share/pixmaps/nsntrlinux"
    cp -f "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/256x256/apps/nsntrlinux-logo.png" "$PROFILE_DIR/airootfs/usr/share/nsntrlinux/nsntrlinux-logo.png"
    if [[ -f "$OS_WORDMARK" ]]; then
        cp -f "$OS_WORDMARK" "$PROFILE_DIR/airootfs/usr/share/nsntrlinux/boot-logo.png"
    fi
    print_success "OS logo updated (1:1 square for GNOME About, wordmark for GDM)"
elif [[ ! -f "$OS_LOGO" ]]; then
    print_warning "OS logo not found: $OS_LOGO"
fi

# Copy Fastfetch Logo for terminal sysinfo
FASTFETCH_LOGO="$BRANDING_DIR/logo_untuk_fastfetch.png"
if [[ -f "$FASTFETCH_LOGO" ]]; then
    mkdir -p "$PROFILE_DIR/airootfs/usr/share/nsntrlinux"
    cp "$FASTFETCH_LOGO" "$PROFILE_DIR/airootfs/usr/share/nsntrlinux/fastfetch-logo.png"
    python3 -c '
import subprocess, re, sys
try:
    out = subprocess.check_output(["magick", "'"$FASTFETCH_LOGO"'", "-resize", "32x16!", "txt:-"]).decode("utf-8")
    lines = out.strip().split("\n")[1:]
    grid = {}
    max_x, max_y = 0, 0
    for line in lines:
        m = re.match(r"^(\d+),(\d+):\s+\(([^)]+)\)\s+(#[0-9A-Fa-f]+)", line)
        if m:
            x, y = int(m.group(1)), int(m.group(2))
            vals = [int(v.strip()) for v in m.group(3).split(",")[:4]]
            r, g, b = vals[0], vals[1], vals[2]
            a = vals[3] if len(vals) > 3 else 255
            grid[(x, y)] = (r, g, b, a)
            if x > max_x: max_x = x
            if y > max_y: max_y = y
    res = []
    for y in range(max_y + 1):
        row = ""
        for x in range(max_x + 1):
            r, g, b, a = grid.get((x, y), (0,0,0,0))
            if a < 50:
                row += " "
            else:
                row += f"\033[38;2;{r};{g};{b}m█\033[0m"
        res.append(row)
    with open("'"$PROFILE_DIR/airootfs/usr/share/nsntrlinux/fastfetch-ascii.txt"'", "w") as f:
        f.write("\n".join(res) + "\n")
except Exception as e:
    pass
' 2>/dev/null || true
    print_success "Fastfetch logo and ASCII art updated"
fi

# Copy Installer Icon from branding
INSTALLER_ICON="$BRANDING_DIR/icon_untuk_aplikasi_installer_os.png"
if [[ -f "$INSTALLER_ICON" ]]; then
    print_info "Updating installer icons in hicolor theme and Calamares branding..."
    for size in 48x48 64x64 96x96 128x128 256x256 scalable; do
        mkdir -p "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/$size/apps"
        cp "$INSTALLER_ICON" "$PROFILE_DIR/airootfs/usr/share/icons/hicolor/$size/apps/nsntrlinux-installer.png"
    done
    mkdir -p "$PROFILE_DIR/airootfs/usr/share/pixmaps"
    mkdir -p "$PROFILE_DIR/airootfs/usr/share/nsntrlinux"
    mkdir -p "$PROFILE_DIR/airootfs/etc/calamares-nsntr/branding/nsntr"
    rm -rf "$PROFILE_DIR/airootfs/etc/calamares" 2>/dev/null || true
    cp "$INSTALLER_ICON" "$PROFILE_DIR/airootfs/usr/share/pixmaps/nsntrlinux-installer.png"
    cp "$INSTALLER_ICON" "$PROFILE_DIR/airootfs/usr/share/nsntrlinux/installer-icon.png"
    cp "$INSTALLER_ICON" "$PROFILE_DIR/airootfs/etc/calamares-nsntr/branding/nsntr/nsntrlinux-installer.png"
    WELCOME_LOGO="$BRANDING_DIR/logo_boot_screen.png"
    if [[ -f "$WELCOME_LOGO" ]]; then
        cp -f "$WELCOME_LOGO" "$PROFILE_DIR/airootfs/etc/calamares-nsntr/branding/nsntr/welcome.png"
    elif [[ -f "$OS_LOGO" ]]; then
        cp -f "$OS_LOGO" "$PROFILE_DIR/airootfs/etc/calamares-nsntr/branding/nsntr/welcome.png"
    else
        cp -f "$INSTALLER_ICON" "$PROFILE_DIR/airootfs/etc/calamares-nsntr/branding/nsntr/welcome.png"
    fi
    cp -f "$INSTALLER_ICON" "$PROFILE_DIR/airootfs/etc/calamares-nsntr/branding/nsntr/nsntrlinux-logo.png"
    # Copy slideshow illustrations from branding/ilustrasi
    ILUSTRASI_DIR="./branding/ilustrasi"
    if [[ -d "$ILUSTRASI_DIR" ]]; then
        cp -f "$ILUSTRASI_DIR"/* "$PROFILE_DIR/airootfs/etc/calamares-nsntr/branding/nsntr/" 2>/dev/null || true
        (
            cd "$PROFILE_DIR/airootfs/etc/calamares-nsntr/branding/nsntr"
            ln -sf "Operating system-rafiki.png" operating-system.png 2>/dev/null || true
            ln -sf "Mobile development-amico.png" mobile-development.png 2>/dev/null || true
            ln -sf "Nerd-amico.png" nerd-development.png 2>/dev/null || true
            ln -sf "Loading-cuate.png" loading.png 2>/dev/null || true
            ln -sf "Filing system-rafiki.png" filing-system.png 2>/dev/null || true
        )
    fi
    ln -sfn /usr/share/calamares/qml "$PROFILE_DIR/airootfs/etc/calamares-nsntr/qml"
    chmod +x "$PROFILE_DIR/airootfs/usr/bin/nsntrlinux-installer" 2>/dev/null || true
    mkdir -p "$PROFILE_DIR/airootfs/home/liveuser/Desktop" "$PROFILE_DIR/airootfs/etc/skel/Desktop"
    chmod +x "$PROFILE_DIR/airootfs/home/liveuser/Desktop/nsntrlinux-installer.desktop" 2>/dev/null || true
    chmod +x "$PROFILE_DIR/airootfs/etc/skel/Desktop/nsntrlinux-installer.desktop" 2>/dev/null || true
    print_success "Installer icon and branding synchronized"
elif [[ ! -f "$INSTALLER_ICON" ]]; then
    print_warning "Installer icon not found: $INSTALLER_ICON"
fi

# Pre-cache Calamares installer packages from fast regional mirrors
PACMAN_CACHE="/var/cache/pacman/pkg"
if [[ -d "$PACMAN_CACHE" ]]; then
    if ! ls "$PACMAN_CACHE"/calamares-*.pkg.tar.zst &>/dev/null; then
        print_info "Pre-caching calamares package from fast regional mirror..."
        curl -sL --retry 3 --connect-timeout 10 -o "$PACMAN_CACHE/calamares-26.03.2.3-1-any.pkg.tar.zst" \
            https://mirror.freedif.org/EndeavourOS/repo/endeavouros/x86_64/calamares-26.03.2.3-1-any.pkg.tar.zst 2>/dev/null || true
    fi
    if ! ls "$PACMAN_CACHE"/ckbcomp-*.pkg.tar.zst &>/dev/null; then
        print_info "Pre-caching ckbcomp package from fast regional mirror..."
        curl -sL --retry 3 --connect-timeout 10 -o "$PACMAN_CACHE/ckbcomp-1.245-1-any.pkg.tar.zst" \
            https://mirror.freedif.org/EndeavourOS/repo/endeavouros/x86_64/ckbcomp-1.245-1-any.pkg.tar.zst 2>/dev/null || true
    fi
fi



# Sync wallpapers and configure default wallpaper for GNOME
WALLPAPER_SRC_DIR="./branding/wallpaper"
TARGET_BG_DIR="$PROFILE_DIR/airootfs/usr/share/backgrounds"
DEFAULT_WP_NAME="lakeside-pink-sky-sunset-minimal-art-gradient-background-3840x2160-4584 (set default wallpaper).png"

if [[ -d "$WALLPAPER_SRC_DIR" ]]; then
    print_info "Syncing wallpapers to system background directories..."
    mkdir -p "$TARGET_BG_DIR"
    cp -rf "$WALLPAPER_SRC_DIR"/* "$TARGET_BG_DIR/" 2>/dev/null || true

    if [[ -f "$TARGET_BG_DIR/$DEFAULT_WP_NAME" ]]; then
        print_info "Setting default wallpaper links..."
        ln -sf "$DEFAULT_WP_NAME" "$TARGET_BG_DIR/default.png"
        ln -sf "$DEFAULT_WP_NAME" "$TARGET_BG_DIR/nsntrlinux-default.png"
        cp -f "$TARGET_BG_DIR/$DEFAULT_WP_NAME" "$TARGET_BG_DIR/default-wallpaper.png"
        print_success "Default wallpaper configured: $DEFAULT_WP_NAME"
    else
        print_warning "Default wallpaper file not found in $WALLPAPER_SRC_DIR: $DEFAULT_WP_NAME"
    fi
fi

# Install Windows 11 (Win11-icon-theme) and macOS (WhiteSur-icon-theme) icon packs (cached locally)
ICONS_CACHE_DIR="./branding/icons-cache"
ICONS_TARGET_DIR="$PROFILE_DIR/airootfs/usr/share/icons"
mkdir -p "$ICONS_CACHE_DIR" "$ICONS_TARGET_DIR"

if [[ ! -d "$ICONS_TARGET_DIR/Win11-dark" ]]; then
    print_info "Preparing Win11-icon-theme (Windows 11 style icons)..."
    if [[ ! -d "$ICONS_CACHE_DIR/Win11-icon-theme" ]]; then
        git clone --depth=1 https://github.com/yeyushengfan258/Win11-icon-theme.git "$ICONS_CACHE_DIR/Win11-icon-theme" 2>/dev/null || true
    fi
    if [[ -x "$ICONS_CACHE_DIR/Win11-icon-theme/install.sh" ]]; then
        bash "$ICONS_CACHE_DIR/Win11-icon-theme/install.sh" -d "$ICONS_TARGET_DIR" -t default >/dev/null 2>&1 || true
        print_success "Win11-icon-theme installed into ISO"
    else
        print_warning "Win11-icon-theme unavailable (offline?), falling back to Papirus-Dark"
    fi
fi

if [[ ! -d "$ICONS_TARGET_DIR/WhiteSur" ]]; then
    print_info "Preparing WhiteSur-icon-theme (macOS style icons)..."
    if [[ ! -d "$ICONS_CACHE_DIR/WhiteSur-icon-theme" ]]; then
        git clone --depth=1 https://github.com/vinceliuice/WhiteSur-icon-theme.git "$ICONS_CACHE_DIR/WhiteSur-icon-theme" 2>/dev/null || true
    fi
    if [[ -x "$ICONS_CACHE_DIR/WhiteSur-icon-theme/install.sh" ]]; then
        bash "$ICONS_CACHE_DIR/WhiteSur-icon-theme/install.sh" -d "$ICONS_TARGET_DIR" -t default >/dev/null 2>&1 || true
        print_success "WhiteSur-icon-theme installed into ISO"
    else
        print_warning "WhiteSur-icon-theme unavailable (offline?), falling back to Tela-circle-blue"
    fi
fi

# Fetch & stage GNOME Shell extensions (Dash to Panel, Dash to Dock, ArcMenu) & GTK/Shell themes
if [[ -f "./tools/fetch_gnome_assets.py" ]]; then
    print_info "Staging GNOME extensions & Windows 11 / macOS themes (cached)..."
    if [[ "$UPDATE_APPS" == true ]]; then
        python3 ./tools/fetch_gnome_assets.py --update || true
    else
        python3 ./tools/fetch_gnome_assets.py || true
    fi
fi

# Fetch & stage ArtCraft Office Suite (WordCraft, GridCraft, DeckCraft) & Mister Download Manager
if [[ -f "./tools/fetch_extra_apps.py" ]]; then
    print_info "Staging ArtCraft Office Suite & Mister Download Manager (cached)..."
    if [[ "$UPDATE_APPS" == true ]]; then
        python3 ./tools/fetch_extra_apps.py --update || true
    else
        python3 ./tools/fetch_extra_apps.py || true
    fi
fi

# Clean up any package-owned or legacy KDE files from airootfs
rm -rf "$PROFILE_DIR/airootfs/usr/share/wallpapers" \
       "$PROFILE_DIR/airootfs/home/liveuser/.config/Kvantum" \
       "$PROFILE_DIR/airootfs/home/liveuser/.config/autostart/nsntr-theme-logger.desktop"
rm -f "$PROFILE_DIR/airootfs/etc/skel/.bashrc"

# Sync skeleton configuration to liveuser and verify permissions
print_info "Syncing skeleton configuration to liveuser and verifying permissions..."
mkdir -p "$PROFILE_DIR/airootfs/etc/skel/.config"
mkdir -p "$PROFILE_DIR/airootfs/home/liveuser/.config"
cp -rf "$PROFILE_DIR/airootfs/etc/skel/." "$PROFILE_DIR/airootfs/home/liveuser/" 2>/dev/null || true
chmod +x "$PROFILE_DIR/airootfs/usr/bin/nsntr-"* 2>/dev/null || true
chmod +x "$PROFILE_DIR/airootfs/root/customize_airootfs.sh" 2>/dev/null || true
# Build command
if [[ "$FAST_BUILD" == true ]]; then
    export NSNTR_FAST_BUILD=1
    print_info "Fast dev build enabled (zstd level 1, multi-threaded)"
fi

MKARCHISO_CMD="mkarchiso"
if [[ "$VERBOSE" == true ]]; then
    MKARCHISO_CMD="$MKARCHISO_CMD -v"
fi

MKARCHISO_CMD="$MKARCHISO_CMD -w $WORK_DIR -o $OUTPUT_DIR $PROFILE_DIR"

print_info "Running: $MKARCHISO_CMD"
echo

# Run mkarchiso
if eval "$MKARCHISO_CMD"; then
    print_success "ISO build completed successfully!"
    
    # List output files
    echo
    print_info "Output files:"
    ls -lh "$OUTPUT_DIR"/*.iso 2>/dev/null || print_warning "No ISO files found in output directory"
    
    # Test ISO if requested
    if [[ "$TEST_ISO" == true ]]; then
        ISO_FILE=$(find "$OUTPUT_DIR" -name "*.iso" -type f | head -n 1)
        if [[ -n "$ISO_FILE" ]]; then
            print_info "Testing ISO with QEMU (UEFI mode for GRUB)..."
            print_warning "Press Ctrl+Alt+G to release mouse, Ctrl+Alt+F to toggle fullscreen"
            OVMF_CODE="/usr/share/edk2-ovmf/x64/OVMF_CODE.4m.fd"
            OVMF_VARS="/usr/share/edk2-ovmf/x64/OVMF_VARS.4m.fd"
            if [[ -f "$OVMF_CODE" && -f "$OVMF_VARS" ]]; then
                VARS_COPY="/tmp/OVMF_VARS_$$.fd"
                cp "$OVMF_VARS" "$VARS_COPY"
                qemu-system-x86_64 \
                    -enable-kvm \
                    -m 4G \
                    -cpu host \
                    -smp 4 \
                    -vga virtio \
                    -drive if=pflash,format=raw,readonly=on,file="$OVMF_CODE" \
                    -drive if=pflash,format=raw,file="$VARS_COPY" \
                    -cdrom "$ISO_FILE" \
                    -boot d
                rm -f "$VARS_COPY"
            else
                qemu-system-x86_64 -enable-kvm -m 4G -cdrom "$ISO_FILE" -boot d
            fi
        else
            print_error "No ISO file found to test"
        fi
    fi
else
    print_error "ISO build failed!"
    exit 1
fi