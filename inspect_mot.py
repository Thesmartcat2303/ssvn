"""Kiểm tra bản sửa « từ trong ngày » và phím Escape ở trình khởi chạy.

Cách dùng: python3 inspect_mot.py <slug>
1. Khởi động bản đồ (trình khởi chạy đổi RANDOMKZN → VOLTMAPS trong menu).
2. Đóng hộp thoại quyên góp, bắt đầu chơi và chụp hình đoàn tàu.
3. Ghi mọi dòng console có nhãn [launch].
"""
import json
import os
import sys
import time

from playwright.sync_api import sync_playwright

SLUG = sys.argv[1] if len(sys.argv) > 1 else "paris"
URL = f"http://localhost:8907/{SLUG}/reborn/enhanced"
DELAI_MAX = int(os.environ.get("DELAI_MAX", "360"))
PROFIL = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".profil_nav")

def journal(*a):
    print(*a, file=sys.stderr, flush=True)

with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(
        PROFIL, viewport={"width": 1280, "height": 720},
        args=["--use-gl=angle", "--enable-webgl", "--ignore-certificate-errors"])
    ctx.set_default_timeout(10000)
    page = ctx.new_page()

    lignes = []
    def console(msg):
        t = msg.text
        if "[launch]" in t or "mot du jour" in t:
            lignes.append(t[:200])
            journal("CONSOLE:", t[:200])
    page.on("console", console)

    t0 = time.time()
    page.goto(URL, wait_until="domcontentloaded", timeout=30000)
    journal(f"đã tải trang t+{int(time.time()-t0)}s")

    # Đợi kích hoạt xong (thanh đạt 100% và thêm vài giây).
    actif = False
    while time.time() - t0 < DELAI_MAX:
        time.sleep(10)
        try:
            etat = page.evaluate(
                "() => ({barre: (() => { const b = document.getElementById('barre');"
                " return b ? b.style.width : '?'; })(),"
                " invite: (() => { const i = document.getElementById('invite-demarrage');"
                " return i ? getComputedStyle(i).display : '?'; })() })")
            journal(f"t+{int(time.time()-t0)}s {etat}")
            if etat.get("barre") == "100%":
                if not actif:
                    actif = True
                    # Công cụ đã chạy: nhấp để menu bắt đầu được vẽ.
                    page.mouse.click(640, 400)
                # Hộp thoại quyên góp có thể chặn: thử nhấn ✕ rồi nhấp lại.
                if etat.get("invite") == "flex":
                    page.mouse.click(905, 205)   # Nút ✕ của hộp thoại.
                    time.sleep(1.5)
                    page.mouse.click(640, 400)   # Menu.
            if etat.get("invite") == "none":
                break
        except Exception as e:
            journal(f"t+{int(time.time()-t0)}s đánh giá chậm: {e}")

    time.sleep(5)
    page.screenshot(path=f"raw/mot_{SLUG}_menu.png", timeout=20000)
    journal(f"menu t+{int(time.time()-t0)}s, số dòng [launch]: {len(lignes)}")

    # Bắt đầu một lượt chơi và chụp hình các đoàn tàu.
    page.mouse.click(640, 500)
    time.sleep(2.5)
    page.mouse.click(640, 500)
    for n in range(4):
        time.sleep(6)
        page.screenshot(path=f"raw/mot_{SLUG}_run_{n}.png", timeout=20000)
        journal(f"đã chụp lượt chơi {n} t+{int(time.time()-t0)}s")

    print(json.dumps({"lignes_launch": lignes}, indent=1, ensure_ascii=False))
    try:
        ctx.close()
    except Exception:
        pass
