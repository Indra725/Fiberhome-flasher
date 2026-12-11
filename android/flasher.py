"""Logika inti FiberHome Firmware Flasher.

Semua operasi jaringan lewat web UI lokal ONT. Endpoint dapat disesuaikan
per model lewat config.json karena firmware FiberHome berbeda antar model.
"""
from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass

import requests

ALLOWED_EXTENSIONS = {".bin", ".img", ".fw", ".trx", ".tar", ".gz"}
MIN_FIRMWARE_BYTES = 100_000
MAX_FIRMWARE_BYTES = 64 * 1024 * 1024


@dataclass
class FirmwareInfo:
    path: str
    size: int
    sha256: str


def inspect_firmware(path: str) -> FirmwareInfo:
    """Verifikasi dasar file firmware sebelum boleh di-upload."""
    if not os.path.isfile(path):
        raise FileNotFoundError(f"File tidak ditemukan: {path}")
    ext = os.path.splitext(path)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Ekstensi {ext} tidak dikenal sebagai firmware FiberHome")
    size = os.path.getsize(path)
    if size < MIN_FIRMWARE_BYTES:
        raise ValueError(f"File terlalu kecil ({size} byte), kemungkinan bukan firmware")
    if size > MAX_FIRMWARE_BYTES:
        raise ValueError(f"File terlalu besar ({size} byte), periksa kembali file-nya")
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return FirmwareInfo(path=path, size=size, sha256=digest.hexdigest())


def load_config(path: str = "config.json") -> dict:
    defaults = {
        "ont_ip": "192.168.1.1",
        "username": "admin",
        "password": "",
        "login_path": "/login.cgi",
        "backup_path": "/backupsettings.conf",
        "upload_path": "/upload.cgi",
        "upload_field": "filename",
        "timeout_seconds": 30,
    }
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as fh:
            defaults.update(json.load(fh))
    return defaults


class OntClient:
    def __init__(self, config: dict):
        self.config = config
        self.base = f"http://{config['ont_ip']}"
        self.timeout = int(config.get("timeout_seconds", 30))
        self.session = requests.Session()

    def check_connection(self) -> bool:
        resp = self.session.get(self.base + "/", timeout=self.timeout)
        return resp.status_code < 500

    def login(self) -> None:
        resp = self.session.post(
            self.base + self.config["login_path"],
            data={
                "username": self.config["username"],
                "password": self.config["password"],
            },
            timeout=self.timeout,
        )
        resp.raise_for_status()

    def backup_config(self, destination: str) -> str:
        resp = self.session.get(
            self.base + self.config["backup_path"], timeout=self.timeout
        )
        resp.raise_for_status()
        if len(resp.content) < 100:
            raise RuntimeError("Backup config kosong, endpoint mungkin salah untuk model ini")
        with open(destination, "wb") as fh:
            fh.write(resp.content)
        return destination

    def upload_firmware(self, info: FirmwareInfo) -> str:
        with open(info.path, "rb") as fh:
            resp = self.session.post(
                self.base + self.config["upload_path"],
                files={self.config["upload_field"]: (os.path.basename(info.path), fh)},
                timeout=max(self.timeout, 180),
            )
        resp.raise_for_status()
        return resp.text[:500]


# --- v2: login sesi web UI + upload lewat form hasil penemuan otomatis ---
from discovery import discover_upload_forms, submit_upload  # noqa: E402


def login_webui(client: "OntClient") -> str:
    """Login mengikuti cara web UI FiberHome: ambil sessionid ajax bila ada,
    lalu kirim kredensial. Mengembalikan catatan jalur yang berhasil."""
    cfg = client.config
    try:
        r = client.session.get(
            client.base + "/cgi-bin/ajax",
            params={"ajaxmethod": "get_refresh_sessionid"},
            timeout=client.timeout,
        )
        if r.status_code == 200 and "sessionid" in r.text:
            sid = r.json().get("sessionid", "")
            r2 = client.session.post(
                client.base + "/cgi-bin/ajax",
                data={
                    "ajaxmethod": "do_login",
                    "username": cfg["username"],
                    "password": cfg["password"],
                    "sessionid": sid,
                },
                timeout=client.timeout,
            )
            if r2.status_code == 200:
                return "login ajax sessionid"
    except Exception:
        pass
    client.login()
    return "login form standar"


def find_form(client: "OntClient", kind: str):
    forms = discover_upload_forms(client.session, client.base, timeout=client.timeout)
    for form in forms:
        if form.kind == kind:
            return form, forms
    return None, forms


def upload_via_discovered_form(client: "OntClient", kind: str, file_path: str) -> str:
    form, forms = find_form(client, kind)
    if form is None:
        listing = "; ".join(f"{f.kind}:{f.action}" for f in forms) or "tidak ada form upload"
        raise RuntimeError(
            f"Form upload {kind} tidak ditemukan di web UI unit ini. "
            f"Form yang ada: {listing}. "
            "Kemungkinan menu dikunci level akun/firmware operator."
        )
    return submit_upload(client.session, form, file_path)
