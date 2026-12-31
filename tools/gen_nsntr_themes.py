#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generator tema NSNTR Linux: NSNTR Fluent (gaya Windows 11) dan NSNTR Aqua (gaya macOS).

Menghasilkan (di distro/profile/airootfs):
  - usr/share/color-schemes/NsntrFluentDark.colors, NsntrAquaLight.colors
  - usr/share/Kvantum/NsntrFluent, NsntrAqua   (diturunkan dari KvArcDark / KvArc)
  - usr/share/plasma/look-and-feel/org.nsntr.fluent.desktop, org.nsntr.aqua.desktop
      (metadata, defaults, layout, splash, preview.png, fullscreenpreview.jpg)

Jalankan dari root proyek:  python3 tools/gen_nsntr_themes.py
Butuh: Pillow dan paket kvantum terpasang di host (sumber KvArc / KvArcDark).
"""

import os
import re
import shutil
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = "distro/profile/airootfs"


def P(*parts):
    return os.path.join(ROOT, *parts)


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


# ---------------------------------------------------------------- bersihkan aset lama
def cleanup_old():
    for path in [
        P("usr/share/Kvantum/NsntrGlass"),
        P("usr/share/aurorae/themes/NsntrWindow"),
        P("usr/share/plasma/look-and-feel/org.nsntr.signature.desktop"),
        P("usr/share/plasma/look-and-feel/org.nsntr.midnight.desktop"),
        P("usr/share/color-schemes/NsntrSunsetDark.colors"),
        P("usr/share/color-schemes/NsntrMidnightDark.colors"),
        P("usr/share/color-schemes/NsntrDaylight.colors"),
        P("usr/share/nsntr-hub/layouts"),
    ]:
        if os.path.isdir(path):
            shutil.rmtree(path, ignore_errors=True)
        elif os.path.exists(path):
            os.remove(path)


# ---------------------------------------------------------------- skema warna KDE
def kde_scheme(display_name, scheme_name, c):
    def sec(name, bg, alt, fg=None, inactive=None):
        return (
            f"[Colors:{name}]\n"
            f"BackgroundAlternate={alt}\n"
            f"BackgroundNormal={bg}\n"
            f"DecorationFocus={c['focus']}\n"
            f"DecorationHover={c['hover']}\n"
            f"ForegroundActive={c['hover']}\n"
            f"ForegroundInactive={inactive or c['fg_inactive']}\n"
            f"ForegroundLink={c['link']}\n"
            f"ForegroundNegative={c['neg']}\n"
            f"ForegroundNeutral={c['neu']}\n"
            f"ForegroundNormal={fg or c['fg']}\n"
            f"ForegroundPositive={c['pos']}\n"
            f"ForegroundVisited={c['visited']}\n\n"
        )

    out = (
        "[ColorEffects:Disabled]\nColor=56,56,56\nColorAmount=0\nColorEffect=0\n"
        "ContrastAmount=0.65\nContrastEffect=1\nIntensityAmount=0.1\nIntensityEffect=2\n\n"
        "[ColorEffects:Inactive]\nChangeSelectionColor=true\nColor=112,111,110\nColorAmount=0.025\n"
        "ColorEffect=2\nContrastAmount=0.1\nContrastEffect=2\nEnable=false\nIntensityAmount=0\nIntensityEffect=0\n\n"
    )
    out += sec("Button", c["btn_bg"], c["btn_alt"])
    out += sec("Complementary", c["win_alt"], c["win_bg"])
    out += sec("Header", c["hdr_bg"], c["hdr_alt"])
    out += sec("Header][Inactive", c["hdr_alt"], c["hdr_bg"], c["fg_inactive"])
    out += (
        "[Colors:Selection]\n"
        f"BackgroundAlternate={c['sel_alt']}\nBackgroundNormal={c['sel']}\n"
        f"DecorationFocus={c['focus']}\nDecorationHover={c['hover']}\n"
        "ForegroundActive=255,255,255\nForegroundInactive=235,240,250\nForegroundLink=225,238,255\n"
        "ForegroundNegative=255,205,210\nForegroundNeutral=255,243,205\nForegroundNormal=255,255,255\n"
        "ForegroundPositive=200,250,225\nForegroundVisited=230,215,255\n\n"
    )
    out += sec("Tooltip", c["tip_bg"], c["tip_alt"])
    out += sec("View", c["view_bg"], c["view_alt"])
    out += sec("Window", c["win_bg"], c["win_alt"])
    out += (
        f"[General]\nColorScheme={scheme_name}\nName={display_name}\nshadeSortColumn=true\n\n"
        "[KDE]\ncontrast=4\n\n"
        f"[WM]\nactiveBackground={c['wm_active']}\nactiveBlend={c['fg']}\nactiveForeground={c['fg']}\n"
        f"inactiveBackground={c['wm_inactive']}\ninactiveBlend={c['fg_inactive']}\ninactiveForeground={c['fg_inactive']}\n"
    )
    return out


FLUENT = dict(
    win_bg="32,32,32", win_alt="39,39,39", view_bg="28,28,28", view_alt="36,36,36",
    btn_bg="51,51,51", btn_alt="45,45,45", tip_bg="44,44,44", tip_alt="38,38,38",
    hdr_bg="32,32,32", hdr_alt="27,27,27",
    fg="255,255,255", fg_inactive="157,157,157",
    sel="0,120,212", sel_alt="16,110,190", focus="0,120,212", hover="76,194,255",
    link="96,205,255", visited="167,139,250",
    neg="255,153,164", neu="252,225,0", pos="108,203,95",
    wm_active="32,32,32", wm_inactive="39,39,39",
)
AQUA = dict(
    win_bg="236,236,236", win_alt="228,228,230", view_bg="255,255,255", view_alt="246,246,248",
    btn_bg="255,255,255", btn_alt="244,244,246", tip_bg="255,255,255", tip_alt="244,244,246",
    hdr_bg="246,246,247", hdr_alt="236,236,238",
    fg="28,28,30", fg_inactive="142,142,147",
    sel="0,122,255", sel_alt="10,110,230", focus="0,122,255", hover="64,156,255",
    link="0,102,214", visited="175,82,222",
    neg="255,59,48", neu="255,149,0", pos="52,199,89",
    wm_active="246,246,247", wm_inactive="236,236,238",
)


# ---------------------------------------------------------------- Kvantum
HEX = re.compile(r"#[0-9a-fA-F]{6}\b")


def recolor(text, mapping):
    def sub(m):
        return mapping.get(m.group(0).lower(), m.group(0))
    return HEX.sub(sub, text)


def make_kvantum(src, dst, mapping, comment):
    src_dir = f"/usr/share/Kvantum/{src}"
    dst_dir = P("usr/share/Kvantum", dst)
    os.makedirs(dst_dir, exist_ok=True)
    with open(os.path.join(src_dir, f"{src}.svg"), encoding="utf-8") as f:
        svg = recolor(f.read(), mapping)
    write(os.path.join(dst_dir, f"{dst}.svg"), svg)
    with open(os.path.join(src_dir, f"{src}.kvconfig"), encoding="utf-8") as f:
        cfg = recolor(f.read(), mapping)
    cfg = re.sub(r"^author=.*$", "author=NSNTR Linux Team", cfg, flags=re.M)
    cfg = re.sub(r"^comment=.*$", f"comment={comment}", cfg, flags=re.M)
    write(os.path.join(dst_dir, f"{dst}.kvconfig"), cfg)


FLUENT_KV = {
    "#5294e2": "#0078d4", "#4693e6": "#106ebe", "#58acff": "#4cc2ff", "#b74aff": "#8764b8",
    "#22252e": "#1b1b1b", "#404552": "#2b2b2b", "#474d5d": "#333333", "#505666": "#3b3b3b",
    "#3c404e": "#2d2d2d", "#4d5367": "#383838", "#343844": "#262626", "#444a58": "#323232",
    "#2d303b": "#232323", "#363c48": "#2a2a2a", "#2f343f": "#202020", "#111217": "#121212",
    "#383c4a": "#202020", "#3c434f": "#272727", "#414654": "#333333", "#5f677f": "#4a4a4a",
    "#4c85cb": "#106ebe", "#5796e8": "#1a86d9", "#009dff": "#60cdff", "#9e4fff": "#a78bfa",
}
AQUA_KV = {
    "#5294e2": "#007aff", "#0582ff": "#007aff", "#58acff": "#4da3ff", "#4693e6": "#0a6ee6",
    "#4c85cb": "#0a6ee6", "#b74aff": "#af52de", "#fbfbfc": "#ffffff", "#fafbfb": "#fbfbfb",
    "#eef2f2": "#f2f2f7", "#e7e8eb": "#ececec", "#e1e4eb": "#e5e5ea", "#cfd6e6": "#d1d1d6",
    "#c9cfdb": "#d1d1d6", "#d2d2d2": "#d1d1d6", "#f5f6f7": "#ececec", "#f8f8f8": "#f6f6f6",
    "#f0f0f0": "#ececec", "#e1e1e1": "#e5e5e5", "#474d5d": "#48484a", "#0057ae": "#0062cc",
    "#452886": "#6d3fb0",
}


# ---------------------------------------------------------------- konten Global Theme
LAUNCHERS = (
    '    "applications:org.kde.dolphin.desktop",\n'
    '    "applications:firefox.desktop",\n'
    '    "applications:org.kde.konsole.desktop",\n'
    '    "applications:org.kde.discover.desktop",\n'
    '    "applications:systemsettings.desktop"\n'
)

WALLPAPER_JS = """
// Wallpaper resmi NSNTR di semua desktop
var allDesktops = desktops();
for (var d = 0; d < allDesktops.length; d++) {
    var desktop = allDesktops[d];
    desktop.wallpaperPlugin = "org.kde.image";
    desktop.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    desktop.writeConfig("Image", "file:///usr/share/backgrounds/nsntrlinux-default.png");
    desktop.writeConfig("FillMode", "2");
}
"""

FLUENT_LAYOUT = """// NSNTR Fluent (gaya Windows 11): taskbar penuh di bawah, ikon di tengah, tray + jam di kanan
var existingPanels = panels();
for (var i = 0; i < existingPanels.length; i++) {
    try { existingPanels[i].remove(); } catch (e) {}
}

var bar = new Panel();
bar.location = "bottom";
bar.height = 48;
try { bar.floating = false; } catch (e) {}
try { bar.hiding = "none"; } catch (e) {}
try { bar.lengthMode = "fill"; } catch (e) {}

bar.addWidget("org.kde.plasma.panelspacer");

// Tombol Start bergaya Windows 11 (org.nsntr.winmenu) dengan logo NSNTR
var menu = bar.addWidget("org.nsntr.winmenu");
menu.currentConfigGroup = ["Shortcuts"];
menu.writeConfig("global", "Alt+F1");

var tasks = bar.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", [
@LAUNCHERS@]);
tasks.writeConfig("indicateAudioStreams", "true");
tasks.writeConfig("launchInPlace", "true");

bar.addWidget("org.kde.plasma.panelspacer");
bar.addWidget("org.kde.plasma.systemtray");

var clock = bar.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", "true");
clock.writeConfig("dateDisplayFormat", "BelowTime");
clock.writeConfig("use24hFormat", "2");

try { bar.addWidget("org.kde.plasma.showdesktop"); } catch (e) {}
@WALLPAPER@"""

AQUA_LAYOUT = """// NSNTR Aqua (gaya macOS): menu bar tipis di atas + dock melayang di tengah bawah
var existingPanels = panels();
for (var i = 0; i < existingPanels.length; i++) {
    try { existingPanels[i].remove(); } catch (e) {}
}

// ---- Menu bar atas
var top = new Panel();
top.location = "top";
top.height = 28;
try { top.floating = false; } catch (e) {}
try { top.hiding = "none"; } catch (e) {}
try { top.lengthMode = "fill"; } catch (e) {}

// Launchpad bergaya macOS (org.nsntr.launchpad) dengan logo NSNTR
var pad = top.addWidget("org.nsntr.launchpad");
pad.currentConfigGroup = ["Shortcuts"];
pad.writeConfig("global", "Alt+F1");

try { top.addWidget("org.kde.plasma.appmenu"); } catch (e) {}
top.addWidget("org.kde.plasma.panelspacer");
top.addWidget("org.kde.plasma.systemtray");

var clock = top.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", "true");
clock.writeConfig("dateDisplayFormat", "BesideTime");
clock.writeConfig("use24hFormat", "2");

// ---- Dock melayang
var dock = new Panel();
dock.location = "bottom";
dock.height = 64;
try { dock.floating = true; } catch (e) {}
try { dock.alignment = "center"; } catch (e) {}
try { dock.lengthMode = "fit"; } catch (e) {}
try { dock.hiding = "dodgewindows"; } catch (e) {}

var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", [
@LAUNCHERS@]);
tasks.writeConfig("indicateAudioStreams", "true");
tasks.writeConfig("launchInPlace", "true");

try { dock.addWidget("org.kde.plasma.marginsseparator"); } catch (e) {}
try { dock.addWidget("org.kde.plasma.trash"); } catch (e) {}
@WALLPAPER@"""

FLUENT_SPLASH = """import QtQuick

// NSNTR Fluent splash: wallpaper digelapkan + logo + spinner titik berputar ala Windows 11
Rectangle {
    id: root
    color: "#0c0c10"

    property int stage

    Image {
        anchors.fill: parent
        source: "file:///usr/share/backgrounds/nsntrlinux-default.png"
        fillMode: Image.PreserveAspectCrop
        smooth: true
        NumberAnimation on opacity { from: 0; to: 1; duration: 700; easing.type: Easing.OutCubic }
    }

    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#99000000" }
            GradientStop { position: 0.55; color: "#cc050509" }
            GradientStop { position: 1.0; color: "#f0000000" }
        }
    }

    Item {
        id: content
        anchors.centerIn: parent
        width: 360
        height: 300
        NumberAnimation on opacity { from: 0; to: 1; duration: 600; easing.type: Easing.OutCubic }

        Image {
            id: logo
            source: "file:///usr/share/nsntrlinux/boot-logo.png"
            width: 300
            fillMode: Image.PreserveAspectFit
            smooth: true
            anchors.horizontalCenter: parent.horizontalCenter
            y: 20
        }

        Text {
            text: "Menyiapkan desktop Anda"
            color: "#d8dbe6"
            font.family: "Inter"
            font.pixelSize: 15
            font.weight: Font.Normal
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: logo.bottom
            anchors.topMargin: 26
        }

        // Spinner: 5 titik berputar dengan jeda bertahap
        Item {
            id: spinner
            width: 48
            height: 48
            anchors.horizontalCenter: parent.horizontalCenter
            y: 190

            Repeater {
                model: 5
                delegate: Item {
                    id: dot
                    required property int index
                    width: 48
                    height: 48
                    SequentialAnimation on rotation {
                        loops: Animation.Infinite
                        PauseAnimation { duration: dot.index * 130 }
                        NumberAnimation { from: 0; to: 360; duration: 1500; easing.type: Easing.OutInQuad }
                        PauseAnimation { duration: (4 - dot.index) * 130 }
                    }
                    Rectangle {
                        width: 7
                        height: 7
                        radius: 3.5
                        color: "#ffffff"
                        x: (parent.width - width) / 2
                        y: 0
                    }
                }
            }
        }
    }
}
"""

AQUA_SPLASH = """import QtQuick

// NSNTR Aqua splash: latar hitam pekat + logo + bar progres tipis ala macOS
Rectangle {
    id: root
    color: "#000000"

    property int stage

    Rectangle {
        width: 520
        height: 520
        radius: 260
        anchors.centerIn: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#162a2a3c" }
            GradientStop { position: 1.0; color: "#00000000" }
        }
        opacity: 0.9
    }

    Item {
        id: content
        anchors.centerIn: parent
        width: 360
        height: 240
        NumberAnimation on opacity { from: 0; to: 1; duration: 700; easing.type: Easing.OutCubic }

        Image {
            id: logo
            source: "file:///usr/share/nsntrlinux/boot-logo.png"
            width: 280
            fillMode: Image.PreserveAspectFit
            smooth: true
            anchors.horizontalCenter: parent.horizontalCenter
            y: 40
            SequentialAnimation on opacity {
                loops: Animation.Infinite
                NumberAnimation { from: 1.0; to: 0.78; duration: 1400; easing.type: Easing.InOutSine }
                NumberAnimation { from: 0.78; to: 1.0; duration: 1400; easing.type: Easing.InOutSine }
            }
        }

        Rectangle {
            id: track
            width: 180
            height: 4
            radius: 2
            color: "#33ffffff"
            anchors.horizontalCenter: parent.horizontalCenter
            y: 170

            Rectangle {
                height: parent.height
                radius: 2
                color: "#ffffff"
                width: Math.min(parent.width, parent.width * Math.max(0.06, root.stage / 6.0))
                Behavior on width { NumberAnimation { duration: 450; easing.type: Easing.OutCubic } }
            }
        }
    }
}
"""

THEMES = {
    "fluent": dict(
        id="org.nsntr.fluent.desktop",
        name="NSNTR Fluent",
        desc="Gaya Windows 11: taskbar di bawah dengan ikon di tengah, mode gelap, tombol jendela Windows 11.",
        scheme="NsntrFluentDark", kvantum="NsntrFluent",
        icons="Win11-dark", cursor="Vanilla-DMZ", plasma="breeze-dark",
        kwin_lib="org.kde.kwin.aurorae", kwin_theme="__aurorae__svg__NsntrWin11",
        left="", right="IAX",
        layout=FLUENT_LAYOUT, splash=FLUENT_SPLASH,
    ),
    "aqua": dict(
        id="org.nsntr.aqua.desktop",
        name="NSNTR Aqua",
        desc="Gaya macOS: menu bar tipis di atas, dock melayang dodge-windows, tombol lampu lalu lintas di kiri, mode terang.",
        scheme="NsntrAquaLight", kvantum="NsntrAqua",
        icons="WhiteSur", cursor="capitaine-cursors", plasma="breeze-light",
        kwin_lib="org.kde.kwin.aurorae", kwin_theme="__aurorae__svg__NsntrMacOS",
        left="XIA", right="",
        layout=AQUA_LAYOUT, splash=AQUA_SPLASH,
    ),
}


def write_theme(key, t):
    base = P("usr/share/plasma/look-and-feel", t["id"])
    write(
        os.path.join(base, "metadata.json"),
        '{\n'
        '    "KPackageStructure": "Plasma/LookAndFeel",\n'
        '    "KPlugin": {\n'
        '        "Authors": [\n'
        '            {\n'
        '                "Email": "info@artmediadeveloper.web.id",\n'
        '                "Name": "NSNTR Linux Team"\n'
        '            }\n'
        '        ],\n'
        '        "Category": "Global Themes",\n'
        f'        "Description": "{t["desc"]}",\n'
        f'        "Id": "{t["id"]}",\n'
        '        "License": "GPL-3.0-or-later",\n'
        f'        "Name": "{t["name"]}",\n'
        '        "Version": "1.0",\n'
        '        "Website": "https://artmediadeveloper.web.id/"\n'
        '    }\n'
        '}\n',
    )
    write(
        os.path.join(base, "contents/defaults"),
        "[kdeglobals][General]\n"
        f"ColorScheme={t['scheme']}\n\n"
        "[kdeglobals][KDE]\n"
        "widgetStyle=Breeze\n\n"
        "[kdeglobals][Icons]\n"
        f"Theme={t['icons']}\n\n"
        "[kcminputrc][Mouse]\n"
        f"cursorTheme={t['cursor']}\n\n"
        "[plasmarc][Theme]\n"
        f"name={t['plasma']}\n\n"
        "[kwinrc][org.kde.kdecoration2]\n"
        f"library={t['kwin_lib']}\n"
        f"theme={t['kwin_theme']}\n"
        f"ButtonsOnLeft={t['left']}\n"
        f"ButtonsOnRight={t['right']}\n"
        "BorderSize=None\n"
        "BorderSizeAuto=false\n\n"
        "[Wallpaper]\n"
        "defaultWallpaperTheme=NSNTR_LakesidePinkSkySunsetMinimalArtGradientBackground3840x2160\n"
        "defaultFileSuffix=.png\n"
        "defaultWidth=3840\n"
        "defaultHeight=2160\n",
    )
    layout = t["layout"].replace("@LAUNCHERS@", LAUNCHERS).replace("@WALLPAPER@", WALLPAPER_JS)
    write(os.path.join(base, "contents/layouts/org.kde.plasma.desktop-layout.js"), layout)
    write(os.path.join(base, "contents/splash/Splash.qml"), t["splash"])


# ---------------------------------------------------------------- preview (mockup)
def load_font(size, bold=False):
    cands = (
        ["/usr/share/fonts/noto/NotoSans-Bold.ttf", "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"]
        if bold
        else ["/usr/share/fonts/noto/NotoSans-Regular.ttf", "/usr/share/fonts/TTF/DejaVuSans.ttf"]
    )
    for c in cands:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def rr(img, box, r, fill, outline=None, width=1, corners=None):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    kw = {"radius": r, "fill": fill}
    if outline:
        kw["outline"] = outline
        kw["width"] = width
    if corners:
        kw["corners"] = corners
    d.rounded_rectangle(box, **kw)
    img.alpha_composite(layer)


def shadow(img, box, r, blur=30, alpha=120, dy=20):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = box
    d.rounded_rectangle((x0, y0 + dy, x1, y1 + dy), radius=r, fill=(0, 0, 0, alpha))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))


def txt(img, xy, s, size, fill, bold=False, anchor="lm"):
    ImageDraw.Draw(img).text(xy, s, font=load_font(size, bold), fill=fill, anchor=anchor)


ICON_COLORS = [(66, 133, 244), (255, 112, 67), (46, 160, 90), (156, 99, 214), (240, 180, 40), (90, 100, 120)]


def app_icon(img, x, y, size, color, round_=0.28):
    rr(img, (x, y, x + size, y + size), int(size * round_), color + (255,))
    d = ImageDraw.Draw(img)
    c = size // 2
    d.ellipse((x + c - size * 0.18, y + c - size * 0.18, x + c + size * 0.18, y + c + size * 0.18), fill=(255, 255, 255, 215))


def paste_logo(img, x, y, h, logo):
    w = int(logo.width * h / logo.height)
    img.alpha_composite(logo.resize((w, h), Image.LANCZOS), (x, y))


def file_window(img, box, c, kind):
    x0, y0, x1, y1 = box
    W = x1 - x0
    shadow(img, box, 14)
    if kind == "fluent":
        rr(img, box, 12, (32, 32, 32, 255))
        rr(img, (x0, y0, x1, y0 + 44), 12, (39, 39, 39, 255), corners=(True, True, False, False))
        txt(img, (x0 + 18, y0 + 22), "Berkas — NSNTR", 15, (235, 235, 235))
        d = ImageDraw.Draw(img)
        bx = x1 - 46 * 3
        d.line((bx + 17, y0 + 22, bx + 29, y0 + 22), fill=(235, 235, 235), width=2)
        d.rectangle((bx + 46 + 17, y0 + 15, bx + 46 + 29, y0 + 27), outline=(235, 235, 235), width=2)
        rr(img, (x1 - 46, y0, x1, y0 + 44), 12, (196, 43, 28, 255), corners=(False, True, False, False))
        d.line((x1 - 29, y0 + 15, x1 - 17, y0 + 27), fill=(255, 255, 255), width=2)
        d.line((x1 - 29, y0 + 27, x1 - 17, y0 + 15), fill=(255, 255, 255), width=2)
        side, sel, text_c, sub_c, card = (36, 36, 36, 255), (0, 120, 212, 255), (240, 240, 240), (150, 150, 150), (43, 43, 43, 255)
    else:
        rr(img, box, 16, (236, 236, 236, 255))
        rr(img, (x0, y0, x1, y0 + 54), 16, (246, 246, 247, 255), corners=(True, True, False, False))
        for i, col in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
            cx = x0 + 28 + i * 22
            ImageDraw.Draw(img).ellipse((cx - 7, y0 + 20, cx + 7, y0 + 34), fill=col)
        txt(img, (x0 + W // 2, y0 + 27), "Berkas", 16, (50, 50, 52), bold=True, anchor="mm")
        side, sel, text_c, sub_c, card = (226, 226, 230, 255), (0, 122, 255, 255), (40, 40, 42), (130, 130, 135), (255, 255, 255, 255)
    top = y0 + (44 if kind == "fluent" else 54)
    rr(img, (x0, top, x0 + 230, y1), 12, side, corners=(False, False, True, False))
    labels = ["Beranda", "Dokumen", "Unduhan", "Gambar", "Musik"]
    for i, lab in enumerate(labels):
        ry = top + 24 + i * 46
        if i == 1:
            rr(img, (x0 + 14, ry - 18, x0 + 216, ry + 18), 8, sel)
            txt(img, (x0 + 54, ry), lab, 15, (255, 255, 255))
        else:
            txt(img, (x0 + 54, ry), lab, 15, text_c)
        rr(img, (x0 + 26, ry - 9, x0 + 44, ry + 9), 5, ICON_COLORS[i % len(ICON_COLORS)] + (255,))
    gx, gy = x0 + 262, top + 30
    for i in range(8):
        cx = gx + (i % 4) * 176
        cy = gy + (i // 4) * 190
        rr(img, (cx, cy, cx + 150, cy + 150), 16, card)
        rr(img, (cx + 30, cy + 26, cx + 120, cy + 100), 12, ICON_COLORS[i % len(ICON_COLORS)] + (255,))
        rr(img, (cx + 28, cy + 116, cx + 122, cy + 126), 5, sub_c + (255,))


def mockup(kind, wp, logo):
    W, H = 1920, 1080
    img = wp.resize((W, H), Image.LANCZOS).convert("RGBA")
    if kind == "fluent":
        file_window(img, (260, 130, 1360, 800), FLUENT, "fluent")
        rr(img, (0, H - 56, W, H), 0, (32, 32, 32, 238))
        ImageDraw.Draw(img).line((0, H - 56, W, H - 56), fill=(255, 255, 255, 28), width=1)
        n, size, gap = 7, 36, 14
        sx = (W - (n * size + (n - 1) * gap)) // 2
        paste_logo(img, sx, H - 28 - 18, 36, logo)
        for i in range(n - 1):
            x = sx + (i + 1) * (size + gap)
            app_icon(img, x, H - 28 - 18, size, ICON_COLORS[i % len(ICON_COLORS)], 0.24)
            if i < 2:
                rr(img, (x + 9, H - 8, x + 27, H - 5), 2, (0, 120, 212, 255) if i == 0 else (150, 150, 150, 255))
        d = ImageDraw.Draw(img)
        for i in range(3):
            d.ellipse((W - 250 + i * 26, H - 36, W - 238 + i * 26, H - 24), fill=(230, 230, 230, 255))
        txt(img, (W - 40, H - 40), "14.20", 15, (240, 240, 240), anchor="rm")
        txt(img, (W - 40, H - 20), "01/12/2026", 13, (190, 190, 190), anchor="rm")
    else:
        rr(img, (0, 0, W, 32), 0, (246, 246, 248, 205))
        paste_logo(img, 18, 5, 22, logo)
        for i, s in enumerate(["Berkas", "Berkas", "Sunting", "Tampilan", "Pergi", "Jendela"]):
            txt(img, (64 + i * 92, 17), s, 15, (30, 30, 32), bold=(i == 0))
        d = ImageDraw.Draw(img)
        for i in range(3):
            d.ellipse((W - 330 + i * 24, 10, W - 318 + i * 24, 22), fill=(60, 60, 64, 255))
        txt(img, (W - 24, 17), "Sel 1 Des  14.20", 15, (30, 30, 32), anchor="rm")
        file_window(img, (300, 150, 1400, 820), AQUA, "aqua")
        n, size, gap = 8, 64, 16
        dw = n * size + (n - 1) * gap + 40
        dx = (W - dw) // 2
        rr(img, (dx, H - 100, dx + dw, H - 14), 26, (255, 255, 255, 96), outline=(255, 255, 255, 150), width=2)
        paste_logo(img, dx + 20, H - 100 + 12, 64, logo)
        for i in range(n - 1):
            app_icon(img, dx + 20 + (i + 1) * (size + gap), H - 100 + 12, size, ICON_COLORS[i % len(ICON_COLORS)], 0.30)
            if i < 3:
                ImageDraw.Draw(img).ellipse((dx + 20 + (i + 1) * (size + gap) + 29, H - 22, dx + 20 + (i + 1) * (size + gap) + 35, H - 16), fill=(40, 40, 44, 255))
    return img.convert("RGB")


def write_previews(key, t, wp, logo):
    img = mockup(key, wp, logo)
    base = P("usr/share/plasma/look-and-feel", t["id"], "contents/previews")
    os.makedirs(base, exist_ok=True)
    img.save(os.path.join(base, "fullscreenpreview.jpg"), quality=90)
    img.resize((800, 450), Image.LANCZOS).save(os.path.join(base, "preview.png"))


# ---------------------------------------------------------------- main
def main():
    cleanup_old()

    write(P("usr/share/color-schemes/NsntrFluentDark.colors"), kde_scheme("NSNTR Fluent Dark", "NsntrFluentDark", FLUENT))
    write(P("usr/share/color-schemes/NsntrAquaLight.colors"), kde_scheme("NSNTR Aqua Light", "NsntrAquaLight", AQUA))

    make_kvantum("KvArcDark", "NsntrFluent", FLUENT_KV, "NSNTR Fluent - gaya Windows 11 mode gelap")
    make_kvantum("KvArc", "NsntrAqua", AQUA_KV, "NSNTR Aqua - gaya macOS mode terang")

    wp = Image.open(P("usr/share/backgrounds/nsntrlinux-default.png")).convert("RGB")
    logo = Image.open(P("usr/share/nsntrlinux/menu-logo.png")).convert("RGBA")
    for key, t in THEMES.items():
        write_theme(key, t)
        write_previews(key, t, wp, logo)
        print("OK:", t["id"])

    # Quick Settings color-only themes: "Light" & "Dark" (do NOT touch icons, cursor, or layout)
    for mode_id, mode_name, scheme, plasma, preview_kind in [
        ("org.nsntr.light.desktop", "Light", "NsntrAquaLight", "breeze-light", "aqua"),
        ("org.nsntr.dark.desktop", "Dark", "NsntrFluentDark", "breeze-dark", "fluent"),
    ]:
        base = P("usr/share/plasma/look-and-feel", mode_id)
        write(
            os.path.join(base, "metadata.json"),
            '{\n'
            '    "KPackageStructure": "Plasma/LookAndFeel",\n'
            '    "KPlugin": {\n'
            '        "Authors": [{ "Email": "info@artmediadeveloper.web.id", "Name": "NSNTR Linux Team" }],\n'
            '        "Category": "Global Themes",\n'
            f'        "Description": "{mode_name} color appearance without changing icons or layout",\n'
            f'        "Id": "{mode_id}",\n'
            '        "License": "GPL-3.0-or-later",\n'
            f'        "Name": "{mode_name}",\n'
            '        "Version": "1.0",\n'
            '        "Website": "https://artmediadeveloper.web.id/"\n'
            '    }\n'
            '}\n',
        )
        write(
            os.path.join(base, "contents/defaults"),
            "[kdeglobals][General]\n"
            f"ColorScheme={scheme}\n\n"
            "[kdeglobals][KDE]\n"
            "widgetStyle=Breeze\n\n"
            "[plasmarc][Theme]\n"
            f"name={plasma}\n",
        )
        img = mockup(preview_kind, wp, logo)
        pdir = os.path.join(base, "contents/previews")
        os.makedirs(pdir, exist_ok=True)
        img.save(os.path.join(pdir, "fullscreenpreview.jpg"), quality=90)
        img.resize((800, 450), Image.LANCZOS).save(os.path.join(pdir, "preview.png"))
        print("OK:", mode_id)


if __name__ == "__main__":
    main()
