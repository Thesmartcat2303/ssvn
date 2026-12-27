"""Máy chủ localhost cho tavvkkj.xyz — chạy cục bộ, mặc định ngoại tuyến.

Thứ tự xử lý yêu cầu:
  1. bản sao cục bộ                (telechargement/)
  2. bộ nhớ đệm lưu trên đĩa       (cache/)
  3. mạng                         — chỉ khi ONLINE=1

Việc kích hoạt bản đồ (/reborn-api/v1/activate) được xử lý hoàn toàn cục bộ:
lấy lại gói nội dung từ bộ nhớ đệm, tạo lại token và ký bằng khóa cục bộ
(activation_locale.py), không cần gọi gateway qua mạng.

Cách dùng:
  python3 serve_localhost.py [port]        (mặc định 8907)
  ONLINE=1 python3 serve_localhost.py      # cho phép dùng mạng dự phòng
"""
import mimetypes
import glob
import json
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, unquote, quote

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "telechargement")
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache")
ORIGINE = "https://tavvkkj.xyz"
PORT = 8907
HOST = os.environ.get("HOST", "127.0.0.1")   # HOST=0.0.0.0 để dùng LAN / đường hầm
OFFLINE = os.environ.get("ONLINE") != "1"   # mặc định ngoại tuyến
SURFVT_PUBLIC = os.environ.get("SURFVT_PUBLIC")
SURFVT_PUBLIC = os.path.realpath(SURFVT_PUBLIC) if SURFVT_PUBLIC else None
SURFVT_DIRS = ("maps", "maps-shared", "map-icons", "moggers", "imported-builds", "downloads")

TYPE_SUP = {".webp": "image/webp", ".js": "text/javascript", ".css": "text/css",
            ".html": "text/html; charset=utf-8", ".json": "application/json",
            ".bin": "application/octet-stream", ".br": "application/octet-stream",
            ".wasm": "application/wasm", ".bundle": "application/octet-stream"}

def _fichier_existant(chemin_relatif):
    p = os.path.normpath(os.path.join(RACINE, chemin_relatif.lstrip("/")))
    if not (p == RACINE or p.startswith(RACINE + os.sep)):
        return None
    return p if os.path.isfile(p) else None

def _fichier_surfvt(chemin_relatif):
    """Chỉ phục vụ các thư mục web từ bản build do người dùng cung cấp."""
    if not SURFVT_PUBLIC or not os.path.isdir(SURFVT_PUBLIC):
        return None
    rel = chemin_relatif.lstrip("/")
    if rel.split("/", 1)[0] not in SURFVT_DIRS:
        return None
    p = os.path.realpath(os.path.join(SURFVT_PUBLIC, rel))
    if not p.startswith(SURFVT_PUBLIC + os.sep):
        return None
    return p if os.path.isfile(p) else None

def _surfvt_san_sang(ten):
    """Kiểm tra các tệp cốt lõi trước khi bật nút chơi."""
    if not SURFVT_PUBLIC or not os.path.isdir(SURFVT_PUBLIC):
        return False
    base = os.path.join(SURFVT_PUBLIC, "maps", ten)
    if not os.path.isfile(os.path.join(base, "index.html")):
        return False
    if ten == "subwaycrackers":
        return all(os.path.isfile(os.path.join(base, "Build", "SubwayCracker." + ext))
                   for ext in ("loader.js", "framework.js", "wasm", "data"))
    if not os.path.isfile(os.path.join(base, "UnityLoader.2019.2.js")):
        return False
    for manifest in glob.glob(os.path.join(base, "build", "*", "*.json")):
        try:
            with open(manifest, encoding="utf-8") as f:
                cfg = json.load(f)
            targets = [cfg[k] for k in ("dataUrl", "wasmCodeUrl", "wasmFrameworkUrl")]
            for url in targets:
                if not isinstance(url, str) or "://" in url:
                    raise ValueError("URL bên ngoài")
                path = url.split("?", 1)[0].split("#", 1)[0]
                rel = path.lstrip("/") if path.startswith("/") else os.path.relpath(
                    os.path.join(os.path.dirname(manifest), path), SURFVT_PUBLIC)
                if not _fichier_surfvt(rel):
                    raise FileNotFoundError(rel)
            return True
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return False

class Gestionnaire(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _cors(self):
        # Một phần JavaScript dùng URL cố định http://localhost:8907; nếu mở
        # trang từ 127.0.0.1:8907 thì yêu cầu sẽ khác nguồn.
        # Chỉ cho phép nguồn cục bộ và tên miền của trò chơi (trang chính thức
        # có thể tải bản build qua đường hầm nocoin). Phản chiếu mọi nguồn khi
        # có thông tin xác thực sẽ cho phép trang bất kỳ đọc máy chủ này.
        origine = self.headers.get("Origin") if hasattr(self, "headers") else None
        if origine and re.fullmatch(
                r"https?://([a-z0-9-]+\.)*(tavvkkj\.xyz|voltmaps\.xyz|webtvmedia\.net"
                r"|localhost|127\.0\.0\.1|\[::1\])(:\d+)?", origine.lower()):
            self.send_header("Access-Control-Allow-Origin", origine)
            self.send_header("Access-Control-Allow-Credentials", "true")
            self.send_header("Access-Control-Allow-Headers", "*")
            self.send_header("Access-Control-Expose-Headers", "*")
        self.send_header("Vary", "Origin")

    @staticmethod
    def _chemin_sure(chemin):
        """Trả về None nếu đường dẫn đã giải mã chứa ký tự điều khiển (CRLF…)."""
        return chemin if chemin and all(ord(c) >= 0x20 for c in chemin) else None

    # ---------- tệp cục bộ ----------
    def _chemin_local(self, chemin_net):
        segs = [s for s in chemin_net.split("/") if s]
        variantes = [chemin_net] + ["/" + "/".join(segs[i:]) for i in range(1, min(4, len(segs)))]
        for base in variantes:
            for c in (base, base.rstrip("/") + ".html", base.rstrip("/") + "/index.html"):
                p = _fichier_existant(c) or _fichier_surfvt(c)
                if p:
                    return p
        return None

    @staticmethod
    def _cache_control(chemin):
        chemin = chemin.replace("\\", "/")
        if "/game-assets/" in chemin:
            return "public, max-age=2592000"          # ảnh thu nhỏ: 30 ngày
        if "/reborn/content/" in chemin or "/builds/" in chemin:
            return "public, max-age=86400"            # nội dung/bản build: 24 giờ
        if "/pogo/" in chemin or "/training/" in chemin:
            # Trình duyệt cần giữ các bản build Pogo/Training không đổi
            # (có thể đến 160 MB mỗi bản đồ); nếu không sẽ tải lại mỗi lần mở.
            # Trang và manifest dùng no-cache để bản sửa có hiệu lực ngay.
            if chemin.endswith(".html") or chemin.endswith(".json"):
                return "no-cache"
            return "public, max-age=2592000, immutable"
        if SURFVT_PUBLIC and chemin.startswith(SURFVT_PUBLIC + os.sep):
            return "no-cache" if chemin.endswith((".html", ".json")) else "public, max-age=86400"
        return "no-cache"                             # HTML, API, JSON

    def _servir_fichier(self, chemin, code=200):
        kich_thuoc = os.path.getsize(chemin)
        ext = os.path.splitext(chemin)[1].lower()
        ctype = TYPE_SUP.get(ext) or mimetypes.guess_type(chemin)[0] or "application/octet-stream"
        # Trong bản sao này, quy trình chuẩn bị đã giải nén tệp ".br" ngay tại
        # chỗ ("framework.js.br" chứa JavaScript thuần). Framework được tải bằng
        # thẻ <script>, nên phải trả kiểu text/javascript và KHÔNG có
        # Content-Encoding; nếu không, trình duyệt (nosniff) sẽ không chạy nó.
        # Điều này xảy ra qua đường hầm nocoin, nơi không có lớp JS cục bộ xử lý.
        # Các tệp .br khác vẫn được gửi dưới dạng octet-stream thô.
        encodage = None
        if ext == ".js.br" or chemin.lower().endswith(".js.br"):
            ctype = "text/javascript"
        # Các tệp .wasm.br của bản Enhanced chứa wasm THÔ (đã giải nén tại chỗ).
        # Thiếu application/wasm thì compileStreaming của Unity thất bại và
        # phải chuyển sang ArrayBuffer (khởi động chậm hơn, console báo
        # « Incorrect response MIME type »).
        if chemin.lower().endswith(".wasm.br") or ext == ".wasm":
            ctype = "application/wasm"
        try:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            if encodage:
                self.send_header("Content-Encoding", encodage)
            self.send_header("Content-Length", str(kich_thuoc))
            self.send_header("Cache-Control", self._cache_control(chemin))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self._cors()
            self.end_headers()
            if self.command != "HEAD":
                with open(chemin, "rb") as f:
                    while True:
                        khoi = f.read(1024 * 1024)
                        if not khoi:
                            break
                        self.wfile.write(khoi)
        except (BrokenPipeError, ConnectionResetError):
            pass

    # ---------- bộ nhớ đệm ----------
    def _cle_cache(self, chemin_net):
        partie = urlsplit(chemin_net)
        cle = partie.path.strip("/") + ("@" + partie.query if partie.query else "")
        # Nội dung POST API (activate/session) xác định được (nonce và bước bắt
        # tay cố định); đưa vào khóa để có thể dùng lại phản hồi khi ngoại tuyến.
        corps = getattr(self, "_corps", b"") or b""
        if corps:
            import hashlib
            cle += "@" + hashlib.sha1(corps).hexdigest()[:20]
        cle = re.sub(r"[^A-Za-z0-9._@=-]", "_", cle)
        if not cle:
            cle = "index"
        if len(cle) > 200:   # URL có mã băm dài -> rút gọn thành tên ổn định
            cle = cle[:100] + "_" + re.sub(r"[^A-Za-z0-9]", "", cle)[-40:]
        return os.path.join(CACHE, cle)

    def _servir_cache(self, cle):
        meta = cle + ".type"
        if os.path.isfile(cle) and os.path.isfile(meta):
            with open(meta, encoding="ascii") as f:
                ctype = f.read().strip()
            with open(cle, "rb") as f:
                corps = f.read()
            try:
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(corps)))
                self.send_header("Cache-Control", self._cache_control(cle))
                self.send_header("X-Content-Type-Options", "nosniff")
                self._cors()
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(corps)
                return True
            except (BrokenPipeError, ConnectionResetError):
                return True
        return False

    # ---------- mạng ----------
    def _proxy(self):
        corps_req = getattr(self, "_corps", None)
        partie = urlsplit(self.path)
        chemin = unquote(partie.path)
        # API Reborn: /reborn-api/* -> https://reborn.tavvkkj.xyz/* (tránh CORS).
        if chemin.startswith("/reborn-api/"):
            # Kích hoạt cục bộ: lấy lại gói từ bộ nhớ đệm và ký token trên máy.
            # ACTIV_RESEAU=1 bật proxy nguồn để làm mới bộ nhớ đệm.
            if (chemin.rstrip("/") == "/reborn-api/v1/activate"
                    and self.command == "POST" and os.environ.get("ACTIV_RESEAU") != "1"):
                try:
                    import activation_locale
                    statut, data, ctype = activation_locale.activer(corps_req)
                except Exception as e:
                    sys.stderr.write("lỗi kích hoạt cục bộ: %r\n" % (e,))
                    statut, data, ctype = 500, '{"erreur":"lỗi kích hoạt cục bộ"}'.encode("utf-8"), "application/json"
                self._repondre(statut, ctype, data)
                return
            cle = self._cle_cache("/reborn-api" + partie.path[len("/reborn-api"):] +
                                  (("?" + partie.query) if partie.query else ""))
            # Nội dung POST xác định được (nonce và bước bắt tay cố định trên
            # máy), nên có thể dùng lại phản hồi khi ngoại tuyến.
            if self._servir_cache(cle):
                return
            import urllib.request as _ur
            req = _ur.Request("https://reborn.tavvkkj.xyz" + self.path[len("/reborn-api"):],
                              data=corps_req, method=self.command)
            for h in ("Accept", "Content-Type", "User-Agent"):
                if self.headers.get(h):
                    req.add_header(h, self.headers[h])
            # API kiểm tra nguồn; gửi yêu cầu với nguồn là trang chính thức.
            req.add_header("Origin", "https://tavvkkj.xyz")
            req.add_header("Referer", "https://tavvkkj.xyz/")
            if corps_req and b"activate" in partie.path.encode():
                sys.stderr.write("nội dung activate: %s\n" % corps_req[:800].decode("utf-8", "replace"))
            if OFFLINE:
                try:
                    corps = '{"erreur":"API Reborn không khả dụng khi ngoại tuyến"}'.encode("utf-8")
                    self.send_response(502)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(corps)))
                    self._cors()
                    self.end_headers()
                    self.wfile.write(corps)
                except (BrokenPipeError, ConnectionResetError):
                    pass
                return
            try:
                with _ur.urlopen(req, timeout=60) as rep:
                    data = rep.read()
                    ctype = rep.headers.get("Content-Type", "application/json")
                    self._mettre_en_cache(cle, data, ctype)
                    self.send_response(rep.status)
                    self.send_header("Content-Type", ctype)
                    self.send_header("Content-Length", str(len(data)))
                    # Đã bỏ phần xử lý header cũ.
                    self._cors()
                    self.end_headers()
                    if self.command != "HEAD":
                        self.wfile.write(data)
            except Exception as e:
                sys.stderr.write("lỗi proxy Reborn: %r\n" % (e,))
                try:
                    corps = '{"erreur":"API Reborn không khả dụng"}'.encode("utf-8")
                    self.send_response(502)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(corps)))
                    self._cors()
                    self.end_headers()
                    self.wfile.write(corps)
                except (BrokenPipeError, ConnectionResetError):
                    pass
            return
        cle = self._cle_cache(self.path)
        if self._servir_cache(cle):
            return
        # Công cụ đôi lúc yêu cầu nội dung có ?troCors=… của service worker,
        # đôi lúc không; thử dạng còn lại trước khi báo không tìm thấy.
        if chemin.startswith("/reborn/content/"):
            partie_q = urlsplit(self.path)
            if partie_q.query:
                if self._servir_cache(self._cle_cache(partie_q.path)):
                    return
            else:
                if self._servir_cache(self._cle_cache(chemin + "?troCors=local-fe4e150b20e9")):
                    return
        if OFFLINE:
            corps = "404 ngoại tuyến (chưa tải trước)".encode("utf-8")
            try:
                self.send_response(404)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(corps)))
                self.send_header("X-Cache", "OFFLINE-MISS")
                self._cors()
                self.end_headers()
                self.wfile.write(corps)
            except (BrokenPipeError, ConnectionResetError):
                pass
            return
        try:
            import urllib.request
            import urllib.error
            # Nội dung bản đồ và bản build ở assets.*; phần khác ở nguồn chính.
            if chemin.startswith("/reborn/content/") or chemin.startswith("/builds/"):
                origine = "https://assets.tavvkkj.xyz"
            else:
                origine = ORIGINE
            req = urllib.request.Request(origine + self.path, data=corps_req, method=self.command)
            for h in ("Accept", "Accept-Language", "Content-Type", "Referer", "User-Agent"):
                if self.headers.get(h):
                    req.add_header(h, self.headers[h])
            with urllib.request.urlopen(req, timeout=60) as rep:
                data = rep.read()
                ctype = rep.headers.get("Content-Type", "application/octet-stream")
                self._mettre_en_cache(cle, data, ctype)
                self._repondre(rep.status, ctype, data)
        except Exception as e:
            sys.stderr.write("proxy %s: %r\n" % (chemin[:80], e))
            corps = "502 máy chủ nguồn không khả dụng".encode("utf-8")
            try:
                self.send_response(502)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(corps)))
                self._cors()
                self.end_headers()
                self.wfile.write(corps)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def _mettre_en_cache(self, cle, data, ctype):
        try:
            chemin = os.path.abspath(cle)
            if not chemin.startswith(CACHE + os.sep):
                return
            with open(chemin, "wb") as f:
                f.write(data)
            with open(chemin + ".type", "w", encoding="ascii") as f:
                f.write(ctype)
        except OSError:
            pass

    def _repondre(self, code, ctype, data):
        try:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-Cache", "MISS")
            self._cors()
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass

    # ---------- phương thức HTTP ----------
    def do_GET(self):
        partie = urlsplit(self.path)
        chemin = unquote(partie.path)
        if self._chemin_sure(chemin) is None:
            return self._repondre(400, "text/plain; charset=utf-8", "400 đường dẫn không hợp lệ".encode("utf-8"))
        if chemin == "/surfvt-status.json":
            catalogue = _fichier_existant("maps.json")
            with open(catalogue, encoding="utf-8") as f:
                cartes = json.load(f)
            dispo = [slug for slug, info in cartes.items() if _surfvt_san_sang(info["surfvt"])]
            return self._repondre(200, "application/json", json.dumps({"available": dispo}).encode("utf-8"))
        # Với tuyến trò chơi (<carte>/reborn/<mode>), luôn trả vỏ SPA cục bộ
        # TRƯỚC khi tìm tệp (nếu không, /x/reborn/enhanced có thể trỏ tới
        # enhanced.html — trang chuyển hướng — rồi tải lại thư viện bản đồ).
        if not os.path.splitext(chemin)[1] and "/reborn/" in chemin:
            coquille = _fichier_existant("index.html")
            if coquille:
                return self._servir_fichier(coquille)
        cible = self._chemin_local(chemin)
        if cible:
            if (chemin.endswith(".html") and not chemin.startswith("/assets/")
                    and chemin.split("/", 2)[1] not in SURFVT_DIRS):
                return self._rediriger(chemin[:-5] or "/")
            return self._servir_fichier(cible)
        # Tên tệp có chứa nguyên văn "?v=3" (favicon, v.v.).
        brut = chemin + (("?" + partie.query) if partie.query else "")
        p = _fichier_existant(brut)
        if p:
            return self._servir_fichier(p)
        # Tuyến SPA chưa biết (ví dụ /atlanta/reborn/original) -> vỏ SPA cục bộ.
        if not os.path.splitext(chemin)[1] and "/reborn/" in chemin:
            coquille = _fichier_existant("index.html")
            if coquille:
                return self._servir_fichier(coquille)
        if chemin.split("/", 2)[1] in SURFVT_DIRS:
            return self._repondre(404, "text/plain; charset=utf-8", b"Build SurfVT14 chua duoc cai")
        return self._proxy()

    def do_HEAD(self):
        self.do_GET()


    def do_OPTIONS(self):
        try:
            self.send_response(204)
            self._cors()
            self.send_header("Content-Length", "0")
            self.end_headers()
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_POST(self):
        # Chỉ đọc nội dung yêu cầu một lần rồi đóng kết nối. Nếu trả POST từ
        # bộ nhớ đệm mà không đọc hết nội dung, keep-alive sẽ lệch trạng thái
        # (JSON còn lại bị đọc thành phương thức HTTP và trả lỗi 501).
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        n = max(0, min(n, 1 << 20))   # Giới hạn: POST hợp lệ không quá 1 MiB.
        self._corps = self.rfile.read(n) if n > 0 else b""
        self.close_connection = True
        self._proxy()

    def _rediriger(self, vers):
        vers = "".join(c for c in vers if ord(c) >= 0x20)   # Ngăn chèn header.
        try:
            self.send_response(301)
            self.send_header("Location", vers)
            self.send_header("Content-Length", "0")
            self._cors()
            self.end_headers()
        except (BrokenPipeError, ConnectionResetError):
            pass

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else PORT
    ThreadingHTTPServer((HOST, port), Gestionnaire).serve_forever()
