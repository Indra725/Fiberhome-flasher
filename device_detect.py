"""Deteksi perangkat FiberHome dari halaman web UI sesi resmi (baca saja)."""
import re
from adapters import adapter_for

PATTERNS = {
    "model": r"(HG\d{4}[A-Z]?\d?|AN\d{4}[-\w]*)",
    "firmware": r"(RP\d{4})",
    "hardware": r"(WKE[\d.]+[A-Z]\d+)",
    "chipset": r"(MT\d{4}|RTL\d{4}|BCM\d{4}|EN\d{4})",
}


def parse_device_info(text):
    info = {}
    for key, pat in PATTERNS.items():
        m = re.search(pat, text or "")
        info[key] = m.group(1) if m else "TIDAK DIKETAHUI"
    info["adapter"] = adapter_for(info["model"] if info["model"] != "TIDAK DIKETAHUI" else None)
    return info


def detect_device(client):
    texts = []
    for path in ("/html/main_inter.html", "/", "/html/status/device_info.html"):
        try:
            r = client.session.get(client.base + path, timeout=10)
            if r.status_code == 200:
                texts.append(r.text or "")
        except Exception:
            continue
    info = parse_device_info("\n".join(texts))
    a = info["adapter"]
    info["laporan"] = "\n".join([
        f"Model: {info['model']}",
        f"Firmware: {info['firmware']}",
        f"Hardware: {info['hardware']}",
        f"Chipset: {info['chipset']}",
        f"Adapter: {a['model']} | flash: {a['flash']} | config: {a['config']}",
    ])
    return info
