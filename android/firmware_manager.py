"""Manajemen firmware: info file + cek kompatibilitas model (tanpa flash paksa)."""
import os
from flasher import inspect_firmware
from adapters import adapter_for


def firmware_report(path, device_model=None):
    info = inspect_firmware(path)  # validasi ukuran + SHA-256
    name = os.path.basename(path).upper()
    compat = "TIDAK DIKETAHUI"
    if device_model and device_model.upper() in name:
        compat = "COCOK (nama file menyebut model perangkat)"
    elif device_model:
        compat = "PERLU KONFIRMASI (nama file tidak menyebut model perangkat)"
    adapter = adapter_for(device_model)
    return {
        "file": path, "ukuran": info.size, "sha256": info.sha256,
        "model_perangkat": device_model or "TIDAK DIKETAHUI",
        "kompatibilitas": compat, "metode_flash": adapter["flash"],
        "laporan": "\n".join([
            f"File firmware: {path}",
            f"Ukuran: {info.size} byte",
            f"SHA-256: {info.sha256}",
            f"Model perangkat: {device_model or 'TIDAK DIKETAHUI'}",
            f"Kompatibilitas: {compat}",
            f"Metode flash adapter: {adapter['flash']}",
            "Flash hanya lewat form resmi unit setelah konfirmasi pengguna.",
        ]),
    }
