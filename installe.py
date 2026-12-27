#!/usr/bin/env python3
"""Cài đặt (hoặc sửa chữa) toàn bộ bản sao tavvkkj.xyz trên máy cục bộ.

Cách dùng:
  python3 installe.py                 # cài / kiểm tra / sửa (chạy lại vẫn an toàn)
  python3 installe.py --prechauffer   # thêm dữ liệu 96 bản đồ vào bộ nhớ đệm (~1–2 giờ có mạng)
  python3 installe.py --verifier-seul # chỉ kiểm tra, không thay đổi dữ liệu

Quy trình cài đặt:
  1. kiểm tra các thành phần cần có: python3, playwright và chromium;
  2. giải nén install/paquet.tar.gz vào telechargement/ (trang web, bản build
     và CÁC TỆP ĐÃ CHỈNH; các phần Vite có tên băm không còn ở máy chủ nguồn,
     nên tải lại sẽ gặp 404);
  3. tải hai tệp build lớn từ assets.tavvkkj.xyz (260 MB, có thể tải tiếp);
  4. tạo liên kết reborn-shared.framework.js -> .br (URL loader ưu tiên);
  5. khởi động serve_localhost.py (cổng 8907) nếu chưa chạy;
  6. tùy chọn nạp trước nội dung bản đồ vào cache/ (nếu không, tải khi cần);
  7. kiểm tra một bản đồ khởi động đầy đủ (atlanta).
"""
import argparse
import os
import shutil
import subprocess
import sys
import tarfile
import urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
PAQUET = os.path.join(ICI, "install", "paquet.tar.gz")
TELECH = os.path.join(ICI, "telechargement")
BUILD = os.path.join(TELECH, "builds", "shared", "enhanced-local-20260907t045830z", "Build")
PORT = 8907
TS = "enhanced-local-20260907t045830z"
AMONT = "https://assets.tavvkkj.xyz/builds/shared"
# Kích thước chính xác của tệp nguồn, dùng để kiểm tra sau khi tải.
GROS = {
    "reborn-shared.data.br": 200_764_273,
    "reborn-shared.wasm.br": 60_253_494,
}

def journal(*a):
    print(*a, flush=True)

def etape(n, titre):
    journal(f"\n=== {n}. {titre} ===")

def verifie_deps():
    manquants = []
    try:
        import playwright  # noqa: F401 — kiểm tra thư viện đã cài
    except ImportError:
        manquants.append("playwright (pip install playwright)")
    return manquants

def playwright_chromium_ok():
    try:
        import playwright
        dossier = os.path.join(os.path.expanduser("~"), ".cache", "ms-playwright")
        return os.path.isdir(dossier) and any(d.startswith("chromium") for d in os.listdir(dossier))
    except Exception:
        return False

def extrait_paquet():
    if not os.path.isfile(PAQUET):
        journal(f"LỖI: thiếu {PAQUET}")
        return False
    with tarfile.open(PAQUET) as t:
        try:
            t.extractall(ICI, filter="data")
        except TypeError:   # Python phiên bản dưới 3.12
            t.extractall(ICI)
    return True

def telecharge_gros():
    ok = True
    for nom, taille in GROS.items():
        dest = os.path.join(BUILD, nom)
        if os.path.isfile(dest) and os.path.getsize(dest) == taille:
            journal(f"  {nom}: đã có ({taille} byte)")
            continue
        url = f"{AMONT}/{TS}/Build/{nom}"
        journal(f"  đang tải {nom} ({taille} byte)…")
        try:
            # Tải tiếp bằng Range cho đến khi đủ kích thước.
            while not (os.path.isfile(dest) and os.path.getsize(dest) == taille):
                deja = os.path.getsize(dest) if os.path.isfile(dest) else 0
                req = urllib.request.Request(url, headers={"Range": f"bytes={deja}-",
                                                           "User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=120) as r, \
                        open(dest, "ab") as f:
                    shutil.copyfileobj(r, f, 1024 * 1024)
        except Exception as e:
            journal(f"  LỖI {nom}: {e} (chạy lại để tải tiếp)")
            ok = False
        else:
            journal(f"  {nom}: xong ({os.path.getsize(dest)} byte)")
    return ok

def symlink_framework():
    cible = os.path.join(BUILD, "reborn-shared.framework.js")
    source = "reborn-shared.framework.js.br"
    if os.path.islink(cible) or os.path.isfile(cible):
        journal("  liên kết framework.js: đã có")
        return True
    os.symlink(source, cible)
    journal("  đã tạo liên kết framework.js -> framework.js.br")
    return True

def port_en_ecoute():
    try:
        import socket
        with socket.create_connection(("127.0.0.1", PORT), timeout=2):
            return True
    except OSError:
        return False

def demarre_serveur():
    if port_en_ecoute():
        journal(f"  máy chủ: đang nghe ở cổng {PORT}")
        return True
    journal(f"  đang khởi động máy chủ (cổng {PORT}, chạy nền)…")
    subprocess.Popen(
        [sys.executable, os.path.join(ICI, "serve_localhost.py"), str(PORT)],
        cwd=ICI, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL, start_new_session=True)
    import time
    for _ in range(20):
        time.sleep(0.5)
        if port_en_ecoute():
            journal("  máy chủ: đã sẵn sàng")
            return True
    journal("  LỖI: máy chủ không khởi động được")
    return False

def boot_ok(slug="atlanta"):
    r = subprocess.run([sys.executable, os.path.join(ICI, "boot_test.py"), slug],
                       cwd=ICI, capture_output=True, text=True, timeout=300)
    sortie = r.stdout
    i = sortie.find("{")
    if i < 0:
        return False, sortie[-400:]
    import json
    try:
        d = json.loads(sortie[i:])
    except Exception:
        return False, sortie[-400:]
    return bool(d.get("boot_ok")), json.dumps({k: d[k] for k in
                                               ("boot_ok", "canvas", "canvas_pixels")
                                               if k in d})

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--prechauffer", action="store_true",
                   help="nạp trước 96 bản đồ vào bộ nhớ đệm (mất nhiều thời gian, cần mạng)")
    p.add_argument("--verifier-seul", action="store_true",
                   help="chỉ kiểm tra, không sửa dữ liệu")
    opts = p.parse_args()

    etape(1, "kiểm tra các thành phần cần có")
    manquants = verifie_deps()
    if manquants:
        journal("  còn thiếu:", "; ".join(manquants))
        if not opts.verifier_seul:
            return 1
    else:
        journal("  python3 + playwright : OK")
    if not playwright_chromium_ok():
        journal("  thiếu Chromium của Playwright -> playwright install chromium")
        if not opts.verifier_seul:
            subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"],
                           check=False)
    else:
        journal("  chromium (playwright) : OK")

    etape(2, "giải nén gói cục bộ (trang web + bản build + tệp đã chỉnh)")
    if opts.verifier_seul:
        journal("  (bỏ qua: --verifier-seul)")
    else:
        extrait_paquet()
        journal("  đã chuẩn bị telechargement/")

    etape(3, "tải tệp build lớn (260 MB, cần mạng, hỗ trợ tải tiếp)")
    if not telecharge_gros() and not opts.verifier_seul:
        return 1

    etape(4, "tạo liên kết framework.js")
    symlink_framework()

    etape(5, "khởi động máy chủ localhost")
    if not demarre_serveur():
        return 1

    if opts.prechauffer:
        etape(6, "nạp trước 96 bản đồ vào cache/")
        subprocess.run([sys.executable, os.path.join(ICI, "prechauffage.py")], cwd=ICI)
    else:
        journal("\n(chưa yêu cầu nạp trước — bản đồ sẽ được lưu khi mở lần đầu; "
                "hoặc chạy python3 installe.py --prechauffer)")

    etape(7, "kiểm tra khởi động một bản đồ")
    ok, detail = boot_ok()
    journal("  atlanta :", detail)
    if not ok:
        return 1
    journal("\nCÀI ĐẶT HOÀN TẤT — http://localhost:8907/<carte>/reborn/original")
    return 0

if __name__ == "__main__":
    sys.exit(main())
