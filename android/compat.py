"""Laporan kompatibilitas + backup/restore resmi + log perubahan (v5).

Semua operasi memakai sesi web UI akun resmi pengguna dan form yang
ditemukan di unit itu sendiri. Restore selalu menyimpan salinan file
yang akan diupload sebagai rollback lokal dan mencatat log perubahan.
"""
import hashlib
import os
import shutil
import time

from discovery import discover_upload_forms, submit_upload
from rp4772 import probe_rp4772


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def compatibility_report(client, out_path="laporan_kompatibilitas_rp4772.md"):
    probe = probe_rp4772(client)
    forms = discover_upload_forms(client.session, client.base)
    kinds = sorted({f.kind for f in forms})
    lines = [
        "# Laporan Kompatibilitas FiberHome (sesi akun resmi)",
        f"- Waktu: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- Unit: {client.base}",
        f"- Versi firmware terdeteksi: {probe['version']}",
        f"- Form upload ditemukan: {len(forms)} (jenis: {', '.join(kinds) or 'tidak ada'})",
    ]
    for f in forms:
        lines.append(f"  - {f.kind}: {f.action} field={f.file_field} label={f.label!r}")
    for menu, state in probe["menu"].items():
        lines.append(f"- Menu {menu}: {state}")
    lines.append("- Flash firmware: " + ("SIAP" if "firmware" in kinds else "TIDAK TERSEDIA untuk akun ini"))
    lines.append("- Restore konfigurasi: " + ("SIAP" if "config" in kinds else "TIDAK TERSEDIA untuk akun ini"))
    text = "\n".join(lines) + "\n"
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return text


def restore_config_official(client, config_path, log_path="log_perubahan.txt"):
    """Restore konfigurasi lewat form resmi unit + rollback lokal + log."""
    forms = [f for f in discover_upload_forms(client.session, client.base)
             if f.kind == "config"]
    if not forms:
        raise RuntimeError("Form restore konfigurasi tidak tersedia untuk akun ini; berhenti, tidak memaksa.")
    stamp = time.strftime("%Y%m%d_%H%M%S")
    rollback = f"rollback_config_{stamp}_{os.path.basename(config_path)}"
    shutil.copyfile(config_path, rollback)
    digest = _sha256(config_path)
    result = submit_upload(client.session, forms[0], config_path)
    entry = (f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] RESTORE {config_path} "
             f"sha256={digest} rollback={rollback} endpoint={forms[0].action} "
             f"respons={result[:200]!r}\n")
    with open(log_path, "a", encoding="utf-8") as fh:
        fh.write(entry)
    return {"rollback": rollback, "sha256": digest, "respons": result[:500]}
