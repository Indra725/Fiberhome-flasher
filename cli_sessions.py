"""Advanced CLI Session Manager: multi-sesi Telnet + logging + reconnect."""
import time
from telnet_client import TelnetClient


class CliSessionManager:
    def __init__(self, on_output, on_status, log_path="log_cli_sessions.txt"):
        self.on_output, self.on_status = on_output, on_status
        self.log_path = log_path
        self.sessions = {}

    def _log(self, name, text):
        with open(self.log_path, "a", encoding="utf-8") as fh:
            fh.write(f"[{time.strftime('%H:%M:%S')}] [{name}] {text}\n")

    def connect(self, name, ip, port=23, timeout=10):
        def out(t, name=name):
            self._log(name, t.rstrip())
            self.on_output(f"[{name}] {t}")
        def st(s, name=name):
            self._log(name, f"STATUS {s}")
            self.on_status(f"{name}: {s}")
        client = TelnetClient(out, st)
        client.connect(ip, port, timeout=timeout)
        self.sessions[name] = {"client": client, "ip": ip, "port": port}
        return client

    def send(self, name, command):
        self.sessions[name]["client"].send_line(command)
        self._log(name, f"> {command}")

    def reconnect(self, name):
        s = self.sessions[name]
        try:
            s["client"].disconnect()
        except Exception:
            pass
        return self.connect(name, s["ip"], s["port"])

    def disconnect(self, name):
        if name in self.sessions:
            self.sessions[name]["client"].disconnect()
            del self.sessions[name]

    def active(self):
        return sorted(self.sessions)
