import json
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

# Struktur Penyimpanan In-Memory Hardcoded (Sesuai Tugas 9 & 10 EduCloud)
DATA_STORE = {
    "users": {
        "103012300360": {"username": "103012300360", "name": "Azzahra Nurul Fitri", "password": "123", "role": "Dosen"},
        "103012430026": {"username": "103012430026", "name": "Athayya Ramadhanti F.I", "password": "123", "role": "Mahasiswa"},
        "103012430040": {"username": "103012430040", "name": "Avatariani Purnama Devi", "password": "123", "role": "Mahasiswa"},
        "103012430062": {"username": "103012430062", "name": "Shanya Azzahra", "password": "123", "role": "Mahasiswa"},
    },
    "students": {
        "S001": {"student_id": "S001", "name": "Shanya Azzahra", "nim": "103012430062", "major": "S1 Informatika", "semester": 5, "active_status": True},
        "S002": {"student_id": "S002", "name": "Athayya Ramadhanti F.I", "nim": "103012430026", "major": "S1 Informatika", "semester": 5, "active_status": True},
        "S003": {"student_id": "S003", "name": "Azzahra Nurul Fitri", "nim": "103012300360", "major": "S1 Informatika", "semester": 5, "active_status": True},
        "S004": {"student_id": "S004", "name": "Avatariani Purnama Devi", "nim": "103012430040", "major": "S1 Informatika", "semester": 5, "active_status": True},
    },
    "courses": {
        "CS301": {"course_id": "CS301", "course_name": "Komputasi Awan dan Terdistribusi", "lecturer": "Immanuel Sembiring", "credits": 3, "quota": 40, "enrolled_count": 38},
        "CS302": {"course_id": "CS302", "course_name": "Keamanan Siber", "lecturer": "Dosen Pengampu", "credits": 3, "quota": 40, "enrolled_count": 35},
    },
    "submissions": {
        "SUB-01": {"submission_id": "SUB-01", "student_id": "S001", "course_id": "CS301", "task_title": "Tugas 11 - IaaS & Wireframe", "submitted_date": "2026-12-01", "score": 95, "status": "Graded"},
        "SUB-02": {"submission_id": "SUB-02", "student_id": "S002", "course_id": "CS301", "task_title": "Tugas 11 - IaaS & Wireframe", "submitted_date": "2026-12-01", "score": None, "status": "Submitted"},
    },
}


class EduCloudHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length).decode("utf-8")) if length else {}

    def do_OPTIONS(self):
        self._send_json(204, {})

    def do_GET(self):
        path = urlparse(self.path).path.rstrip("/")
        if path == "/api/health":
            return self._send_json(200, {"status": "ok", "service": "EduCloud HTTP API"})
        parts = [p for p in path.split("/") if p]
        if len(parts) == 2 and parts[0] == "api" and parts[1] in ("students", "courses", "submissions"):
            return self._send_json(200, {"data": list(DATA_STORE[parts[1]].values())})
        if len(parts) == 3 and parts[0] == "api" and parts[1] in ("students", "courses", "submissions"):
            item = DATA_STORE[parts[1]].get(parts[2])
            return self._send_json(200, {"data": item}) if item else self._send_json(404, {"error": "Data tidak ditemukan"})
        return self._send_json(404, {"error": "Endpoint tidak ditemukan"})

    def do_POST(self):
        path = urlparse(self.path).path.rstrip("/")
        payload = self._read_json()

        if path == "/api/login":
            user = DATA_STORE["users"].get(payload.get("username", ""))
            if user and user["password"] == payload.get("password"):
                return self._send_json(200, {"message": "Login berhasil", "user": {"username": user["username"], "name": user["name"], "role": user["role"]}})
            return self._send_json(401, {"error": "NIM/Username atau password salah"})

        if path == "/api/register":
            uname = payload.get("username", "").strip()
            if not uname or uname in DATA_STORE["users"]:
                return self._send_json(400, {"error": "NIM/Username sudah terdaftar atau kosong"})
            DATA_STORE["users"][uname] = {
                "username": uname,
                "name": payload.get("name", uname),
                "password": payload.get("password", "123"),
                "role": payload.get("role", "Mahasiswa"),
            }
            return self._send_json(201, {"message": "Registrasi berhasil"})

        parts = [p for p in path.split("/") if p]
        if len(parts) == 2 and parts[0] == "api" and parts[1] in ("students", "courses", "submissions"):
            entity = parts[1]
            if entity == "submissions":
                # Validasi Mahasiswa aktif (UC6) dan Kuota Kelas (UC7)
                st = DATA_STORE["students"].get(payload.get("student_id"))
                cr = DATA_STORE["courses"].get(payload.get("course_id"))
                if not st or not st.get("active_status"):
                    return self._send_json(400, {"error": "Mahasiswa tidak ditemukan atau tidak aktif"})
                if not cr or cr["enrolled_count"] > cr["quota"]:
                    return self._send_json(400, {"error": "Mata kuliah tidak ditemukan atau kuota penuh"})
                new_id = f"SUB-{len(DATA_STORE['submissions']) + 1:02d}"
                payload.setdefault("submitted_date", str(date.today()))
                payload.setdefault("status", "Submitted")
                payload.setdefault("score", None)
                payload["submission_id"] = new_id
                DATA_STORE["submissions"][new_id] = payload
                return self._send_json(201, {"message": "Tugas berhasil dikumpulkan", "data": payload})
            elif entity == "students":
                new_id = f"S{len(DATA_STORE['students']) + 1:03d}"
                payload["student_id"] = new_id
                payload.setdefault("active_status", True)
                DATA_STORE["students"][new_id] = payload
                return self._send_json(201, {"message": "Mahasiswa ditambahkan", "data": payload})
            elif entity == "courses":
                new_id = payload.get("course_id") or f"CS{301 + len(DATA_STORE['courses'])}"
                payload["course_id"] = new_id
                DATA_STORE["courses"][new_id] = payload
                return self._send_json(201, {"message": "Mata kuliah ditambahkan", "data": payload})
        return self._send_json(404, {"error": "Endpoint tidak ditemukan"})

    def do_PUT(self):
        path = urlparse(self.path).path.rstrip("/")
        parts = [p for p in path.split("/") if p]
        if len(parts) == 3 and parts[0] == "api" and parts[1] in ("students", "courses", "submissions"):
            item = DATA_STORE[parts[1]].get(parts[2])
            if not item:
                return self._send_json(404, {"error": "Data tidak ditemukan"})
            item.update(self._read_json())
            return self._send_json(200, {"message": "Data diperbarui", "data": item})
        return self._send_json(404, {"error": "Endpoint tidak ditemukan"})

    def do_DELETE(self):
        path = urlparse(self.path).path.rstrip("/")
        parts = [p for p in path.split("/") if p]
        if len(parts) == 3 and parts[0] == "api" and parts[1] in ("students", "courses", "submissions"):
            removed = DATA_STORE[parts[1]].pop(parts[2], None)
            if not removed:
                return self._send_json(404, {"error": "Data tidak ditemukan"})
            return self._send_json(200, {"message": "Data dihapus", "data": removed})
        return self._send_json(404, {"error": "Endpoint tidak ditemukan"})


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8000), EduCloudHandler)
    print("EduCloud Backend berjalan di http://localhost:8000")
    server.serve_forever()
