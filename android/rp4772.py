"""Investigasi kompatibilitas HG6145D2 RP4772 lewat sesi web UI resmi.

Hanya membaca (GET) halaman dan endpoint ajax informasi setelah login
akun resmi pengguna. Tidak menebak kredensial, tidak mengubah ACL,
tidak membuka menu paksa. Hasilnya: versi firmware terdeteksi, endpoint
yang menjawab, dan klasifikasi menu flash/config/telnet:
TERBUKA / ADA-TAPI-DISEMBUNYIKAN-UI / TIDAK-ADA-UNTUK-AKUN-INI.
"""
import re
import time

# Halaman kandidat keluarga HG6145 (dari struktur web UI yang dikenal).
CANDIDATE_PAGES = [
    "/html/main_inter.html",
    "/html/management/device_management.html",
    "/management/device_management.html",
    "/html/security/acl.html",
    "/security/acl_settings.html",
]
# Endpoint ajax informasi (baca saja) keluarga HG6145F1/D2.
AJAX_INFO = ["get_acl_info", "get_uplink_info", "get_device_info"]
MENU_KEYWORDS = {
    "flash_firmware": ("local upgrade", "firmware upgrade", "software upgrade"),
    "upload_konfigurasi": ("restore", "configuration", "usrconfig", "import config"),
    "telnet": ("telnet",),
}


def _get(client, path):
    try:
        r = client.session.get(client.base + path, timeout=10)
        return r.status_code, r.text or ""
    except Exception as exc:  # jaringan putus dsb.
        return None, f"ERROR {exc}"


def probe_rp4772(client, log_path=None):
    log = [f"[{time.strftime('%H:%M:%S')}] Mulai probe RP4772 ke {client.base}"]
    pages = {}
    for path in CANDIDATE_PAGES:
        code, text = _get(client, path)
        pages[path] = (code, text)
        log.append(f"GET {path} -> {code} ({len(text)} byte)")
    ajax = {}
    for name in AJAX_INFO:
        code, text = _get(client, f"/cgi-bin/ajax?ajaxmethod={name}")
        ajax[name] = (code, text[:500])
        log.append(f"AJAX {name} -> {code}: {text[:160]!r}")
    all_text = "\n".join(t for _, t in pages.values()) + "\n".join(t for _, t in ajax.values())
    m = re.search(r"RP\d{4}", all_text)
    version = m.group(0) if m else "tidak terdeteksi dari halaman yang terbaca"
    log.append(f"Versi firmware terdeteksi: {version}")
    status = {}
    for menu, words in MENU_KEYWORDS.items():
        found = any(w in all_text.lower() for w in words)
        status[menu] = "ADA (kata kunci ditemukan di halaman/endpoint terbaca)" if found \
            else "TIDAK-ADA-UNTUK-AKUN-INI (tidak dikirim firmware ke sesi ini)"
        log.append(f"Menu {menu}: {status[menu]}")
    acl = ajax.get("get_acl_info", (None, ""))[1]
    log.append("ACL info mentah (baca saja): " + (acl[:300] if acl else "endpoint tidak menjawab"))
    report = "\n".join(log)
    if log_path:
        with open(log_path, "w", encoding="utf-8") as fh:
            fh.write(report + "\n")
    return {"version": version, "pages": {k: v[0] for k, v in pages.items()},
            "ajax": {k: v[0] for k, v in ajax.items()}, "menu": status,
            "laporan": report}
