"""FiberHomeFlasher Android (Kivy) - DaffiyaNet.
Deteksi, cek port+unlock, investigasi, opsi 6, baca konfigurasi terenkripsi.
"""
import gzip
import io
import tarfile
import threading

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.image import Image as KivyImage
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput

import base64 as _b64, os as _os
if not _os.path.exists("icon.png"):
    open("icon.png","wb").write(_b64.b64decode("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"))
Window.clearcolor = (0.05, 0.09, 0.20, 1)

BLUE = (0.0, 0.55, 1.0, 1)
GREEN = (0.0, 0.75, 0.45, 1)
ORANGE = (1.0, 0.55, 0.0, 1)
PURPLE = (0.55, 0.30, 0.95, 1)
TEAL = (0.0, 0.70, 0.70, 1)
DARK = (0.10, 0.16, 0.32, 1)


class ColorButton(Button):
    def __init__(self, color, **kw):
        super().__init__(**kw)
        self.background_normal = ""
        self.background_color = color
        self.bold = True
        self.font_size = "17sp"


class Main(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="vertical", padding=14, spacing=10, **kw)

        header = BoxLayout(orientation="horizontal", size_hint_y=None, height=120, spacing=12)
        try:
            header.add_widget(KivyImage(source="icon.png", size_hint_x=None, width=110))
        except Exception:
            pass
        title = Label(
            text="[b]FiberHomeFlasher[/b]\n[size=14]Universal ONT Tool - DaffiyaNet[/size]",
            markup=True, halign="left", valign="middle", color=(1, 1, 1, 1))
        title.bind(size=title.setter("text_size"))
        header.add_widget(title)
        self.add_widget(header)

        self.mode = Spinner(
            text="Wireless (WiFi ONT)",
            values=["Wireless (WiFi ONT)", "Kabel LAN (USB-OTG Ethernet)"],
            size_hint_y=None, height=84, background_normal="",
            background_color=DARK, color=(1, 1, 1, 1), bold=True)
        self.add_widget(self.mode)

        self.ip = self._field("192.168.1.1", "IP ONT")
        self.user = self._field("admin", "Username")
        self.pw = self._field("", "Password", password=True)

        for label, color, fn in [
                ("DETEKSI PERANGKAT", BLUE, self.detect),
                ("CEK PORT + UNLOCK MENU", GREEN, self.diag),
                ("INVESTIGASI RP4742", ORANGE, self.probe),
                ("OPSI 6: TELNET RECOVERY", PURPLE, self.recovery),
                ("BACA + EDIT KONFIGURASI", TEAL, self.pick_config),
                ("TELNET MANUAL", (0.85, 0.2, 0.2, 1), self.telnet_popup)]:
            b = ColorButton(color, text=label, size_hint_y=None, height=104)
            if fn in (self.pick_config, self.telnet_popup):
                b.bind(on_press=lambda _b, f=fn: f())
            else:
                b.bind(on_press=lambda _b, f=fn: threading.Thread(target=f, daemon=True).start())
            self.add_widget(b)

        self.out = Label(text="Siap. Sambungkan HP ke WiFi ONT, lalu pilih menu.",
                         valign="top", halign="left", size_hint_y=None,
                         color=(0.9, 0.95, 1, 1), font_size="15sp")
        self.out.bind(texture_size=self.out.setter("size"))
        self.out.bind(width=lambda *_: setattr(self.out, "text_size", (self.out.width, None)))
        sv = ScrollView()
        sv.add_widget(self.out)
        self.add_widget(sv)

    def _field(self, text, hint, password=False):
        w = TextInput(text=text, hint_text=hint, multiline=False, password=password,
                      size_hint_y=None, height=84, font_size="17sp",
                      background_normal="", background_color=(0.92, 0.95, 1, 1),
                      foreground_color=(0.05, 0.09, 0.20, 1), padding=[14, 22])
        self.add_widget(w)
        return w

    def say(self, text):
        Clock.schedule_once(lambda _dt: setattr(
            self.out, "text", self.out.text + "\n" + str(text)))

    def client(self):
        from flasher import OntClient
        return OntClient(self.ip.text.strip(), self.user.text.strip(), self.pw.text)

    def detect(self):
        try:
            from flasher import login_webui
            from device_detect import detect_device
            c = self.client()
            self.say("Mode: " + self.mode.text)
            self.say("Login: " + login_webui(c))
            self.say(str(detect_device(c)))
        except Exception as e:
            self.say("Gagal deteksi: " + str(e))

    def diag(self):
        try:
            from diag import diagnose as check_ports
            from unlock import check_unlock
            self.say(str(check_ports(self.ip.text.strip())))
            self.say(str(check_unlock(self.client())))
        except Exception as e:
            self.say("Gagal cek port: " + str(e))

    def probe(self):
        try:
            from rp4772 import probe_rp4772 as probe
            self.say(str(probe(self.client())))
        except Exception as e:
            self.say("Gagal investigasi: " + str(e))

    def recovery(self):
        try:
            from access_recovery import analyze_access as _recover
            recover = lambda c: _recover(c, self.ip.text.strip())
            self.say(str(recover(self.client())))
        except Exception as e:
            self.say("Gagal opsi 6: " + str(e))

    def pick_config(self):
        chooser = FileChooserListView(path="/sdcard/Download", filters=["*.bin", "*.cfg", "*"])
        box = BoxLayout(orientation="vertical", spacing=10, padding=10)
        box.add_widget(chooser)
        row = BoxLayout(size_hint_y=None, height=90, spacing=10)
        popup = Popup(title="Pilih file konfigurasi ONT", content=box, size_hint=(0.95, 0.9))
        ok = ColorButton(TEAL, text="BACA FILE INI")
        cancel = ColorButton((0.5, 0.5, 0.55, 1), text="BATAL")
        cancel.bind(on_press=lambda *_: popup.dismiss())

        def chosen(*_):
            popup.dismiss()
            if chooser.selection:
                path = chooser.selection[0]
                threading.Thread(target=self.read_config, args=(path,), daemon=True).start()
            else:
                self.say("Belum ada file dipilih.")

        ok.bind(on_press=chosen)
        row.add_widget(ok)
        row.add_widget(cancel)
        box.add_widget(row)
        popup.open()

    def read_config(self, path):
        try:
            data = open(path, "rb").read()
            self.say("File: %s (%d byte)" % (path.split("/")[-1], len(data)))
            text = decrypt_usrconfig(data)
            if text is None:
                self.say("Format tidak dikenali. File ini bukan usrconfig_conf FiberHome "
                         "atau kunci XOR-nya berbeda.")
                return
            self.say(summarize_config(text))
            Clock.schedule_once(lambda _dt: self.edit_config(text, path))
        except Exception as e:
            self.say("Gagal membaca konfigurasi: " + str(e))


    def edit_config(self, text, path):
        box = BoxLayout(orientation="vertical", spacing=10, padding=10)
        editor = TextInput(text=text, font_size="13sp")
        box.add_widget(editor)
        row = BoxLayout(size_hint_y=None, height=90, spacing=10)
        popup = Popup(title="Edit konfigurasi (hati-hati)", content=box, size_hint=(0.97, 0.95))
        save = ColorButton(GREEN, text="SIMPAN TERENKRIPSI")
        cancel = ColorButton((0.5, 0.5, 0.55, 1), text="TUTUP")
        cancel.bind(on_press=lambda *_: popup.dismiss())
        def do_save(*_):
            popup.dismiss()
            threading.Thread(target=self.save_config, args=(editor.text, path), daemon=True).start()
        save.bind(on_press=do_save)
        row.add_widget(save); row.add_widget(cancel); box.add_widget(row)
        popup.open()

    def save_config(self, text, orig_path):
        try:
            data = open(orig_path, "rb").read()
            start = find_xor_start(data)
            blob = encrypt_usrconfig(text, data, start)
            out = "/sdcard/Download/usrconfig_conf_edited.bin"
            open(out, "wb").write(blob)
            back = decrypt_usrconfig(blob)
            ok = back is not None and back.strip() == text.strip()
            self.say("Konfigurasi tersimpan: " + out)
            self.say("Verifikasi dekripsi ulang: " + ("COCOK" if ok else "TIDAK COCOK"))
            self.say("Upload lewat menu resmi ONT. Backup file asli dulu.")
        except Exception as e:
            self.say("Gagal menyimpan konfigurasi: " + str(e))

    def telnet_popup(self):
        box = BoxLayout(orientation="vertical", spacing=10, padding=10)
        info = Label(text="Telnet manual ke %s port 23. Ketik username/password/perintah sendiri." % self.ip.text,
                     size_hint_y=None, height=80, color=(1, 1, 1, 1))
        box.add_widget(info)
        term = Label(text="", valign="top", halign="left", size_hint_y=None, color=(0.8, 1, 0.8, 1))
        term.bind(texture_size=term.setter("size"))
        sv = ScrollView(); sv.add_widget(term); box.add_widget(sv)
        cmd = TextInput(hint_text="Ketik di sini lalu KIRIM", multiline=False, size_hint_y=None, height=84)
        box.add_widget(cmd)
        row = BoxLayout(size_hint_y=None, height=90, spacing=10)
        popup = Popup(title="Telnet Manual", content=box, size_hint=(0.97, 0.95))
        from telnet_client import TelnetClient
        def on_out(t):
            Clock.schedule_once(lambda _dt: setattr(term, "text", term.text + t))
        def on_status(st):
            Clock.schedule_once(lambda _dt: setattr(term, "text", term.text + "\n[" + st + "]\n"))
        client = TelnetClient(on_out, on_status)
        conn = ColorButton(BLUE, text="CONNECT")
        send = ColorButton(GREEN, text="KIRIM")
        close = ColorButton((0.5, 0.5, 0.55, 1), text="TUTUP")
        def do_conn(*_):
            def run():
                try:
                    client.connect(self.ip.text.strip(), 23)
                except Exception as e:
                    on_out("\nGagal connect: %s (port 23 tertutup? cek CEK PORT dulu)\n" % e)
            threading.Thread(target=run, daemon=True).start()
        def do_send(*_):
            try:
                client.send_line(cmd.text); cmd.text = ""
            except Exception as e:
                on_out("\nGagal kirim: %s\n" % e)
        conn.bind(on_press=do_conn); send.bind(on_press=do_send)
        close.bind(on_press=lambda *_: popup.dismiss())
        row.add_widget(conn); row.add_widget(send); row.add_widget(close)
        box.add_widget(row)
        popup.open()


def decrypt_usrconfig(data):
    """FiberHome usrconfig: XOR kunci naik -> gzip -> tar(usrconfig_conf)."""
    for start in range(0x00, 0x100):
        plain = bytes(b ^ ((start + i) & 0xFF) for i, b in enumerate(data))
        if plain[:2] != b"\x1f\x8b":
            continue
        try:
            tar_bytes = gzip.decompress(plain)
            tf = tarfile.open(fileobj=io.BytesIO(tar_bytes))
            for member in tf.getmembers():
                if "usrconfig_conf" in member.name:
                    raw = tf.extractfile(member).read()
                    return raw.decode("utf-8", "replace")
        except Exception:
            continue
    return None


def find_xor_start(data):
    for start in range(0x100):
        if (data[0] ^ start) == 0x1f and (data[1] ^ ((start + 1) & 0xFF)) == 0x8b:
            return start
    return 0x27


def encrypt_usrconfig(text, orig_data, start):
    plain = bytes(b ^ ((start + i) & 0xFF) for i, b in enumerate(orig_data))
    members = []
    try:
        tf = tarfile.open(fileobj=io.BytesIO(gzip.decompress(plain)))
        for m in tf.getmembers():
            members.append((m, tf.extractfile(m).read() if m.isfile() else None))
    except Exception:
        members = []
    buf = io.BytesIO()
    tf = tarfile.open(fileobj=buf, mode="w")
    raw = text.encode("utf-8")
    done = False
    for m, content in members:
        if "usrconfig_conf" in m.name:
            info = tarfile.TarInfo(m.name); info.size = len(raw); info.mtime = m.mtime; info.mode = m.mode
            tf.addfile(info, io.BytesIO(raw)); done = True
        elif content is not None:
            info = tarfile.TarInfo(m.name); info.size = len(content); info.mtime = m.mtime; info.mode = m.mode
            tf.addfile(info, io.BytesIO(content))
    if not done:
        info = tarfile.TarInfo("usrconfig_conf"); info.size = len(raw)
        tf.addfile(info, io.BytesIO(raw))
    tf.close()
    gz = gzip.compress(buf.getvalue(), compresslevel=9, mtime=0)
    return bytes(b ^ ((start + i) & 0xFF) for i, b in enumerate(gz))


SENSITIVE = ("password", "passwd", "psk", "key", "secret", "pin")


def summarize_config(text):
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    out = ["Konfigurasi terbaca: %d baris UCI." % len(lines), "--- Ringkasan ---"]
    shown = 0
    for ln in lines:
        low = ln.lower()
        if any(k in low for k in ("ssid", "wan", "vlan", "nat", "acl", "telnet",
                                  "ipaddr", "proto", "username", "connectiontype",
                                  "uplink", "tr069", "cwmp")):
            if any(s in low for s in SENSITIVE) and "option" in low:
                parts = ln.split()
                ln = " ".join(parts[:2]) + " '********'"
            out.append(ln)
            shown += 1
            if shown >= 60:
                out.append("... (dipotong, total %d baris)" % len(lines))
                break
    if shown == 0:
        out.extend(lines[:40])
    out.append("Catatan: nilai password/sandi disembunyikan.")
    return "\n".join(out)


class FiberHomeFlasherApp(App):
    title = "FiberHomeFlasher"
    icon = "icon.png"

    def build(self):
        return Main()


if __name__ == "__main__":
    FiberHomeFlasherApp().run()
