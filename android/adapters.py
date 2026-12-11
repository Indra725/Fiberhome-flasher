"""Adapter modular per model FiberHome.

Setiap adapter menyatakan kemampuan yang DIKETAHUI untuk model itu.
Kemampuan yang belum terbukti dinyatakan TIDAK DIKETAHUI, bukan ditebak.
"""
ADAPTERS = {
    "HG6145D2": {"firmware_diketahui": ["RP4742", "RP4423", "RP4307"],
                  "webui_ajax": True, "telnet_default_port": 23,
                  "flash": "form Local Upgrade bila tersedia untuk akun",
                  "config": "usrconfig_conf bila form restore tersedia"},
    "HG6145F1": {"firmware_diketahui": ["RP4307", "RP4423"],
                  "webui_ajax": True, "telnet_default_port": 23,
                  "flash": "form Local Upgrade bila tersedia untuk akun",
                  "config": "usrconfig_conf bila form restore tersedia"},
    "HG6145D2-RP4742": {"firmware_diketahui": ["RP4742"],
                  "webui_ajax": None, "telnet_default_port": 23,
                  "flash": "UNKNOWN sampai form Local Upgrade terbukti di unit",
                  "config": "UNKNOWN sampai form restore terbukti di unit",
                  "acl": "UNKNOWN sampai ACL Settings/get_acl_info terbukti"},
    "HG6145X6": {"firmware_diketahui": [],
                  "webui_ajax": None, "telnet_default_port": 23,
                  "flash": "TIDAK DIKETAHUI", "config": "TIDAK DIKETAHUI"},
}
DEFAULT = {"firmware_diketahui": [], "webui_ajax": None,
           "telnet_default_port": 23, "flash": "TIDAK DIKETAHUI",
           "config": "TIDAK DIKETAHUI"}


def adapter_for(model):
    if not model:
        return dict(DEFAULT, model="TIDAK DIKETAHUI")
    key = model.strip().upper()
    for name, data in ADAPTERS.items():
        if key.startswith(name):
            return dict(data, model=name)
    return dict(DEFAULT, model=key)
