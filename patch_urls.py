"""Tải mới/tải lại tệp JS và cấu hình từ nguồn, rồi đổi các nguồn tuyệt đối
thành nguồn cục bộ. Chạy lại khi thay đổi cổng.

Cách dùng: python3 patch_urls.py [port] (mặc định 8907)
"""
import os
import sys
import urllib.request

PORT = sys.argv[1] if len(sys.argv) > 1 else "8907"
LOCAL = f"http://localhost:{PORT}"
ASSETS = "telechargement/assets"
TS = "enhanced-local-20260907t045830z"

FICHIERS = {
    f"{ASSETS}/BjqKbfPm.js": "https://voltmaps.xyz/assets/BjqKbfPm.js",
    f"{ASSETS}/BtGkcfgb.js": "https://voltmaps.xyz/assets/BtGkcfgb.js",
    f"{ASSETS}/COrjv8-3.js": "https://voltmaps.xyz/assets/COrjv8-3.js",
    f"{ASSETS}/DgT0koWS.js": "https://voltmaps.xyz/assets/DgT0koWS.js",
    f"{ASSETS}/W4C2wK_u.js": "https://voltmaps.xyz/assets/W4C2wK_u.js",
    f"telechargement/reborn/config/shared-{TS}.json":
        f"https://voltmaps.xyz/reborn/config/shared-{TS}.json",
}

def obtenir(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

for dest, url in FICHIERS.items():
    try:
        brut = obtenir(url).decode("utf-8")
        # Đổi nguồn URL thành nguồn CỤC BỘ (new URL(x, base) vẫn hợp lệ).
        patche = brut.replace("https://assets.voltmaps.xyz", LOCAL)
        patche = patche.replace("https://voltmaps.xyz", LOCAL)
        # API Reborn đi qua proxy cục bộ (tránh lỗi CORS từ localhost).
        patche = patche.replace("https://reborn.voltmaps.xyz", LOCAL + "/reborn-api")
        # Chế độ "protected-streaming" chỉ dành cho máy chủ thật -> dùng đường chuẩn.
        patche = patche.replace('"same-origin-protected-streaming"', '"standard"')
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w", encoding="utf-8") as f:
            f.write(patche)
        n = brut.count("https://assets.voltmaps.xyz") + brut.count("https://voltmaps.xyz")
        print(f"đã chỉnh {dest} ({n} lần xuất hiện -> {LOCAL})")
    except Exception as e:
        print(f"THẤT BẠI {dest}: {e}")
