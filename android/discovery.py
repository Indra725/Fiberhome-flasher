"""Penemuan otomatis form upload di web UI FiberHome.

Aplikasi tidak menebak satu endpoint untuk semua model. Setelah login,
aplikasi membaca halaman-halaman web UI, mencari form yang punya input
file, lalu mengklasifikasikannya sebagai upload firmware atau konfigurasi
dari teks halaman dan action form. Form yang ditemukan dipakai apa adanya
(field tersembunyi ikut dikirim), jadi mengikuti firmware unit yang
sedang terhubung.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from urllib.parse import urljoin

import requests

FIRMWARE_HINTS = ("local upgrade", "firmware", "software upgrade", "upgrade file", "update file")
CONFIG_HINTS = ("config", "configuration", "backup", "restore", "usrconfig", "import")
# Halaman yang umum di web UI FiberHome untuk mulai penelusuran.
SEED_PATHS = [
    "/", "/index.html", "/login.html",
    "/html/management/device_management.html",
    "/management/device_management.html",
]


@dataclass
class UploadForm:
    page_url: str
    action: str
    method: str
    file_field: str
    hidden_fields: dict = field(default_factory=dict)
    kind: str = "unknown"  # firmware | config | unknown
    label: str = ""


class _FormParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.forms = []
        self._current = None
        self._text = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form":
            self._current = {
                "action": a.get("action", ""),
                "method": (a.get("method") or "post").lower(),
                "file_field": None,
                "hidden": {},
                "text": [],
            }
        elif tag == "input" and self._current is not None:
            name = a.get("name")
            if not name:
                return
            if (a.get("type") or "").lower() == "file":
                self._current["file_field"] = name
            elif (a.get("type") or "").lower() == "hidden":
                self._current["hidden"][name] = a.get("value", "")

    def handle_data(self, data):
        self._text.append(data)
        if self._current is not None:
            self._current["text"].append(data)

    def handle_endtag(self, tag):
        if tag == "form" and self._current is not None:
            if self._current["file_field"]:
                self.forms.append(self._current)
            self._current = None


def classify(text: str, action: str) -> str:
    hay = (text + " " + action).lower()
    if any(h in hay for h in FIRMWARE_HINTS):
        return "firmware"
    if any(h in hay for h in CONFIG_HINTS):
        return "config"
    return "unknown"


def parse_forms(html: str, page_url: str) -> list[UploadForm]:
    parser = _FormParser()
    parser.feed(html)
    page_text = " ".join(parser._text)
    forms = []
    for raw in parser.forms:
        action = urljoin(page_url, raw["action"] or page_url)
        label = " ".join(" ".join(raw["text"]).split())[:120]
        forms.append(UploadForm(
            page_url=page_url, action=action, method=raw["method"],
            file_field=raw["file_field"], hidden_fields=raw["hidden"],
            kind=classify(page_text + " " + label, action), label=label,
        ))
    return forms


def discover_upload_forms(session: requests.Session, base: str, timeout: int = 15,
                          max_pages: int = 60) -> list[UploadForm]:
    """Telusuri web UI dari halaman awal, kumpulkan form upload unik."""
    seen_pages, queue, found = set(), [urljoin(base + "/", p.lstrip("/")) for p in SEED_PATHS], []
    seen_forms = set()
    while queue and len(seen_pages) < max_pages:
        url = queue.pop(0)
        if url in seen_pages:
            continue
        seen_pages.add(url)
        try:
            resp = session.get(url, timeout=timeout)
        except requests.RequestException:
            continue
        if resp.status_code != 200 or "html" not in resp.headers.get("Content-Type", "html"):
            continue
        for form in parse_forms(resp.text, url):
            key = (form.action, form.file_field)
            if key not in seen_forms:
                seen_forms.add(key)
                found.append(form)
        for href in re.findall(r'href=["\']([^"\']+)["\']', resp.text):
            nxt = urljoin(url, href)
            if nxt.startswith(base) and nxt not in seen_pages:
                queue.append(nxt)
    return found


def submit_upload(session: requests.Session, form: UploadForm, file_path: str,
                  timeout: int = 300) -> str:
    import os
    with open(file_path, "rb") as fh:
        resp = session.post(
            form.action,
            data=dict(form.hidden_fields),
            files={form.file_field: (os.path.basename(file_path), fh)},
            timeout=timeout,
        )
    resp.raise_for_status()
    return resp.text[:1000]
