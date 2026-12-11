"""FiberHomeFlasher Android (Kivy). Fungsi inti sama dengan versi exe:
deteksi perangkat, cek port+unlock, investigasi, opsi 6, telnet manual.
"""
import threading
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.clock import Clock


class Main(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="vertical", **kw)
        self.ip = TextInput(text="192.168.1.1", multiline=False, size_hint_y=None, height=90)
        self.user = TextInput(text="admin", multiline=False, size_hint_y=None, height=90)
        self.pw = TextInput(password=True, multiline=False, size_hint_y=None, height=90)
        self.mode = Spinner(text="Wireless (WiFi ONT)", values=["Wireless (WiFi ONT)", "Kabel LAN (USB-OTG Ethernet)"], size_hint_y=None, height=90)
        self.add_widget(self.mode)
        for w in (self.ip, self.user, self.pw):
            self.add_widget(w)
        for label, fn in [("DETEKSI PERANGKAT", self.detect),
                          ("CEK PORT + UNLOCK MENU", self.diag),
                          ("INVESTIGASI RP4742", self.probe),
                          ("OPSI 6: TELNET RECOVERY", self.recovery)]:
            b = Button(text=label, size_hint_y=None, height=110)
            b.bind(on_press=lambda _b, f=fn: threading.Thread(target=f, daemon=True).start())
            self.add_widget(b)
        self.out = Label(text="Siap.", valign="top", size_hint_y=None)
        self.out.bind(texture_size=self.out.setter("size"))
        sv = ScrollView()
        sv.add_widget(self.out)
        self.add_widget(sv)

    def say(self, text):
        Clock.schedule_once(lambda _dt: setattr(self.out, "text", self.out.text + "\n" + str(text)))

    def client(self):
        from flasher import OntClient
        return OntClient(self.ip.text.strip(), self.user.text.strip(), self.pw.text)

    def detect(self):
        try:
            from flasher import login_webui
            from device_detect import detect_device
            c = self.client(); self.say("Mode: " + self.mode.text)
            self.say("Login: " + login_webui(c))
            self.say(detect_device(c)["laporan"])
        except Exception as e:
            self.say(f"Gagal: {e}")

    def diag(self):
        try:
            from diag import diagnose
            self.say(diagnose(self.ip.text.strip()))
        except Exception as e:
            self.say(f"Gagal: {e}")

    def probe(self):
        try:
            from flasher import login_webui
            from rp4772 import probe_rp4772
            c = self.client(); self.say("Login: " + login_webui(c))
            self.say(probe_rp4772(c))
        except Exception as e:
            self.say(f"Gagal: {e}")

    def recovery(self):
        try:
            from flasher import login_webui
            from access_recovery import analyze_access
            from acl_manager import acl_report
            c = self.client(); self.say("Login: " + login_webui(c))
            self.say(analyze_access(c, self.ip.text.strip()))
            self.say(acl_report(c))
        except Exception as e:
            self.say(f"Gagal: {e}")


class FiberHomeFlasherApp(App):
    def build(self):
        return Main()


if __name__ == "__main__":
    FiberHomeFlasherApp().run()
