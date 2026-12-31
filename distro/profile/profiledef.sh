#!/usr/bin/env bash
# shellcheck disable=SC2034

iso_name="nsntrlinux"
iso_label="NSNTR_$(date --date="@${SOURCE_DATE_EPOCH:-$(date +%s)}" +%Y%m)"
iso_publisher="NSNTR Linux <https://artmediadeveloper.web.id/nsntr>"
iso_application="NSNTR Linux Live/Install DVD"
iso_version="$(date --date="@${SOURCE_DATE_EPOCH:-$(date +%s)}" +%Y.%m.%d)"
install_dir="nsntr"
buildmodes=('iso')
bootmodes=('bios.syslinux'
           'uefi.grub')
pacman_conf="pacman.conf"
airootfs_image_type="squashfs"
if [[ "${NSNTR_FAST_BUILD:-0}" == "1" ]]; then
  airootfs_image_tool_options=('-comp' 'zstd' '-Xcompression-level' '1' '-b' '1M')
  bootstrap_tarball_compression=('zstd' '-c' '-T0' '-1')
else
  airootfs_image_tool_options=('-comp' 'zstd' '-Xcompression-level' '19' '-b' '1M')
  bootstrap_tarball_compression=('zstd' '-c' '-T0' '--auto-threads=logical' '--long' '-19')
fi
file_permissions=(
  ["/etc/shadow"]="0:0:400"
  ["/root"]="0:0:750"
  ["/root/.automated_script.sh"]="0:0:755"
  ["/root/.gnupg"]="0:0:700"
  ["/usr/local/bin/choose-mirror"]="0:0:755"
  ["/usr/local/bin/Installation_guide"]="0:0:755"
  ["/usr/local/bin/livecd-sound"]="0:0:755"
  ["/usr/bin/nsntr-setup-wallpaper"]="0:0:755"
  ["/usr/bin/nsntr-apply-signature"]="0:0:755"
  ["/usr/bin/nsntr-hub"]="0:0:755"
  ["/usr/bin/nsntr-theme"]="0:0:755"
  ["/usr/bin/nsntrlinux-installer"]="0:0:755"
  ["/usr/bin/nsntr-prepare-boot"]="0:0:755"
  ["/etc/sudoers.d/10-liveuser"]="0:0:440"
  ["/usr/share/applications/nsntrlinux-installer.desktop"]="0:0:755"
  ["/usr/share/applications/nsntr-hub.desktop"]="0:0:755"
  ["/home/liveuser/Desktop/nsntrlinux-installer.desktop"]="1000:1000:755"
  ["/etc/skel/Desktop/nsntrlinux-installer.desktop"]="0:0:755"
)


