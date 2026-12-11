"""Automatic ACL Manager: baca dan kelola ACL lewat antarmuka resmi.

Pembacaan: endpoint ajax get_acl_info dan node X_FH_ACL di config
ekspor. Pengelolaan tulis hanya diarahkan ke halaman ACL Settings
resmi akun pengguna; modul ini tidak mengarang endpoint tulis dan
tidak mengubah konfigurasi tanpa form resmi yang terdeteksi.
"""
import json


def read_acl(client):
    try:
        r = client.session.get(client.base + "/cgi-bin/ajax?ajaxmethod=get_acl_info", timeout=10)
    except Exception as exc:
        return {"status": "ERROR", "detail": str(exc), "rules": []}
    if r.status_code != 200:
        return {"status": "TIDAK TERSEDIA", "detail": f"HTTP {r.status_code}", "rules": []}
    text = (r.text or "").strip()
    rules = []
    try:
        data = json.loads(text)
        if isinstance(data, dict):
            rules = data.get("rules") or data.get("acl") or [data]
    except ValueError:
        rules = [{"raw": text[:300]}] if text else []
    return {"status": "TERBACA", "detail": text[:500], "rules": rules}


def acl_report(client):
    acl = read_acl(client)
    lines = [f"ACL Manager: {acl['status']}", f"Detail: {acl['detail'] or '-'}"]
    if acl["status"] == "TERBACA":
        lines.append("Pengelolaan: buka Security > Firewall > ACL Settings "
                     "dengan akun resmi untuk menambah/mengubah rule.")
    else:
        lines.append("Pengelolaan tulis: UNKNOWN (antarmuka ACL resmi "
                     "belum terbukti tersedia untuk akun/firmware ini).")
    return "\n".join(lines)
