# FiberHome Firmware Flasher (Windows)

Aplikasi Windows untuk membantu proses upgrade firmware ONT FiberHome lewat web UI lokal.
Dibuat untuk teknisi: cek koneksi, backup konfigurasi dulu, verifikasi file firmware
(model + checksum SHA-256), baru upload dengan konfirmasi berlapis.

> PERINGATAN: Flash firmware yang salah model/versi bisa membuat unit brick.
> Aplikasi ini TIDAK menjamin firmware apa pun cocok untuk unit Anda.
> Selalu cocokkan model + versi hardware di stiker unit dengan file firmware,
> dan jangan matikan listrik selama proses upgrade.

## Fitur
- Cek koneksi ke ONT (IP default 192.168.1.1)
- Backup konfigurasi sebelum flash (unduh config dari web UI bila endpoint tersedia)
- Verifikasi file firmware: ukuran, SHA-256, ekstensi
- Konfirmasi berlapis: ketik model unit sebelum tombol flash aktif
- Log proses lengkap, tersimpan ke file
- Endpoint upload dapat disesuaikan per model lewat `config.json`
  (firmware FiberHome berbeda-beda antar model/versi)

## Cara jalan dari source
```
pip install -r requirements.txt
python src/app.py
```

## Build jadi .exe (di Windows)
```
pip install pyinstaller
pyinstaller --onefile --windowed --name FiberHomeFlasher src/app.py
```
Hasilnya di folder `dist/FiberHomeFlasher.exe`.

## Konfigurasi endpoint
Salin `config.example.json` menjadi `config.json`, sesuaikan path login,
backup, dan upload firmware dengan model unit Anda. Nilai bawaan adalah
contoh umum web UI FiberHome dan WAJIB diverifikasi di unit cadangan dulu.

## Lisensi
MIT. Gunakan dengan risiko sendiri.

## v2: penemuan form otomatis (segala model FiberHome)
Aplikasi login mengikuti sesi web UI (ajax sessionid bila tersedia), lalu
menelusuri halaman web UI unit yang terhubung dan menemukan form upload
firmware (Local Upgrade) serta form restore konfigurasi apa adanya,
termasuk field tersembunyi. Jadi aplikasi mengikuti firmware unit,
bukan satu endpoint tebakan. Bila menu dikunci level akun/operator,
aplikasi melaporkan form yang ada dan berhenti, tidak memaksa.
