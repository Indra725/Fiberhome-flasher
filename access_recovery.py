"""Opsi 6: Advanced Access / Telnet Recovery (analisis, bukan bypass).

Mengidentifikasi model+firmware, memeriksa apakah Telnet tersembunyi
(port terbuka tapi menu tidak tampil), membaca ACL info bila endpoint
resmi menjawab, mendeteksi antarmuka manajemen alternatif, dan menulis
log pemulihan. Aktivasi hanya diarahkan ke mekanisme resmi unit
(halaman ACL Settings akun resmi) bila terbukti ada; bila metode tidak
diketahui statusnya UNKNOWN. Tidak mengubah konfigurasi apa pun.
"""
import socket
import time

from diag import _port_open
from device_detect import detect_device


def analyze_access(client, ip, log_path="log_access_recovery.txt"):
    info = detect_device(client)
    telnet_port = _port_open(ip, 23)
    ssh_port = _port_open(ip, 22)
    web_port = _port_open(ip, 80)
    acl_text = ""
    try:
        r = client.session.get(client.base + "/cgi-bin/ajax?ajaxmethod=get_acl_info", timeout=10)
        if r.status_code == 200:
            acl_text = (r.text or "")[:500]
    except Exception:
        pass
    if telnet_port:
        telnet_state = "TERBUKA (port 23 menerima koneksi; verifikasi CLI lewat Connect Telnet)"
        activation = "TIDAK PERLU AKTIVASI"
    elif acl_text:
        telnet_state = "TERTUTUP, ACL info terbaca dari endpoint resmi"
        activation = ("METODE RESMI TERDETEKSI: periksa Security > ACL Settings "
                      "dengan akun resmi untuk mengaktifkan layanan")
    else:
        telnet_state = "TERTUTUP / tersembunyi dari sesi akun ini"
        activation = "UNKNOWN (metode aktivasi tidak diketahui untuk firmware/akun ini)"
    alt = []
    if web_port: alt.append("Web UI (80)")
    if ssh_port: alt.append("SSH (22)")
    if telnet_port: alt.append("Telnet (23)")
    lines = [
        f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Opsi 6 Advanced Access / Telnet Recovery",
        info["laporan"],
        f"Hidden Telnet Detection: {telnet_state}",
        f"Supported Telnet Activation: {activation}",
        f"Alternative Management Interface: {', '.join(alt) or 'tidak terdeteksi'}",
        f"ACL info (baca saja): {acl_text or 'endpoint tidak menjawab'}",
        "CLI Connection Verification: gunakan Connect Telnet, login manual akun resmi.",
        "Tidak ada konfigurasi yang diubah oleh analisis ini.",
    ]
    report = "\n".join(lines)
    with open(log_path, "a", encoding="utf-8") as fh:
        fh.write(report + "\n\n")
    return {"model": info["model"], "firmware": info["firmware"],
            "telnet": telnet_state, "aktivasi": activation, "laporan": report}


def analyze_config_access(config_path):
    """Analisis konfigurasi firmware (file usrconfig ekspor unit sendiri).

    Membaca node ACL/layanan untuk menentukan apakah Telnet diatur di
    konfigurasi dan metode aktivasi resmi apa yang kompatibel.
    Hanya membaca, tidak mengubah file.
    """
    from config_inspect import inspect_usrconfig
    info = inspect_usrconfig(config_path)
    acl = info["acl_layanan"]
    has_acl = any("X_FH_ACL" in ln for ln in acl)
    return {
        "acl_di_config": has_acl,
        "baris_acl": acl,
        "metode": ("ACL diatur di konfigurasi; aktivasi resmi lewat "
                   "Security > ACL Settings akun resmi" if has_acl
                   else "UNKNOWN (node ACL tidak ditemukan di config ini)"),
        "laporan": "\n".join([
            "Firmware Reverse Analysis (config ekspor unit):",
            f"  Baris UCI: {info['baris_uci']}",
            *[f"  {ln}" for ln in acl],
            f"  Metode akses: {'ACL config terdeteksi' if has_acl else 'UNKNOWN'}",
        ]),
    }
