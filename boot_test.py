"""Kiểm tra khởi động một bản đồ Reborn trên localhost bằng Playwright.

Cách dùng: python3 boot_test.py <slug> [variant] (mặc định variant=original)
Đầu ra: raw/boot_<slug>_<variant>.png và JSON trên stdout.

Đạt nếu có canvas Unity, không hiện màn lỗi "Startup stopped", và canvas
hiển thị nội dung khác một màn đen đồng nhất.
"""
import json
import os
import signal
import sys
import time

from playwright.sync_api import sync_playwright

SLUG = sys.argv[1] if len(sys.argv) > 1 else "atlanta"
VARIANT = sys.argv[2] if len(sys.argv) > 2 else "original"
URL = f"http://localhost:8907/{SLUG}/reborn/{VARIANT}"
DELAI_MAX = int(os.environ.get("DELAI_MAX", "120"))
PROFIL = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".profil_nav")

# Giới hạn thời gian chạy tối đa của tập lệnh (kể cả lúc ghi JSON).
signal.alarm(int(os.environ.get("DELAI_TOTAL", "300")))

resultat = {"slug": SLUG, "variant": VARIANT, "url": URL,
            "erreurs_console": [], "startup_stopped": False,
            "canvas": False, "canvas_pixels": 0, "boot_ok": False}

def journal(*a):
    print(*a, file=sys.stderr, flush=True)

# Hook khởi tạo thấy framework đặt __VOLTMAPS_REBORN_LAUNCH__; bọc activate()
# để quan sát biên nhận thật được trả cho công cụ.
HOOK_INIT = """
Object.defineProperty(window, '__VOLTMAPS_REBORN_LAUNCH__', {
  configurable: true,
  set: function (v) {
    try {
      var orig = v.activate.bind(v);
      v.activate = function (p) {
        return orig(p).then(function (r) {
          try { console.warn('[HOOK] biên nhận: ' + JSON.stringify(r).slice(0, 500)); } catch (e) {}
          return r;
        }, function (e) {
          try { console.warn('[HOOK] lỗi kích hoạt: ' + (e && (e.code || e.message))); } catch (x) {}
          throw e;
        });
      };
      window.__launch_brut = v;
    } catch (e) {}
    return v;
  },
  get: function () { return window.__launch_brut; }
});
"""

with sync_playwright() as p:
    # Hồ sơ trình duyệt cố định: Cache Storage (bản build dùng chung 191 MB và
    # nội dung bản đồ) được giữ giữa các lần kiểm tra, không phải tải lại.
    ctx = p.chromium.launch_persistent_context(
        PROFIL, viewport={"width": 1280, "height": 720},
        args=["--use-gl=angle", "--enable-webgl", "--ignore-certificate-errors"])
    ctx.add_init_script(HOOK_INIT)
    ctx.set_default_timeout(8000)
    page = ctx.new_page()

    def console(msg):
        t = msg.type
        if t in ("error", "warning"):
            texte = msg.text[:300]
            if "YO]" in texte:      # Mã theo dõi khởi động, không chặn chạy.
                return
            resultat["erreurs_console"].append(f"{t}: {texte}")
            journal("console:", texte[:160])
            if "Startup stopped" in texte or "authorization failed" in texte:
                resultat["startup_stopped"] = True

    page.on("console", console)

    t0 = time.time()
    try:
        page.goto(URL, wait_until="domcontentloaded", timeout=30000)
        journal("đã tải trang")
    except Exception as e:
        resultat["erreurs_console"].append(f"goto: {e}")

    try:
        page.wait_for_selector("canvas", timeout=60000)
        resultat["canvas"] = True
        journal("đã thấy canvas")
    except Exception:
        journal("không thấy canvas")

    # Đợi có giới hạn đến khi màn mở đầu biến mất hoặc thấy "Startup stopped".
    while time.time() - t0 < DELAI_MAX and not resultat["startup_stopped"]:
        time.sleep(5)
        try:
            fini = page.evaluate(
                "() => {const s=document.querySelector('.boot-splash');"
                "const c=document.getElementById('chargement');"
                "const f1 = !s || getComputedStyle(s).display==='none';"
                "const f2 = !c || c.classList.contains('parti');"
                "return f1 && f2;}")
            journal(f"t+{int(time.time()-t0)}s màn_mở_đầu_đã_xong={fini}")
            if fini and time.time() - t0 > 25:
                break
        except Exception:
            journal(f"t+{int(time.time()-t0)}s đánh giá chậm (trò chơi đang bận)")

    time.sleep(3)
    capture = f"raw/boot_{SLUG}_{VARIANT}.png"
    try:
        page.screenshot(path=capture, timeout=20000)
        journal("đã chụp ảnh màn hình")
    except Exception as e:
        journal(f"chụp ảnh màn hình thất bại: {e}")

    try:
        box = page.evaluate(
            "() => {const c=document.querySelector('canvas');"
            "if(!c) return null; const r=c.getBoundingClientRect();"
            "return {x:r.x,y:r.y,w:r.width,h:r.height};}")
        if box and box["w"] > 10:
            page.screenshot(path=capture.replace(".png", "_canvas.png"),
                            clip={"x": box["x"], "y": box["y"],
                                  "width": min(box["w"], 1279),
                                  "height": min(box["h"], 719)}, timeout=20000)
    except Exception as e:
        journal(f"chụp canvas thất bại: {e}")

    try:
        ctx.close()
    except Exception:
        pass

for suf in ("", "_canvas"):
    f = f"raw/boot_{SLUG}_{VARIANT}{suf}.png"
    if os.path.isfile(f):
        taille = os.path.getsize(f)
        resultat["canvas_pixels"] = max(resultat["canvas_pixels"], taille)
resultat["boot_ok"] = (resultat["canvas"] and not resultat["startup_stopped"]
                       and resultat["canvas_pixels"] > 40000)
print(json.dumps(resultat, indent=1, ensure_ascii=False))
