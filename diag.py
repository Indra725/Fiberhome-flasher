"""Diagnostik unit FiberHome: cek port web/telnet dan status menu.

Hanya memeriksa, tidak login dengan akun bawaan dan tidak mengubah
pengaturan. Hasilnya menentukan jalur yang sah untuk unit tersebut.
"""
import socket


def _port_open(ip, port, timeout=2.0):
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return True
    except OSError:
        return False


def diagnose(ip):
    web = _port_open(ip, 80)
    telnet = _port_open(ip, 23)
    lines = [
        f"IP unit: {ip}",
        "Port web UI (80): " + ("TERBUKA" if web else "tertutup"),
        "Port telnet (23): " + ("TERBUKA" if telnet else "tertutup"),
    ]
    if web and telnet:
        lines.append("Kesimpulan: web UI dan telnet aktif. Login dengan akun admin resmi unit, "
                     "lalu pakai CEK UNLOCK MENU MODEM.")
    elif web:
        lines.append("Kesimpulan: hanya web UI yang aktif, telnet mati dari firmware/akun. "
                     "Jalur sah: login admin resmi, cek menu Security > ACL Settings untuk "
                     "mengaktifkan layanan, dan CEK UNLOCK MENU MODEM untuk form flash/config.")
    else:
        lines.append("Kesimpulan: web UI tidak terjangkau. Periksa kabel LAN, IP unit, dan "
                     "pastikan laptop satu subnet dengan unit.")
    return {"web": web, "telnet": telnet, "laporan": "\n".join(lines)}
