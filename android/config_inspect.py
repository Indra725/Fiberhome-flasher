"""Inspeksi offline file config FiberHome usrconfig_conf (tanpa unit).

Format terverifikasi: XOR kunci naik mulai 0x27 -> gzip -> tar berisi
usrconfig_conf (UCI). Modul ini hanya membaca dan melaporkan struktur:
jumlah baris, WAN, dan opsi yang berkaitan ACL/layanan. Tidak mengubah
file dan tidak menampilkan nilai sandi.
"""
import gzip
import io
import tarfile

SENSITIVE = ("password", "passphrase", "presharedkey", "keypassphrase")


def inspect_usrconfig(path):
    raw = open(path, "rb").read()
    xored = bytes(b ^ ((0x27 + i) & 0xFF) for i, b in enumerate(raw))
    tar_bytes = gzip.decompress(xored)
    members = {}
    with tarfile.open(fileobj=io.BytesIO(tar_bytes)) as tar:
        for m in tar.getmembers():
            if m.isfile():
                members[m.name] = tar.extractfile(m).read().decode("utf-8", "replace")
    uci = members.get("usrconfig_conf", "")
    lines = [ln for ln in uci.splitlines() if ln.strip()]
    wan = [ln.strip() for ln in lines if "WANPPPConnection" in ln or "ConnectionType" in ln]
    acl = [ln.strip() for ln in lines
           if any(k in ln.lower() for k in ("acl", "telnet", "ssh", "httpwan", "cwmp", "tr069"))]
    safe_acl = []
    for ln in acl:
        if any(s in ln.lower() for s in SENSITIVE):
            ln = ln.split()[0] + " <nilai disembunyikan>"
        safe_acl.append(ln)
    return {
        "ukuran_file": len(raw),
        "anggota_tar": sorted(members),
        "baris_uci": len(lines),
        "wan": wan,
        "acl_layanan": safe_acl,
        "laporan": "\n".join([
            f"File: {path} ({len(raw)} byte)",
            f"Anggota tar: {', '.join(sorted(members))}",
            f"Baris UCI usrconfig_conf: {len(lines)}",
            "WAN:", *[f"  {w}" for w in wan],
            "Opsi ACL/layanan:", *[f"  {a}" for a in safe_acl],
        ]),
    }
