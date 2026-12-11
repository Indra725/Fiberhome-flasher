"""Firmware Binary Analyzer: struktur, metadata, komponen manajemen.

Analisis statis baca-saja atas file firmware yang diberikan pengguna:
ukuran, SHA-256, magic, entropi, penanda filesystem (squashfs/UBI/
gzip), dan kata kunci komponen manajemen. Tidak mengeksekusi firmware.
Sampel firmware asli RP4742 belum tersedia di lingkungan kerja;
modul diuji pada file sintetis dan config asli.
"""
import hashlib
import math
import re
from collections import Counter

MAGICS = {b"\x1f\x8b": "gzip", b"hsqs": "squashfs (little-endian)",
          b"sqsh": "squashfs (big-endian)", b"UBI#": "UBI",
          b"\x7fELF": "ELF", b"PK\x03\x04": "ZIP"}
KEYWORDS = ["telnet", "acl", "local upgrade", "usrconfig", "tr-069",
            "cwmp", "httpd", "busybox", "RP4742", "HG6145"]


def _entropy(data):
    if not data:
        return 0.0
    counts = Counter(data)
    return -sum((c/len(data)) * math.log2(c/len(data)) for c in counts.values())


def analyze_firmware(path):
    data = open(path, "rb").read()
    found_magics = [name for magic, name in MAGICS.items() if magic in data[:4096] or magic in data]
    text = data.decode("latin-1", "ignore").lower()
    found_kw = [k for k in KEYWORDS if k.lower() in text]
    versions = sorted(set(re.findall(r"RP\d{4}", data.decode("latin-1", "ignore"))))
    return {
        "ukuran": len(data), "sha256": hashlib.sha256(data).hexdigest(),
        "entropi": round(_entropy(data[:262144]), 3),
        "magic": found_magics, "komponen": found_kw, "versi": versions,
        "laporan": "\n".join([
            f"File: {path} ({len(data)} byte)",
            f"SHA-256: {hashlib.sha256(data).hexdigest()}",
            f"Entropi (256KB pertama): {round(_entropy(data[:262144]),3)} bit/byte",
            f"Penanda struktur: {', '.join(found_magics) or 'tidak terdeteksi'}",
            f"Komponen manajemen terdeteksi: {', '.join(found_kw) or 'tidak ada'}",
            f"Versi RP terdeteksi: {', '.join(versions) or 'tidak ada'}",
        ]),
    }
