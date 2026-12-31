#!/bin/bash
# Setup Plymouth theme before mkinitcpio runs
set -e

echo "Setting up Plymouth theme..."

# Set default theme
plymouth-set-default-theme nsntrlinux

# Verify
CURRENT=$(plymouth-set-default-theme)
echo "Current theme: $CURRENT"

# Ensure theme directory exists
if [[ ! -d /usr/share/plymouth/themes/nsntrlinux ]]; then
    echo "ERROR: Theme directory not found!"
    exit 1
fi

echo "Theme directory exists"
ls -la /usr/share/plymouth/themes/nsntrlinux/
