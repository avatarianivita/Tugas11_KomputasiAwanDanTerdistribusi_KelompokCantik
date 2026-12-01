# EduCloud - Aplikasi Web Manajemen Pembelajaran (Tugas 11)

Proyek awal front-end dan back-end **EduCloud** menggunakan protokol **HTTP (REST JSON)** dengan penyimpanan *in-memory* (`DATA_STORE`) untuk 3 entitas: `Students`, `Courses`, dan `Submissions`.

## Cara Menjalankan
1. Jalankan back-end HTTP API (Python 3, tanpa library tambahan):
   ```bash
   cd backend
   python3 server.py
   ```
   Server berjalan di `http://localhost:8000`.
2. Jalankan front-end (buka `frontend/index.html` di browser atau jalankan server statis):
   ```bash
   cd frontend
   python3 -m http.server 5500
   ```
   Akses `http://localhost:5500`.

## Script Bash AWS EC2 (Soal 3)
```bash
chmod +x monitor_server.sh
./monitor_server.sh
```
