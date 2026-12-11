"""Cek status unlock menu modem FiberHome lewat web UI yang sudah login.

Unlock di sini artinya memeriksa apakah menu penting (Local Upgrade /
flash firmware, restore konfigurasi) terbuka untuk akun yang dipakai
login. Aplikasi tidak membobol kunci operator: bila menu dikunci
firmware/operator, status dilaporkan apa adanya dan aplikasi berhenti.
"""
from discovery import discover_upload_forms


def check_unlock(client):
    """Kembalikan dict status menu + laporan bahasa sederhana."""
    forms = discover_upload_forms(client.session, client.base)
    kinds = {f.kind for f in forms}
    status = {
        "flash_firmware": "firmware" in kinds,
        "upload_konfigurasi": "config" in kinds,
        "forms": forms,
    }
    lines = [
        "Menu FLASH FIRMWARE (Local Upgrade): " +
        ("TERBUKA" if status["flash_firmware"] else "TERKUNCI / tidak ditemukan"),
        "Menu UPLOAD KONFIGURASI (restore): " +
        ("TERBUKA" if status["upload_konfigurasi"] else "TERKUNCI / tidak ditemukan"),
    ]
    if status["flash_firmware"] and status["upload_konfigurasi"]:
        lines.append("Kesimpulan: modem ini UNLOCK untuk flash dan upload konfigurasi dengan akun ini.")
    elif status["flash_firmware"] or status["upload_konfigurasi"]:
        lines.append("Kesimpulan: modem ini SEBAGIAN terbuka. Menu yang terkunci kemungkinan dibatasi level akun/operator.")
    else:
        lines.append("Kesimpulan: modem ini TERKUNCI untuk akun ini. Coba akun admin/superadmin resmi unit, "
                     "atau firmware unlock resmi untuk model ini. Aplikasi tidak memaksa membuka kunci operator.")
    status["laporan"] = "\n".join(lines)
    return status
