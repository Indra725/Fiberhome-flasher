"""GUI Windows FiberHome Firmware Flasher (Tkinter, tanpa dependensi GUI)."""
import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, simpledialog

from flasher import (OntClient, find_form, inspect_firmware, load_config,
                     login_webui, upload_via_discovered_form)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Universal FiberHome Flasher - DaffiyaNet")
        self.geometry("640x520")
        self.config_data = load_config()
        self.firmware = None
        self.backup_done = False

        tk.Label(self, text="IP ONT:").grid(row=0, column=0, sticky="e", padx=6, pady=4)
        self.ip_entry = tk.Entry(self, width=22)
        self.ip_entry.insert(0, self.config_data["ont_ip"])
        self.ip_entry.grid(row=0, column=1, sticky="w")

        tk.Label(self, text="Username:").grid(row=1, column=0, sticky="e", padx=6, pady=4)
        self.user_entry = tk.Entry(self, width=22)
        self.user_entry.insert(0, self.config_data["username"])
        self.user_entry.grid(row=1, column=1, sticky="w")

        tk.Label(self, text="Password:").grid(row=2, column=0, sticky="e", padx=6, pady=4)
        self.pass_entry = tk.Entry(self, width=22, show="*")
        self.pass_entry.grid(row=2, column=1, sticky="w")

        tk.Button(self, text="1. CEK PORT + UNLOCK MENU", command=self.on_diag).grid(row=3, column=0, padx=6, pady=6)
        tk.Button(self, text="INVESTIGASI RP4772 (menu+ACL+endpoint)", command=self.on_probe, bg="#6a1b9a", fg="white").grid(row=3, column=1, padx=6, pady=6)
        tk.Button(self, text="3. Pilih File Firmware", command=self.on_pick).grid(row=4, column=0, padx=6, pady=6)
        self.flash_btn = tk.Button(
            self, text="4. FLASH FIRMWARE", command=self.on_flash,
            state="disabled", bg="#b00020", fg="white",
        )
        self.flash_btn.grid(row=4, column=1, padx=6, pady=6)
        tk.Button(self, text="OPSI 6: TELNET RECOVERY", command=self.on_access_recovery, bg="#ef6c00", fg="white").grid(row=5, column=0, padx=6, pady=6)
        tk.Button(self, text="UPLOAD KONFIGURASI", command=self.on_upload_config).grid(row=5, column=1, padx=6, pady=6)

        tk.Button(self, text="DETEKSI PERANGKAT", command=self.on_detect_device, bg="#2e7d32", fg="white").grid(row=6, column=0, padx=6, pady=6)
        tk.Button(self, text="ACL MANAGER + ANALISIS FIRMWARE", command=self.on_firmware_check).grid(row=6, column=1, padx=6, pady=6)

        # --- Terminal Telnet (administrasi perangkat milik pengguna) ---
        tk.Label(self, text="Port Telnet:").grid(row=7, column=0, sticky="e", padx=6, pady=4)
        self.telnet_port = tk.Entry(self, width=8)
        self.telnet_port.insert(0, "23")
        self.telnet_port.grid(row=7, column=1, sticky="w")
        self.telnet_status = tk.Label(self, text="DISCONNECTED")
        self.telnet_status.grid(row=7, column=1, sticky="e")
        tk.Button(self, text="Connect Telnet", command=self.on_telnet_connect).grid(row=8, column=0, padx=6, pady=4)
        tk.Button(self, text="Disconnect", command=self.on_telnet_disconnect).grid(row=8, column=1, padx=6, pady=4)
        self.telnet_cmd = tk.Entry(self, width=60)
        self.telnet_cmd.grid(row=9, column=0, padx=6, pady=4)
        self.telnet_cmd.bind("<Return>", lambda e: self.on_telnet_send())
        tk.Button(self, text="Kirim Perintah", command=self.on_telnet_send).grid(row=9, column=1, padx=6, pady=4)
        tk.Button(self, text="Clear Terminal", command=lambda: self.log.delete("1.0", "end")).grid(row=10, column=0, padx=6, pady=4)
        self.telnet = None
        self.log = scrolledtext.ScrolledText(self, height=20, width=78)
        self.log.grid(row=11, column=0, columnspan=2, padx=6, pady=6)
        self.say("Peringatan: cocokkan model + versi hardware di stiker unit dengan file firmware.")
        self.say("Cara pakai: 1) isi IP + login, 2) CEK UNLOCK MENU MODEM, 3) FLASH FIRMWARE atau UPLOAD KONFIGURASI.")

    def say(self, text):
        self.log.insert("end", text + "\n")
        self.log.see("end")

    def client(self):
        cfg = dict(self.config_data)
        cfg["ont_ip"] = self.ip_entry.get().strip()
        cfg["username"] = self.user_entry.get().strip()
        cfg["password"] = self.pass_entry.get()
        return OntClient(cfg)

    def run_async(self, fn):
        threading.Thread(target=fn, daemon=True).start()


    def on_telnet_connect(self):
        from telnet_client import TelnetClient
        ip = self.ip_entry.get().strip()
        port = int(self.telnet_port.get().strip() or "23")
        self.telnet = TelnetClient(lambda t: self.after(0, self.say, t.rstrip()),
                                   lambda st: self.after(0, self.telnet_status.config, text=st))
        self.telnet.connect(ip, port)
        self.say(f"Telnet menghubungi {ip}:{port}, login manual di terminal.")

    def on_telnet_disconnect(self):
        if self.telnet:
            self.telnet.disconnect()
            self.telnet = None

    def on_telnet_send(self):
        cmd = self.telnet_cmd.get().strip()
        if self.telnet and cmd:
            self.telnet.send_line(cmd)
            self.telnet_cmd.delete(0, "end")

    def on_check(self):
        def job():
            try:
                ok = self.client().check_connection()
                self.say("Koneksi ke ONT: " + ("OK" if ok else "tidak merespons normal"))
            except Exception as exc:
                self.say(f"Koneksi gagal: {exc}")
        self.run_async(job)

    def on_backup(self):
        dest = filedialog.asksaveasfilename(
            title="Simpan backup config", defaultextension=".conf",
            initialfile="backup_config_fiberhome.conf",
        )
        if not dest:
            return

        def job():
            try:
                client = self.client()
                client.login()
                client.backup_config(dest)
                self.backup_done = True
                self.say(f"Backup config tersimpan: {dest}")
                self.refresh_flash()
            except Exception as exc:
                self.say(f"Backup gagal: {exc}")
        self.run_async(job)

    def on_pick(self):
        path = filedialog.askopenfilename(title="Pilih file firmware FiberHome")
        if not path:
            return
        try:
            self.firmware = inspect_firmware(path)
            self.say(f"Firmware: {os.path.basename(path)}")
            self.say(f"Ukuran: {self.firmware.size} byte")
            self.say(f"SHA-256: {self.firmware.sha256}")
            self.refresh_flash()
        except Exception as exc:
            messagebox.showerror("File ditolak", str(exc))

    def refresh_flash(self):
        ready = self.backup_done and self.firmware is not None
        self.flash_btn.config(state="normal" if ready else "disabled")

    def on_flash(self):
        model = simpledialog.askstring(
            "Konfirmasi terakhir",
            "Ketik model unit persis seperti di stiker (contoh: HG6145F1):",
        )
        if not model:
            return
        if not messagebox.askyesno(
            "Flash firmware?",
            f"Model: {model}\nFile: {os.path.basename(self.firmware.path)}\n"
            f"SHA-256: {self.firmware.sha256}\n\n"
            "Jangan matikan listrik selama proses. Lanjut?",
        ):
            return

        def job():
            try:
                client = self.client()
                self.say("Login: " + login_webui(client))
                self.say("Meng-upload firmware lewat form Local Upgrade unit ini...")
                result = upload_via_discovered_form(client, "firmware", self.firmware.path)
                self.say("Upload selesai. Respons ONT: " + result)
                self.say("Tunggu ONT restart sendiri, jangan cabut listrik.")
            except Exception as exc:
                self.say(f"Flash gagal: {exc}")
        self.run_async(job)


    def on_detect(self):
        def job():
            try:
                client = self.client()
                self.say("Login: " + login_webui(client))
                _, forms = find_form(client, "firmware")
                if not forms:
                    self.say("Tidak ada form upload ditemukan. Menu mungkin dikunci level akun/firmware.")
                for f in forms:
                    self.say(f"Form {f.kind}: {f.action} (field {f.file_field})")
            except Exception as exc:
                self.say(f"Deteksi gagal: {exc}")
        self.run_async(job)



    def on_diag(self):
        def job():
            from diag import diagnose
            ip = self.ip_entry.get().strip()
            self.say(diagnose(ip)["laporan"])
            from unlock import check_unlock
            client = self.client()
            self.say("Login: " + login_webui(client))
            self.say(check_unlock(client)["laporan"])
        self.run_async(job)


    def on_probe(self):
        def job():
            from rp4772 import probe_rp4772
            client = self.client()
            self.say("Login: " + login_webui(client))
            result = probe_rp4772(client, "log_probe_rp4772.txt")
            self.say(result["laporan"])
            self.say("Log tersimpan: log_probe_rp4772.txt")
        self.run_async(job)


    def on_compat(self):
        def job():
            from compat import compatibility_report
            client = self.client()
            self.say("Login: " + login_webui(client))
            self.say(compatibility_report(client))
            self.say("Tersimpan: laporan_kompatibilitas_rp4772.md")
        self.run_async(job)

    def on_inspect_config(self):
        path = filedialog.askopenfilename(title="Pilih file config usrconfig_conf")
        if not path:
            return
        def job():
            from config_inspect import inspect_usrconfig
            self.say(inspect_usrconfig(path)["laporan"])
        self.run_async(job)


    def on_detect_device(self):
        def job():
            from device_detect import detect_device
            client = self.client()
            self.say("Login: " + login_webui(client))
            info = detect_device(client)
            self.device_model = info["model"]
            self.say(info["laporan"])
        self.run_async(job)

    def on_firmware_check(self):
        path = filedialog.askopenfilename(title="Pilih file firmware")
        if not path:
            return
        def job():
            from firmware_manager import firmware_report
            model = getattr(self, "device_model", None)
            if model == "TIDAK DIKETAHUI":
                model = None
            self.say(firmware_report(path, model)["laporan"])
        self.run_async(job)


    def on_access_recovery(self):
        def job():
            from access_recovery import analyze_access
            client = self.client()
            self.say("Login: " + login_webui(client))
            result = analyze_access(client, self.ip_entry.get().strip())
            self.say(result["laporan"])
            self.say("Log: log_access_recovery.txt")
            from acl_manager import acl_report
            self.say(acl_report(client))
        self.run_async(job)


    def on_acl_manager(self):
        def job():
            from acl_manager import acl_report
            client = self.client()
            self.say("Login: " + login_webui(client))
            self.say(acl_report(client))
        self.run_async(job)

    def on_firmware_analyze(self):
        path = filedialog.askopenfilename(title="Pilih file firmware untuk dianalisis")
        if not path:
            return
        def job():
            from firmware_analyzer import analyze_firmware
            self.say(analyze_firmware(path)["laporan"])
        self.run_async(job)

    def on_unlock(self):
        def job():
            from unlock import check_unlock
            client = self.client()
            self.say("Login: " + login_webui(client))
            status = check_unlock(client)
            self.say(status["laporan"])
        self.run_async(job)

    def on_upload_config(self):
        path = filedialog.askopenfilename(title="Pilih file konfigurasi FiberHome")
        if not path:
            return
        if not messagebox.askyesno("Upload konfigurasi?",
                f"File: {os.path.basename(path)}\nONT akan restart setelah restore. Lanjut?"):
            return
        def job():
            try:
                client = self.client()
                self.say("Login: " + login_webui(client))
                result = upload_via_discovered_form(client, "config", path)
                self.say("Upload konfigurasi selesai. Respons ONT: " + result)
            except Exception as exc:
                self.say(f"Upload konfigurasi gagal: {exc}")
        self.run_async(job)


def startup_log(msg):
    try:
        with open("fiberhomeflasher_startup.log", "a", encoding="utf-8") as fh:
            fh.write(msg + "\n")
    except Exception:
        pass


if __name__ == "__main__":
    startup_log("start")
    App().mainloop()
