#!/usr/bin/env bash
# Trigger NSNTR wallpaper setup at login
if [[ -x /usr/bin/nsntr-setup-wallpaper ]]; then
    /usr/bin/nsntr-setup-wallpaper >/dev/null 2>&1 || true
fi
