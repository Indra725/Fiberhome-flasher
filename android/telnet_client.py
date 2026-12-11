"""Klien Telnet interaktif untuk administrasi perangkat milik pengguna.

Pengguna memasukkan IP, port (default 23), username, dan password
sendiri. Modul ini hanya membuka koneksi, mengirim perintah yang
diketik pengguna, dan menampilkan respons. Tidak ada perintah
otomatis, tidak ada kredensial bawaan.
"""
import socket
import threading

IAC, DONT, DO, WONT, WILL, SB, SE = 255, 254, 253, 252, 251, 250, 240


class TelnetClient:
    def __init__(self, on_output, on_status):
        self.on_output = on_output      # callback(str)
        self.on_status = on_status      # callback(str) status
        self.sock = None
        self._reader = None
        self._stop = threading.Event()

    def connect(self, ip, port=23, timeout=10):
        self.on_status("CONNECTING")
        try:
            self.sock = socket.create_connection((ip, int(port)), timeout=timeout)
        except socket.timeout:
            self.on_status("TIMEOUT")
            raise
        except OSError:
            self.on_status("DISCONNECTED")
            raise
        self.sock.settimeout(None)
        self._stop.clear()
        self._reader = threading.Thread(target=self._read_loop, daemon=True)
        self._reader.start()
        self.on_status("CONNECTED")

    def _read_loop(self):
        buf = b""
        while not self._stop.is_set() and self.sock:
            try:
                data = self.sock.recv(4096)
            except OSError:
                break
            if not data:
                break
            buf += data
            text, buf = self._strip_iac(buf)
            if text:
                self.on_output(text.decode("utf-8", "replace"))
                low = text.decode("utf-8", "replace").lower()
                if "login incorrect" in low or "authentication failed" in low:
                    self.on_status("AUTHENTICATION FAILED")
        if not self._stop.is_set():
            self.on_status("DISCONNECTED")

    @staticmethod
    def _strip_iac(buf):
        out, i = bytearray(), 0
        while i < len(buf):
            if buf[i] == IAC:
                if i + 1 >= len(buf):
                    return bytes(out), buf[i:]
                cmd = buf[i + 1]
                if cmd == IAC:
                    out.append(IAC); i += 2
                elif cmd in (DO, DONT, WILL, WONT):
                    if i + 2 >= len(buf):
                        return bytes(out), buf[i:]
                    i += 3
                elif cmd == SB:
                    end = buf.find(bytes([IAC, SE]), i)
                    if end == -1:
                        return bytes(out), buf[i:]
                    i = end + 2
                else:
                    i += 2
            else:
                out.append(buf[i]); i += 1
        return bytes(out), b""

    def send_line(self, text):
        if not self.sock:
            raise RuntimeError("Belum terhubung")
        self.sock.sendall((text + "\r\n").encode())

    def disconnect(self):
        self._stop.set()
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass
            self.sock = None
        self.on_status("DISCONNECTED")
