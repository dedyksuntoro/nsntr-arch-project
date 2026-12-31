#!/bin/bash
# Customize airootfs before mkinitcpio runs
# This script runs in the chroot environment AFTER all packages are installed by pacstrap

set -euo pipefail

echo "Setting NSNTR Linux as default Plymouth theme..."
plymouth-set-default-theme nsntrlinux

CURRENT_THEME=$(plymouth-set-default-theme)
echo "Current Plymouth theme: $CURRENT_THEME"

if [[ ! -d "/usr/share/plymouth/themes/nsntrlinux" ]]; then
    echo "ERROR: Theme directory not found!"
    exit 1
fi
echo "Plymouth theme configuration complete."

# ---------------------------------------------------------------------------
# NSNTR OS Branding (os-release, icon cache for GNOME About, GDM dconf)
# ---------------------------------------------------------------------------
echo "Applying NSNTR Linux OS branding to os-release, lsb-release, and issue..."
if [[ -f /usr/share/nsntrlinux/os-release ]]; then
    cp -f /usr/share/nsntrlinux/os-release /usr/lib/os-release
    cp -f /usr/share/nsntrlinux/os-release /etc/os-release
fi
if [[ -f /usr/share/nsntrlinux/lsb-release ]]; then
    cp -f /usr/share/nsntrlinux/lsb-release /etc/lsb-release
fi
if [[ -f /usr/share/nsntrlinux/issue ]]; then
    cp -f /usr/share/nsntrlinux/issue /etc/issue
fi

# Fix icon theme inheritance so ALL app icons (WordCraft, GridCraft, DeckCraft, MDM, GNOME apps) resolve cleanly
if [[ -f /usr/share/icons/Win11-dark/index.theme ]]; then
    sed -i 's/^Inherits=.*/Inherits=Win11,Papirus-Dark,Adwaita,hicolor/' /usr/share/icons/Win11-dark/index.theme
fi
if [[ -f /usr/share/icons/WhiteSur/index.theme ]]; then
    sed -i 's/^Inherits=.*/Inherits=Papirus,Adwaita,hicolor/' /usr/share/icons/WhiteSur/index.theme
fi
if [[ -f /usr/share/icons/MacTahoe/index.theme ]]; then
    sed -i 's/^Inherits=.*/Inherits=WhiteSur,Papirus,Adwaita,hicolor/' /usr/share/icons/MacTahoe/index.theme
fi

if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    echo "Updating GTK icon caches for all installed icon themes..."
    for icon_dir in /usr/share/icons/*/; do
        if [[ -f "${icon_dir}index.theme" ]]; then
            gtk-update-icon-cache -f -t "$icon_dir" 2>/dev/null || true
        fi
    done
fi

if command -v dconf >/dev/null 2>&1; then
    echo "Compiling GDM dconf branding database..."
    dconf update || true
fi

# ---------------------------------------------------------------------------
# GNOME Default Schemas & Cursor Theme
# ---------------------------------------------------------------------------
echo "Compiling GNOME GSettings schemas (NSNTR Fluent default)..."
# Ensure DING desktop icons helper script is executable (zip extract can strip +x)
chmod 755 /usr/share/gnome-shell/extensions/ding@rastersoft.com/app/ding.js 2>/dev/null || true

# Also apply NSNTR overrides into each extension's private schemas directory
if [[ -f /usr/share/glib-2.0/schemas/99_nsntrlinux-wallpaper.gschema.override ]]; then
    for ext_schema in /usr/share/gnome-shell/extensions/*/schemas; do
        if [[ -d "$ext_schema" ]]; then
            cp -f /usr/share/glib-2.0/schemas/99_nsntrlinux-wallpaper.gschema.override "$ext_schema/99_nsntr.gschema.override" 2>/dev/null || true
        fi
    done
fi

if command -v glib-compile-schemas >/dev/null 2>&1; then
    glib-compile-schemas /usr/share/glib-2.0/schemas/ || true
    for ext_schema in /usr/share/gnome-shell/extensions/*/schemas; do
        if [[ -d "$ext_schema" ]]; then
            glib-compile-schemas "$ext_schema" || true
        fi
    done
fi

# Default X11/Wayland cursor fallback: Windows-style Vanilla-DMZ
if [[ -d /usr/share/icons/Vanilla-DMZ ]]; then
    mkdir -p /usr/share/icons/default
    printf '[Icon Theme]\nInherits=Vanilla-DMZ\n' > /usr/share/icons/default/index.theme
fi

# Pre-link default GTK4/Libadwaita theme (Fluent-round-Dark) in /etc/skel so apps open themed immediately
if [[ -d /usr/share/themes/Fluent-round-Dark/gtk-4.0 ]]; then
    mkdir -p /etc/skel/.config/gtk-4.0
    for item in /usr/share/themes/Fluent-round-Dark/gtk-4.0/*; do
        [[ -e "$item" ]] && ln -sfn "$item" "/etc/skel/.config/gtk-4.0/$(basename "$item")"
    done
fi

# ---------------------------------------------------------------------------
# Flathub remote is configured statically via /etc/flatpak/remotes.d/flathub.flatpakrepo
# (do NOT run flatpak/gpg-agent inside chroot to keep /proc cleanly unmountable)
# ---------------------------------------------------------------------------

# Ensure staged ArtCraft Office & Mister Download Manager binaries are executable
chmod 755 /usr/bin/wordcraft /usr/bin/gridcraft /usr/bin/deckcraft /usr/bin/misterdownloadmanager /opt/*/*.AppImage 2>/dev/null || true

# ---------------------------------------------------------------------------
# Hide uncommon / technical / duplicate .desktop entries from GNOME app menu
# (Packages stay installed as system dependencies; only hidden from launcher)
# ---------------------------------------------------------------------------
echo "Hiding uncommon and duplicate technical apps from GNOME menu..."
for hidden_app in \
    calamares.desktop \
    gnome-system-monitor-kde.desktop \
    assistant.desktop \
    designer.desktop \
    linguist.desktop \
    qdbusviewer.desktop \
    qv4l2.desktop \
    qvidcap.desktop \
    lstopo.desktop \
    stoken-gui.desktop \
    stoken-gui-small.desktop \
    org.freedesktop.IBus.Setup.desktop \
    org.gnome.ColorProfileViewer.desktop \
    nvidia-settings.desktop \
    avahi-discover.desktop \
    bssh.desktop \
    bvnc.desktop \
    vkcube.desktop \
    vkcubepp.desktop; do
    app_path="/usr/share/applications/$hidden_app"
    if [[ -f "$app_path" ]] && ! grep -q '^NoDisplay=true' "$app_path"; then
        echo "NoDisplay=true" >> "$app_path"
    fi
done

# Run NSNTR boot setup script
if [[ -x /usr/bin/nsntr-setup-wallpaper ]]; then
    /usr/bin/nsntr-setup-wallpaper || true
fi

# Configure skeleton and liveuser .bashrc
echo "Configuring NSNTR aliases in /etc/skel/.bashrc..."
if ! grep -q "NSNTR Linux aliases" /etc/skel/.bashrc 2>/dev/null; then
    cat << 'EOF' >> /etc/skel/.bashrc

# NSNTR Linux aliases
alias ll='lsd -la' 2>/dev/null || alias ll='ls -la'
alias la='lsd -a' 2>/dev/null || alias la='ls -a'
alias l='lsd -l' 2>/dev/null || alias l='ls -l'
alias lt='lsd --tree' 2>/dev/null || true
alias cat='bat' 2>/dev/null || true

# Pacman aliases
alias pacup='sudo pacman -Syu'
alias pacin='sudo pacman -S'
alias pacrem='sudo pacman -Rns'
alias pacsearch='pacman -Ss'
alias pacinfo='pacman -Si'

# System aliases
alias sysup='sudo pacman -Syu && flatpak update 2>/dev/null || true'
alias sysinfo='fastfetch'

# Run fastfetch on terminal startup
if command -v fastfetch &>/dev/null; then
    fastfetch
fi
EOF
fi

if [[ -d /home/liveuser ]]; then
    cp -rT /etc/skel/ /home/liveuser/ 2>/dev/null || true
    chown -R 1000:1000 /home/liveuser 2>/dev/null || true
fi

# Stop any stray chroot daemons (e.g. gpg-agent/dirmngr) so arch-chroot unmounts /proc cleanly
pkill -9 gpg-agent 2>/dev/null || true
pkill -9 dirmngr 2>/dev/null || true
true
