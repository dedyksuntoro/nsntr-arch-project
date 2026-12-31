#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# NSNTR Linux GNOME Desktop Finalizer Module for Calamares
# Ensures GDM, compiled GSettings schemas, wallpaper, and user configs are applied cleanly (100% offline).

import os
import shutil
import libcalamares
from libcalamares.utils import target_env_call

custom_status_message = None


def pretty_name():
    return "Menyiapkan Desktop NSNTR Linux (GNOME)"


def pretty_status_message():
    if custom_status_message is not None:
        return custom_status_message
    return "Menerapkan profil tampilan & tema GNOME NSNTR..."


def run():
    global custom_status_message

    root_mount_point = libcalamares.globalstorage.value("rootMountPoint")
    if not root_mount_point:
        return "No rootMountPoint", "Root mount point missing from global storage."

    # 1. Ensure GDM is enabled cleanly
    custom_status_message = "Mengaktifkan GDM Display Manager..."
    target_env_call(["systemctl", "-f", "enable", "gdm.service"])

    # 2. Remove live-session tty1 autologin drop-ins
    for tty_dir in ["etc/systemd/system/getty@tty1.service.d", "etc/systemd/system/getty@.service.d"]:
        target_dir = os.path.join(root_mount_point, tty_dir)
        if os.path.exists(target_dir):
            shutil.rmtree(target_dir, ignore_errors=True)

    # 3. Ensure GSettings schemas are compiled on installed target
    custom_status_message = "Mengompilasi skema tema & wallpaper NSNTR..."
    target_env_call(["glib-compile-schemas", "/usr/share/glib-2.0/schemas"])

    # 4. Sync /etc/skel configs to newly created user(s)
    users = libcalamares.globalstorage.value("users")
    username = libcalamares.globalstorage.value("username")
    target_users = []
    if username:
        target_users.append(username)
    if users and isinstance(users, list):
        for u in users:
            if isinstance(u, dict) and "username" in u and u["username"] not in target_users:
                target_users.append(u["username"])

    for u in target_users:
        user_home = os.path.join(root_mount_point, "home", u)
        if os.path.isdir(user_home):
            skel_dir = os.path.join(root_mount_point, "etc/skel")
            if os.path.isdir(skel_dir):
                target_env_call([
                    "sh",
                    "-c",
                    f"cp -rT /etc/skel/ /home/{u}/ && chown -R {u}:{u} /home/{u}/ 2>/dev/null || true",
                ])

    return None
