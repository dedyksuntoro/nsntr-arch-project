#!/usr/bin/env bash
# Quick QEMU test script for NSNTR Linux ISO

set -euo pipefail

# Select the most recently built ISO so the script remains valid after every
# new build (the ISO filename includes its build date).
ISO_PATH="$(find ./out -maxdepth 1 -type f -name 'nsntrlinux-*-x86_64.iso' -printf '%T@ %p\n' 2>/dev/null | sort -nr | head -n 1 | cut -d' ' -f2-)"
OVMF_DIR="/usr/share/edk2-ovmf/x64"
OVMF_CODE="$OVMF_DIR/OVMF_CODE.4m.fd"
OVMF_VARS="$OVMF_DIR/OVMF_VARS.4m.fd"

if [[ -z "$ISO_PATH" || ! -f "$ISO_PATH" ]]; then
    echo "NSNTR Linux ISO not found in ./out"
    echo "Build first with: sudo ./build.sh"
    exit 1
fi

MODE="${1:-uefi}"

case "$MODE" in
    bios|legacy)
        echo "=== Testing BIOS/CSM mode ==="
        qemu-system-x86_64 \
            -enable-kvm \
            -m 4G \
            -cpu host \
            -smp 4 \
            -cdrom "$ISO_PATH" \
            -boot d
        ;;
    uefi)
        echo "=== Testing UEFI mode ==="
        if [[ ! -f "$OVMF_CODE" ]]; then
            echo "OVMF not found at $OVMF_CODE"
            echo "Install with: sudo pacman -S edk2-ovmf"
            exit 1
        fi
        # Create a writable copy of VARS for UEFI boot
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
            -cdrom "$ISO_PATH" \
            -boot d
        
        rm -f "$VARS_COPY"
        ;;
    install)
        echo "=== Testing UEFI mode with virtual disk (for install testing) ==="
        DISK="/tmp/nsntr-test.qcow2"
        if [[ ! -f "$DISK" ]]; then
            qemu-img create -f qcow2 "$DISK" 20G
        fi
        VARS_COPY="/tmp/OVMF_VARS_$$.fd"
        cp "$OVMF_VARS" "$VARS_COPY"
        
        qemu-system-x86_64 \
            -enable-kvm \
            -m 4G \
            -cpu host \
            -smp 4 \
            -drive if=pflash,format=raw,readonly=on,file="$OVMF_CODE" \
            -drive if=pflash,format=raw,file="$VARS_COPY" \
            -cdrom "$ISO_PATH" \
            -drive file="$DISK",format=qcow2 \
            -boot d
        
        rm -f "$VARS_COPY"
        ;;
    *)
        echo "Usage: $0 [bios|uefi|install]"
        echo "  bios    - Test BIOS/CSM boot (syslinux)"
        echo "  uefi    - Test UEFI boot (GRUB) [default]"
        echo "  install - Test UEFI with 20G virtual disk"
        exit 1
        ;;
esac
