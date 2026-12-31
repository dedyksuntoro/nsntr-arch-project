import QtQuick 2.15;
import calamares.slideshow 1.0;

Presentation
{
    id: presentation

    function nextSlide() {
        presentation.goToNextSlide();
    }

    Timer {
        id: advanceTimer
        interval: 12000
        running: true
        repeat: true
        onTriggered: nextSlide()
    }

    Slide {
        anchors.fill: parent
        Rectangle {
            anchors.fill: parent
            color: "#181a1f"

            Column {
                anchors.centerIn: parent
                spacing: 20
                width: parent.width * 0.85

                Image {
                    source: "nsntrlinux-logo.png"
                    width: 280
                    height: 70
                    fillMode: Image.PreserveAspectFit
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                Text {
                    text: "Selamat Datang di NSNTR Linux"
                    color: "#ffffff"
                    font.family: "Noto Sans, Inter, sans-serif"
                    font.pixelSize: 24
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                Text {
                    text: "Sistem operasi modern berbasis Arch Linux yang cepat, elegan, dan siap digunakan untuk kebutuhan harian, kreatif, dan pengembangan."
                    color: "#94a3b8"
                    font.family: "Noto Sans, Inter, sans-serif"
                    font.pixelSize: 14
                    wrapMode: Text.WordWrap
                    width: parent.width
                    horizontalAlignment: Text.AlignHCenter
                    lineHeight: 1.25
                }
            }
        }
    }

    Slide {
        anchors.fill: parent
        Rectangle {
            anchors.fill: parent
            color: "#181a1f"

            Column {
                anchors.centerIn: parent
                spacing: 16
                width: parent.width * 0.85

                Image {
                    source: "operating-system.png"
                    width: 280
                    height: 200
                    fillMode: Image.PreserveAspectFit
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                Text {
                    text: "GNOME Modern & 2 Tema Pilihan"
                    color: "#ffffff"
                    font.family: "Noto Sans, Inter, sans-serif"
                    font.pixelSize: 22
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                Text {
                    text: "Nikmati desktop GNOME modern dengan pilihan tema gaya Windows 11 (NSNTR Fluent) dan macOS (NSNTR Aqua) yang dapat diganti kapan saja lewat NSNTR Hub."
                    color: "#94a3b8"
                    font.family: "Noto Sans, Inter, sans-serif"
                    font.pixelSize: 14
                    wrapMode: Text.WordWrap
                    width: parent.width
                    horizontalAlignment: Text.AlignHCenter
                    lineHeight: 1.25
                }
            }
        }
    }

    Slide {
        anchors.fill: parent
        Rectangle {
            anchors.fill: parent
            color: "#181a1f"

            Column {
                anchors.centerIn: parent
                spacing: 16
                width: parent.width * 0.85

                Image {
                    source: "mobile-development.png"
                    width: 280
                    height: 200
                    fillMode: Image.PreserveAspectFit
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                Text {
                    text: "Produktivitas & Multimedia Lengkap"
                    color: "#ffffff"
                    font.family: "Noto Sans, Inter, sans-serif"
                    font.pixelSize: 22
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                Text {
                    text: "Dilengkapi browser Firefox, ArtCraft Office (WordCraft, GridCraft, DeckCraft), Mister Download Manager, pemutar media VLC, dan toko aplikasi Flathub."
                    color: "#94a3b8"
                    font.family: "Noto Sans, Inter, sans-serif"
                    font.pixelSize: 14
                    wrapMode: Text.WordWrap
                    width: parent.width
                    horizontalAlignment: Text.AlignHCenter
                    lineHeight: 1.25
                }
            }
        }
    }

    Slide {
        anchors.fill: parent
        Rectangle {
            anchors.fill: parent
            color: "#181a1f"

            Column {
                anchors.centerIn: parent
                spacing: 16
                width: parent.width * 0.85

                Image {
                    source: "nerd-development.png"
                    width: 280
                    height: 200
                    fillMode: Image.PreserveAspectFit
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                Text {
                    text: "Siap untuk Developer & Hiburan"
                    color: "#ffffff"
                    font.family: "Noto Sans, Inter, sans-serif"
                    font.pixelSize: 22
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                Text {
                    text: "Dukungan penuh untuk pengembangan perangkat lunak dengan Git, Docker, Podman, editor andal, serta ekosistem gaming modern yang responsif."
                    color: "#94a3b8"
                    font.family: "Noto Sans, Inter, sans-serif"
                    font.pixelSize: 14
                    wrapMode: Text.WordWrap
                    width: parent.width
                    horizontalAlignment: Text.AlignHCenter
                    lineHeight: 1.25
                }
            }
        }
    }

    Slide {
        anchors.fill: parent
        Rectangle {
            anchors.fill: parent
            color: "#181a1f"

            Column {
                anchors.centerIn: parent
                spacing: 16
                width: parent.width * 0.85

                Image {
                    source: "loading.png"
                    width: 280
                    height: 200
                    fillMode: Image.PreserveAspectFit
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                Text {
                    text: "Pemasangan Sedang Berlangsung"
                    color: "#ffffff"
                    font.family: "Noto Sans, Inter, sans-serif"
                    font.pixelSize: 22
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                Text {
                    text: "Mohon tunggu sementara sistem menyalin berkas dan mengonfigurasi perangkat keras Anda. Sebentar lagi NSNTR Linux siap dinikmati!"
                    color: "#94a3b8"
                    font.family: "Noto Sans, Inter, sans-serif"
                    font.pixelSize: 14
                    wrapMode: Text.WordWrap
                    width: parent.width
                    horizontalAlignment: Text.AlignHCenter
                    lineHeight: 1.25
                }
            }
        }
    }
}
