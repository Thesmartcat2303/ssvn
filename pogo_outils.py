#!/usr/bin/env python3
"""Pogo — lấy bản đồ Pogo từ ashuni.lol cho bản sao Volt Maps.

Hai kiến trúc ở phía ashuni:
  * « reborn » : reborn.json cùng loader/framework/wasm/các phần dữ liệu
                 (Unity 2020+), khởi động bằng createUnityInstance
                 (trường hợp transylvania);
  * « classic »: bản build Unity 2018/2019 chạy bằng UnityLoader.2019.2.js
                 và manifest JSON (dataUrl/wasmCodeUrl/wasmFrameworkUrl tương
                 đối). BẢN BUILD chọn chế độ Pogo qua URL của trang
                 (?mode=pogo); cùng manifest dùng cho Training và Pogo.

Cách dùng:
  python3 pogo_outils.py telecharger [slug ...]   # tải các bản build
  python3 pogo_outils.py pages                    # tạo/tạo lại index.html
  python3 pogo_outils.py inventaire               # xem trạng thái build cục bộ
  python3 pogo_outils.py vignettes [slug ...]     # ảnh thu nhỏ ashuni
  python3 pogo_outils.py nospawn [slug ...]       # trọng số vật phẩm PogoStick -> 0
"""
import glob
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys

RACINE = os.path.dirname(os.path.abspath(__file__))
POGO = os.path.join(RACINE, "telechargement", "pogo")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36"

# Slug ashuni -> nguồn. `json` là URL manifest (classic); `reborn` là đường
# dẫn reborn.json và các tệp trong Build/<carte>-reborn/.
# `titre` là tên hiển thị trên trang chơi.
SOURCES = {
    "transylvania": {
        "type": "reborn", "titre": "Transylvania",
        "reborn_json": "https://ashuni.lol/transylvania/reborn.json",
        "build_dir": "https://builds.ashuni.lol/Build/transylvania-reborn",
        "fichiers": [
            "transylvania.loader.js", "transylvania.framework.js",
            "transylvania.wasm",
            "transylvania.data.part001", "transylvania.data.part002",
            "transylvania.data.part003", "transylvania.data.part004",
            "transylvania.data.part005",
        ],
    },
    "paris": {
        "type": "classic", "titre": "Paris",
        "json": "https://builds.ashuni.lol/Build/paris/paris.training.json",
        "titre_page": "Paris",
        # Biến thể loader « 4399 » mà framework của bản build cần:
        # "" (4399.js), ".z", ".sf" hoặc None (build thường, không có 4399).
        "loader_4399": "",
    },
    "moscow": {
        "type": "classic", "titre": "Moscow",
        "json": "https://builds.ashuni.lol/Build/moscow/moscow.alt.json?v=ashuni-moscow-fix-20260623f",
        "loader_4399": "",
        "extra": ["/pogo/unity/moscow-runtime-bridge.js"],
    },
    "bangkok": {
        "type": "classic", "titre": "Bangkok",
        "json": "https://builds.ashuni.lol/Build/bangkok/bangkok.alt.json?v=bangkok-domainlock-20260618-v6",
        "loader_4399": "",
    },
    "cairo": {
        "type": "classic", "titre": "Cairo",
        "json": "https://builds.ashuni.lol/Build/cairo/cairo.training.json",
        "loader_4399": "",
    },
    "hongkong": {
        "type": "classic", "titre": "Hong Kong",
        "json": "https://builds.ashuni.lol/Build/hongkong/hongkong.training.json",
        "loader_4399": "",
    },
    "rio": {
        "type": "classic", "titre": "Rio",
        "json": "https://builds.ashuni.lol/Build/rio/rio.training.json?v=ashuni-rio-json-20260611-relative",
        "loader_4399": "",
    },
    "tokyo": {
        "type": "classic", "titre": "Tokyo",
        "json": "https://builds.ashuni.lol/Build/tokyo/tokyo.training.json",
        "loader_4399": "",
    },
    "venice": {
        "type": "classic", "titre": "Venice",
        "json": "https://builds.ashuni.lol/Build/venice/venice.training.json",
        "loader_4399": "",
    },
    "newyork": {
        "type": "classic", "titre": "New York",
        "json": "https://builds.ashuni.lol/Build/newyork/newyork.training.json",
        "loader_4399": "",
    },
    "buenosaires": {
        "type": "classic", "titre": "Buenos Aires",
        "json": "https://builds.ashuni.lol/Build/4/4.json",
        "loader_4399": "",
    },
    "beijing": {
        "type": "classic", "titre": "Beijing",
        "json": "https://builds.ashuni.lol/Build/5/5.json",
        "loader_4399": "",
    },
    "london": {
        "type": "classic", "titre": "London",
        "json": "https://builds.ashuni.lol/Build/6/6.json",
        "loader_4399": "",
    },
    "iceland": {
        "type": "classic", "titre": "Iceland",
        "json": "https://builds.ashuni.lol/Build/7/7.json",
        "loader_4399": "",
    },
    "havana": {
        "type": "classic", "titre": "Havana",
        "json": "https://builds.ashuni.lol/Build/8/8.json",
        "loader_4399": "",
    },
    "neworleans": {
        "type": "classic", "titre": "New Orleans",
        "json": "https://builds.ashuni.lol/Build/9/9.json",
        "loader_4399": "",
    },
    "saintpetersburg": {
        "type": "classic", "titre": "Saint Petersburg",
        "json": "https://builds.ashuni.lol/Build/13/13.json",
        "loader_4399": "",
    },
    "winterholiday": {
        "type": "classic", "titre": "Winter Holiday",
        "json": "https://builds.ashuni.lol/Build/winterholiday/winterholiday.training.json",
        "loader_4399": "subwaySurf14.08",
    },
    "barcelona": {
        "type": "classic", "titre": "Barcelona",
        "json": "https://builds.ashuni.lol/Build/2/2.json",
        "loader_4399": "subwaySurf14.08",
    },
    "miami": {
        "type": "classic", "titre": "Miami",
        "json": "https://builds.ashuni.lol/Build/16/16.json",
        "loader_4399": None,
    },
    "mexico": {
        "type": "classic", "titre": "Mexico",
        "json": "https://builds.ashuni.lol/Build/3/3.json",
        "loader_4399": "subwaySurf14.08",
    },
    "berlin": {
        "type": "classic", "titre": "Berlin",
        "json": "https://builds.ashuni.lol/Build/14/14.json?v=ashuni-berlin-20260609-pogo",
        "loader_4399": ".sf",
    },
    "houston": {
        "type": "classic", "titre": "Houston",
        "json": "https://builds.ashuni.lol/Build/15/15.json",
        "loader_4399": ".sf",
    },
    "zurich": {
        "type": "classic", "titre": "Zurich",
        "json": "https://builds.ashuni.lol/Build/1/1.json",
        "loader_4399": ".z",
    },
    "sanfrancisco": {
        "type": "classic", "titre": "San Francisco",
        "json": "https://builds.ashuni.lol/Build/11/11.json",
        "loader_4399": ".z",
    },
    "monaco": {
        "type": "classic", "titre": "Monaco",
        "json": "https://builds.ashuni.lol/Build/12/12.json",
        "loader_4399": ".z",
    },
}

# Với các loader chia mô-đun, framework gọi my4399UnityModule;
# UnityLoader.2019.2.js đã chỉnh của ashuni dùng mô-đun này khi phát hiện
# bản build chia mô-đun. Có ba biến thể tùy bản đồ.
LOADERS_4399 = {
    "4399": "https://ashuni.lol/js/4399.js",
    "4399.z": "https://ashuni.lol/js/4399.z.js",
    "4399.sf": "https://ashuni.lol/js/4399.sf.js",
}

TEMPLATE_CLASSIC = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
<title>{titre} · Pogo — Volt Maps</title>
<link rel="icon" href="/favicon.webp?v=4">
<style>
  html, body {{ margin: 0; height: 100%; background: #05030a; overflow: hidden; }}
  #game {{ position: fixed; inset: 0; width: 100%; height: 100%; }}
  #game canvas {{ width: 100%; height: 100%; display: block; outline: 0; background: #05030a; }}
  #pogo-barre {{
    position: fixed; left: 50%; top: 50%; transform: translate(-50%, -50%);
    width: min(420px, 72vw); text-align: center; color: #9aa3b8;
    font: 13px/1.5 "Segoe UI", system-ui, sans-serif;
  }}
  #pogo-barre-vide {{
    height: 4px; margin-top: 10px; background: #1a2030; border-radius: 2px; overflow: hidden;
  }}
  #pogo-barre-plein {{ height: 100%; width: 0; background: #ffb020; transition: width .2s; }}
  #pogo-erreur {{
    position: fixed; inset: 0; display: none; place-items: center;
    background: rgba(5, 3, 10, .92); color: #edf0f7;
    font: 14px/1.6 "Segoe UI", system-ui, sans-serif; text-align: center; padding: 24px;
  }}
  #pogo-erreur.visible {{ display: grid; }}
</style>
</head>
<body>
<div id="game"></div>
<div id="pogo-barre">
  <span id="pogo-texte">Chargement de {titre} (pogo)… ≈ {taille_mo} Mo</span>
  <div id="pogo-barre-vide"><div id="pogo-barre-plein"></div></div>
</div>
<div id="pogo-erreur"><p id="pogo-erreur-msg"></p></div>
<script src="/langue.js?v=1"></script>
<script src="/pogo/commun.js?v=4"></script>
<script src="/pogo/sauvegarde.js?v=2"></script>
{script_4399}<script src="/pogo/unity/UnityLoader.2019.2.js?v=2"></script>
<script>
(function () {{
  var filet = null;
  function demarrer() {{
    filet = window.pogoFilet();
    window.pogoUI.message("Chargement de {titre} (pogo)… ≈ {taille_mo} Mo (première visite : 1 à 2 min, ensuite en cache)", 0);
    window.pogoPatchCompression(window.UnityLoader);
    window.unityGame = window.UnityLoader.instantiate("game", "{json_local}", {{
      onProgress: function (instance, progres) {{
        window.__pogoProgres = progres;
        window.pogoUI.message(
          progres < 1 ? "Chargement… " + Math.round(progres * 100) + "%"
                      : "Initialisation du moteur…",
          progres * 100);
        if (progres >= 0.95) clearTimeout(filet);
      }},
      Module: {{
        preRun: [function () {{
          try {{ window.pogoInjecterSauvegarde(
            (window.unityGame && window.unityGame.Module) || null); }} catch (e) {{}}
        }}],
        onRuntimeInitialized: function () {{
          var barre = document.getElementById("pogo-barre");
          if (barre) barre.style.display = "none";
        }}
      }}
    }});
  }}
  window.pogoChargerSauvegarde().then(demarrer, demarrer);
}})();
</script>
</body>
</html>
"""

TEMPLATE_REBORN = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
<title>{titre} · Pogo — Volt Maps</title>
<link rel="icon" href="/favicon.webp?v=4">
<style>
  html, body {{ margin: 0; height: 100%; background: #05030a; overflow: hidden; }}
  #unity-container {{ position: fixed; inset: 0; background: #05030a; }}
  #unity-canvas {{ display: block; width: 100%; height: 100%; outline: 0; background: #05030a; }}
  #pogo-barre {{
    position: fixed; left: 50%; top: 50%; transform: translate(-50%, -50%);
    width: min(420px, 72vw); text-align: center; color: #9aa3b8;
    font: 13px/1.5 "Segoe UI", system-ui, sans-serif;
  }}
  #pogo-barre-vide {{
    height: 4px; margin-top: 10px; background: #1a2030; border-radius: 2px; overflow: hidden;
  }}
  #pogo-barre-plein {{ height: 100%; width: 0; background: #ffb020; transition: width .2s; }}
  #pogo-erreur {{
    position: fixed; inset: 0; display: none; place-items: center;
    background: rgba(5, 3, 10, .92); color: #edf0f7;
    font: 14px/1.6 "Segoe UI", system-ui, sans-serif; text-align: center; padding: 24px;
  }}
  #pogo-erreur.visible {{ display: grid; }}
</style>
</head>
<body>
<div id="unity-container">
  <canvas id="unity-canvas" tabindex="-1"></canvas>
  <div id="pogo-barre">
    <span id="pogo-texte">Chargement de {titre} (pogo)… ≈ {taille_mo} Mo</span>
    <div id="pogo-barre-vide"><div id="pogo-barre-plein"></div></div>
  </div>
  <div id="pogo-erreur"><p id="pogo-erreur-msg"></p></div>
</div>
<script src="/langue.js?v=1"></script>
<script src="/pogo/commun.js?v=4"></script>
<script>
(function () {{
  var manifest = null;

  function fichier(nom) {{
    var base = "/pogo/{slug}/Build/";
    var propre = String(nom || "").replace(/^Build\\//, "").split("?")[0];
    return base + propre;
  }}

  function fusionnerParties(urls) {{
    var suite = Promise.resolve([]);
    return urls.reduce(function (chaine, url, ix) {{
      return chaine.then(function (tampons) {{
        window.pogoUI.message("Téléchargement du contenu " + (ix + 1) + "/" +
          urls.length + "…", (ix / urls.length) * 25);
        return fetch(url).then(function (rep) {{
          if (!rep.ok) throw new Error("HTTP " + rep.status + " — " + url);
          return rep.arrayBuffer();
        }}).then(function (tampon) {{
          tampons.push(tampon);
          return tampons;
        }});
      }});
    }}, suite).then(function (tampons) {{
      window.pogoUI.message("Fusion du contenu…", 28);
      var total = 0;
      tampons.forEach(function (t) {{ total += t.byteLength; }});
      var fusion = new Uint8Array(total);
      var decalage = 0;
      tampons.forEach(function (t) {{
        fusion.set(new Uint8Array(t), decalage);
        decalage += t.byteLength;
      }});
      return URL.createObjectURL(new Blob([fusion],
        {{ type: "application/octet-stream" }}));
    }});
  }}

  fetch("/pogo/{slug}/reborn.json", {{ cache: "no-store" }})
    .then(function (rep) {{
      if (!rep.ok) throw new Error("reborn.json HTTP " + rep.status);
      return rep.json();
    }})
    .then(function (m) {{
      manifest = m;
      var version = encodeURIComponent(m.assetVersion || m.buildVersion || "reborn");
      var dataUrls = (m.dataParts || []).map(function (n) {{
        return fichier(n) + "?v=tagbot1";
      }});
      return fusionnerParties(dataUrls).then(function (dataBlobUrl) {{
        window.pogoUI.message("Démarrage du moteur…", 30);
        return new Promise(function (resoudre, rejeter) {{
          var script = document.createElement("script");
          script.src = fichier(m.loaderUrl);
          script.onload = function () {{ resoudre(dataBlobUrl); }};
          script.onerror = function () {{ rejeter(new Error("loader introuvable")); }};
          document.body.appendChild(script);
        }}).then(function (dataBlobUrl) {{
          var canvas = document.getElementById("unity-canvas");
          var filet = window.pogoFilet();
          return window.createUnityInstance(canvas, {{
            dataUrl: dataBlobUrl,
            frameworkUrl: fichier(m.frameworkUrl) + "?v=" + version,
            codeUrl: fichier(m.codeUrl) + "?v=" + version,
            streamingAssetsUrl: "/pogo/{slug}/" +
              String(m.streamingAssetsUrl || "StreamingAssets").replace(/^\\//, ""),
            companyName: m.companyName || "Kiloo Games",
            productName: m.productName || "Subway Surf",
            productVersion: m.productVersion || "1.105.0",
            autoSyncPersistentDataPath: false,
            cacheControl: function () {{ return "no-store"; }},
            devicePixelRatio: 1,
            matchWebGLToCanvasSize: true,
            webglContextAttributes: {{
              preserveDrawingBuffer: false, antialias: false, alpha: false,
              powerPreference: "high-performance", desynchronized: true
            }}
          }}, function (progres) {{
            window.__pogoProgres = progres;
            var pct = 30 + progres * 70;
            window.pogoUI.message(
              "Chargement… " + Math.round(pct) + "%", pct);
            if (progres >= 0.98) {{
              clearTimeout(filet);
              var barre = document.getElementById("pogo-barre");
              if (barre) barre.style.display = "none";
            }}
          }});
        }});
      }});
    }})
    .then(function (instance) {{
      window.unityInstance = instance;
      var barre = document.getElementById("pogo-barre");
      if (barre) barre.style.display = "none";
    }})
    .catch(function (err) {{
      window.pogoUI.erreur(String(err && err.message || err).slice(0, 300));
    }});
}})();
</script>
</body>
</html>
"""


def curl(url, destination):
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    r = subprocess.run(["curl", "-sL", "--fail", "-A", UA, url, "-o", destination])
    if r.returncode != 0:
        print(f"  !! tải thất bại: {url}")
        return False
    taille = os.path.getsize(destination)
    print(f"  đã tải ({taille // 1024 // 1024} MB) {os.path.basename(destination)}")
    return True


def telecharger(slugs):
    for slug in slugs:
        source = SOURCES.get(slug)
        if not source:
            print(f"không nhận ra bản đồ: {slug}")
            continue
        dossier = os.path.join(POGO, slug)
        print(f"— {slug} ({source['type']})")
        if source["type"] == "classic":
            manifest_path = os.path.join(dossier, "build.json")
            if not (os.path.isfile(manifest_path) and os.path.getsize(manifest_path) > 100):
                if not curl(source["json"], manifest_path):
                    continue
            manifest = json.load(open(manifest_path, encoding="utf-8-sig"))
            cles = ["dataUrl", "wasmCodeUrl", "wasmFrameworkUrl"]
            for cle in cles:
                if cle not in manifest:
                    continue
                nom = manifest[cle].split("?")[0]
                cible = os.path.join(dossier, nom)
                if os.path.isfile(cible) and os.path.getsize(cible) > 0:
                    print(f"  đã có: {nom}")
                    continue
                base = source["json"].rsplit("/", 1)[0]
                curl(f"{base}/{nom}", cible)
        else:
            rj = os.path.join(dossier, "reborn.json")
            if not (os.path.isfile(rj) and os.path.getsize(rj) > 100):
                curl(source["reborn_json"], rj)
            for nom in source["fichiers"]:
                cible = os.path.join(dossier, "Build", nom)
                if os.path.isfile(cible) and os.path.getsize(cible) > 0:
                    print(f"  đã có: {nom}")
                    continue
                curl(f"{source['build_dir']}/{nom}", cible)


# Đổi nhãn « Ashuni » thành « join .gg/tagbot » với ĐÚNG cùng số byte
# (tệp dữ liệu dùng vị trí byte tuyệt đối: không được tăng/giảm độ dài).
# Với giá trị JSON quá ngắn, dùng thêm \r\n và khoảng trắng thụt dòng của
# trường tiếp theo; JSON vẫn hợp lệ.
BRANDING = [
    # Vị trí JSON 19 ký tự (cairo, hongkong, paris): thêm đệm bên trong.
    (b'"Ashuni             "', b'"join .gg/tagbot    "'),
    # transylvania (bảng chuỗi .NET ngoài JSON, 19 ký tự).
    (b'PremultipliedPreserveSigAshuni             Pressed',
     b'PremultipliedPreserveSigjoin .gg/tagbot    Pressed'),
    # Vị trí JSON 12 ký tự (newyork, tokyo, venice, winterholiday): dùng
    # \r\n và 2 dấu cách (4 byte), trả lại 1 dấu cách -> thêm 3 byte cho giá
    # trị: 12 + 3 = 15 = len("join .gg/tagbot").
    (b'"Ashuni      ",\r\n  "', b'"join .gg/tagbot", "'),
    (b'"By Ashuni   ",\r\n  "', b'"join .gg/tagbot", "'),
    # Mục trong vùng nhớ nhị phân có tiền tố độ dài (không hiển thị hoặc phụ).
    (b'\x0b\x00\x00\x00Ashuni     \x00', b'\x0b\x00\x00\x00.gg/tagbot \x00'),
    (b'\x0a\x00\x00\x00Ashuni    \x00', b'\x0a\x00\x00\x00.gg/tagbot\x00'),
    (b'VersionByAshuni ', b'VersionBytagbot '),
    # Bảng bản địa hóa đã NÉN trong các bản build brotli (barcelona, beijing,
    # buenosaires, havana, houston, iceland, london, mexico, miami, monaco,
    # neworleans, saintpetersburg, sanfrancisco, zurich): giá trị « Ashuni »
    # (FRONT_UI_TAPTEE được ashuni dùng lại) có dấu cách cuối, dài 7 byte.
    # Phải giữ nguyên độ dài; thay bằng « tagbot ».
    (b'Ashuni ', b'tagbot '),
]
VERSION_BRANDING = "tagbot2-20261002"


def branding():
    """Đổi « Ashuni » thành « join .gg/tagbot » trong mọi bản build (giữ
    nguyên số byte) và tăng ?v= của manifest để làm mới bộ nhớ đệm.
    Tệp dữ liệu brotli/gzip được giải nén, chỉnh, rồi nén lại (mẫu nằm trong
    dữ liệu đã giải nén, không nằm trong luồng dữ liệu nén)."""
    import glob as _glob
    fichiers = (sorted(_glob.glob(os.path.join(POGO, '*', '*.data.unityweb')))
                + [os.path.join(POGO, 'transylvania', 'Build',
                                'transylvania.data.part005')])
    modifies = set()
    for chemin in fichiers:
        if not os.path.isfile(chemin):
            continue
        slug = os.path.basename(os.path.dirname(chemin))
        with open(chemin, 'rb') as fh:
            brut = fh.read()
        try:
            data, compresse = _decompresser_unityweb(brut)
        except Exception:
            # Đoạn dữ liệu thô (phần dữ liệu transylvania...): sửa byte trực tiếp.
            data, compresse = brut, False
        original = data
        remplacements = 0
        for avant, apres in BRANDING:
            n = data.count(avant)
            if n:
                data = data.replace(avant, apres)
                remplacements += n
        if data != original:
            with open(chemin, 'wb') as fh:
                if compresse:
                    import brotli
                    fh.write(brotli.compress(data, quality=9))
                else:
                    fh.write(data)
            modifies.add(slug)
        reste = data.count(b'Ashuni')
        print(f"{os.path.relpath(chemin, POGO)}: đã thay {remplacements} chỗ"
              + (f" (còn {reste} chỗ 'Ashuni')" if reste else ""))
    # CHỈ tăng ?v= của dataUrl ở bản build đã chỉnh (dữ liệu được phục vụ
    # dưới dạng immutable; không tăng thì trình duyệt vẫn dùng bản cũ).
    for slug in sorted(modifies):
        if slug == 'transylvania':
            _bump_index_reborn_version('transylvania', VERSION_BRANDING)
            continue
        chemin = os.path.join(POGO, slug, 'build.json')
        if not os.path.isfile(chemin):
            continue
        with open(chemin, encoding='utf-8-sig') as fh:
            m = json.load(fh)
        url = m.get('dataUrl', '')
        if not url:
            continue
        nouveau = url.split('?')[0] + '?v=' + VERSION_BRANDING
        if nouveau != url:
            m['dataUrl'] = nouveau
            with open(chemin, 'w', encoding='utf-8') as fh:
                json.dump(m, fh, indent=2)
            print(f"{slug}/build.json: dataUrl -> ?v={VERSION_BRANDING}")


# ——— Tắt « Pogo trên đường ray »: không xuất hiện vật phẩm PogoStick ———
# Có hai cơ chế tạo vật phẩm:
#   1. PickupManager chọn theo trọng số (MonoBehaviour đã tuần tự hóa, mảng
#      `_pickupData`: 12 mục, mỗi mục 40 byte, trọng số float ở byte 36;
#      PickupType.PogoStick = 2048);
#   2. Các **PickupSpawnPoint bắt buộc** trong đoạn đường ray
#      (`*_pogostick_*`): MonoBehaviour « PickupSpawnPoint » có
#      __forceSpawnPickupType = 2048 (71 điểm ở paris). Chúng bỏ qua bước
#      chọn theo trọng số và tạo gậy đỏ ngay trên ray.
# Cách tắt: đặt trọng số mục 2048 về 0 và m_Enabled = 0 cho từng
# PickupSpawnPoint bắt buộc (Unity KHÔNG gọi Awake của thành phần đã tắt,
# nên nó không đăng ký với PickupManager và vị trí đó để trống).
# Phím P (StartPogostick) và phím Cách trực tiếp (transylvania) hoạt động
# độc lập và vẫn dùng được.
VERSION_NOSPAWN = "nospawn2-20260921"
TYPE_POGO = 2048


def _lire_entrees_webdata(d):
    """Tách gói UnityWebData1.0 thành [(đường dẫn, nội dung)]."""
    assert d[:15] == b"UnityWebData1.0", d[:15]
    hdr = struct.unpack_from("<I", d, 16)[0]
    off = 20
    entrees = []
    while off < hdr:
        o, s, pl = struct.unpack_from("<III", d, off)
        off += 12
        chemin = d[off:off + pl].decode()
        off += pl
        entrees.append((chemin, d[o:o + s]))
    return entrees


def _ecrire_entrees_webdata(entrees):
    """Ghép lại gói UnityWebData1.0 (16 byte định danh, KHÔNG PHẢI 17)."""
    taille = 20 + sum(12 + len(c.encode()) for c, _ in entrees)
    buf = io.BytesIO()
    buf.write(b"UnityWebData1.0\x00")
    buf.write(struct.pack("<I", taille))
    cur = taille
    for chemin, contenu in entrees:
        cb = chemin.encode()
        buf.write(struct.pack("<III", cur, len(contenu), len(cb)))
        buf.write(cb)
        cur += len(contenu)
    for chemin, contenu in entrees:
        buf.write(contenu)
    return buf.getvalue()


def _patcher_bundle_pogo(blob):
    """Dùng UnityPy mở data.unity3d:
    - đặt trọng số PogoStick của PickupManager về 0;
    - đặt m_Enabled = 0 cho mọi PickupSpawnPoint ép tạo PogoStick.
    Trả về (dữ liệu mới, trọng số cũ, đã sửa, số điểm đã tắt)."""
    import UnityPy
    env = UnityPy.load(blob)
    scripts = {}
    for obj in env.objects:
        if obj.type.name == "MonoScript":
            try:
                scripts[obj.path_id] = obj.read().m_ClassName
            except Exception:
                pass
    cibles = {pid for pid, n in scripts.items() if n == "PickupManager"}
    points = {pid for pid, n in scripts.items() if n == "PickupSpawnPoint"}
    if not cibles:
        return blob, None, False, 0
    modifie = False
    poids_avant = None
    points_desactives = 0
    for obj in env.objects:
        if obj.type.name != "MonoBehaviour":
            continue
        brut = obj.get_raw_data()
        if len(brut) < 32:
            continue
        _, pid = struct.unpack_from("<iq", brut, 16)
        if pid in cibles:
            # Header chung (28) + m_Name + 2 bool + PPtr prefab + float.
            p = 28
            n = struct.unpack_from("<i", brut, p)[0]
            p = ((p + 4 + n) + 3) & ~3
            p += 8 + 12 + 4
            cnt = struct.unpack_from("<i", brut, p)[0]
            p += 4
            if not (0 < cnt < 64):
                continue
            for i in range(cnt):
                base = p
                p += 40
                if struct.unpack_from("<i", brut, base)[0] != TYPE_POGO:
                    continue
                poids = struct.unpack_from("<f", brut, base + 36)[0]
                if poids_avant is None:
                    poids_avant = poids
                if poids == 0.0:
                    continue
                brut = bytearray(brut)
                struct.pack_into("<f", brut, base + 36, 0.0)
                brut = bytes(brut)
                obj.set_raw_data(brut)
                modifie = True
        elif pid in points:
            # Header (28) + m_Name + PPtr cha + chế độ + giá trị bắt buộc.
            if len(brut) < 60:
                continue
            p = 28
            n = struct.unpack_from("<i", brut, p)[0]
            p = ((p + 4 + n) + 3) & ~3
            force = struct.unpack_from("<i", brut, p + 16)[0]
            if force != TYPE_POGO or brut[12] == 0:
                continue
            brut = bytearray(brut)
            brut[12] = 0
            brut = bytes(brut)
            obj.set_raw_data(brut)
            points_desactives += 1
            modifie = True
    if not modifie:
        return blob, poids_avant, False, points_desactives
    env.file.mark_changed()
    return env.file.save(packer="lz4"), poids_avant, True, points_desactives


def _decompresser_unityweb(d):
    """Trả về (gói đã giải nén, trước đó có nén không). Một số bản build
    ashuni dùng brotli (không có byte định danh; thử brotli rồi đến gzip)."""
    if d[:8] == b"UnityWeb":
        return d, False
    import gzip
    try:
        d2 = gzip.decompress(d)
        if d2[:8] == b"UnityWeb":
            return d2, True
    except Exception:
        pass
    import brotli
    d2 = brotli.decompress(d)
    if d2[:8] != b"UnityWeb":
        raise ValueError("không nhận ra gói sau khi giải nén")
    return d2, True


def _nospawn_classic(slug):
    dossier = os.path.join(POGO, slug)
    manifest = os.path.join(dossier, "build.json")
    if not os.path.isfile(manifest):
        print(f"{slug}: thiếu build.json, bỏ qua")
        return
    with open(manifest, encoding="utf-8-sig") as fh:
        m = json.load(fh)
    chemin = os.path.join(dossier, m.get("dataUrl", "").split("?")[0])
    if not os.path.isfile(chemin):
        print(f"{slug}: thiếu tệp dữ liệu ({chemin})")
        return
    with open(chemin, "rb") as fh:
        d = fh.read()
    d, compresse = _decompresser_unityweb(d)
    entrees = _lire_entrees_webdata(d)
    sortie = []
    touche = False
    points_total = 0
    for chemin_entree, contenu in entrees:
        if chemin_entree.endswith("data.unity3d"):
            nouveau, poids, modifie, pts = _patcher_bundle_pogo(contenu)
            points_total += pts
            if poids is None:
                print(f"{slug}: KHÔNG có PickupManager, bỏ qua")
                return
            if modifie:
                sortie.append((chemin_entree, nouveau))
                touche = True
            else:
                sortie.append((chemin_entree, contenu))
        else:
            sortie.append((chemin_entree, contenu))
    if touche:
        if not os.path.exists(chemin + ".bak-original"):
            shutil.copy2(chemin, chemin + ".bak-original")
        with open(chemin, "wb") as fh:
            archive = _ecrire_entrees_webdata(sortie)
            if compresse:
                import brotli
                fh.write(brotli.compress(archive, quality=9))
            else:
                fh.write(archive)
        url = m["dataUrl"]
        m["dataUrl"] = url.split("?")[0] + f"?v={VERSION_NOSPAWN}"
        with open(manifest, "w", encoding="utf-8") as fh:
            json.dump(m, fh, indent=2)
        print(f"{slug}: trọng số Pogo -> 0, tắt {points_total} điểm tạo Pogo, dataUrl -> ?v={VERSION_NOSPAWN}")
    else:
        print(f"{slug}: trọng số đã là 0 (không cần sửa)")


def _nospawn_reborn(slug):
    dossier = os.path.join(POGO, slug)
    parties = sorted(p for p in glob.glob(os.path.join(dossier, "Build", "*.data.part*"))
                     if not p.endswith(".bak-original"))
    if not parties:
        print(f"{slug}: thiếu các phần dữ liệu, bỏ qua")
        return
    blob = b"".join(open(p, "rb").read() for p in parties)
    entrees = _lire_entrees_webdata(blob)
    del blob
    sortie = []
    touche = False
    points_total = 0
    for chemin_entree, contenu in entrees:
        if chemin_entree.endswith("data.unity3d"):
            nouveau, poids, modifie, pts = _patcher_bundle_pogo(contenu)
            points_total += pts
            if poids is None:
                print(f"{slug}: KHÔNG có PickupManager, bỏ qua")
                return
            if modifie:
                sortie.append((chemin_entree, nouveau))
                touche = True
            else:
                sortie.append((chemin_entree, contenu))
        else:
            sortie.append((chemin_entree, contenu))
    if not touche:
        _bump_index_reborn(slug)
        print(f"{slug}: trọng số đã là 0 (không cần sửa)")
        return
    # Chỉ sao lưu các phần gốc MỘT LẦN, sau đó chia lại dữ liệu.
    for p in parties:
        if not os.path.exists(p + ".bak-original"):
            shutil.copy2(p, p + ".bak-original")
    nouveau_blob = _ecrire_entrees_webdata(sortie)
    taille_partie = os.path.getsize(parties[0]) if len(parties) > 1 else 0
    if taille_partie == 0:
        taille_partie = 26214400
    for i, p in enumerate(parties):
        morceau = nouveau_blob[i * taille_partie:(i + 1) * taille_partie]
        with open(p, "wb") as fh:
            fh.write(morceau)
    _bump_index_reborn(slug)
    print(f"{slug}: trọng số Pogo -> 0, tắt {points_total} điểm tạo, chia lại dữ liệu, ?v -> {VERSION_NOSPAWN}")


def _bump_index_reborn_version(slug, version):
    """Tăng ?v= của các phần dữ liệu trong index.html (tệp dùng no-cache,
    phần còn lại immutable 30 ngày). URL được ghép từ hai phần
    (« fichier(n) + "?v=..." »), nên phải đổi cả chuỗi truy vấn riêng."""
    dossier = os.path.join(POGO, slug)
    index = os.path.join(dossier, "index.html")
    with open(index, encoding="utf-8") as fh:
        html = fh.read()
    html2 = re.sub(r'\.data\.part001\?v=[^"\']+', f'.data.part001?v={version}', html)
    html2 = re.sub(r'fichier\(n\) \+ "\?v=[^"\']+"', f'fichier(n) + "?v={version}"', html2)
    if html2 != html:
        with open(index, "w", encoding="utf-8") as fh:
            fh.write(html2)


def _bump_index_reborn(slug):
    _bump_index_reborn_version(slug, VERSION_NOSPAWN)


def nospawn(slugs=None):
    """Đặt trọng số PogoStick về 0 trong mọi bản build (Pogo không còn
    xuất hiện trên ray; phím Pogo và phím dùng trực tiếp vẫn hoạt động)."""
    for slug, source in SOURCES.items():
        if slugs and slug not in slugs:
            continue
        if source["type"] == "classic":
            _nospawn_classic(slug)
        else:
            _nospawn_reborn(slug)


def taille_carte_mo(slug, source):
    """Tổng dung lượng các tệp build của bản đồ, làm tròn theo MB."""
    dossier = os.path.join(POGO, slug)
    total = 0
    if source["type"] == "classic":
        manifest = os.path.join(dossier, "build.json")
        if os.path.isfile(manifest):
            m = json.load(open(manifest, encoding="utf-8-sig"))
            for cle in ("dataUrl", "wasmCodeUrl", "wasmFrameworkUrl"):
                if cle in m:
                    p = os.path.normpath(os.path.join(dossier, m[cle].split("?")[0]))
                    if os.path.isfile(p):
                        total += os.path.getsize(p)
    else:
        for nom in source["fichiers"]:
            p = os.path.join(dossier, "Build", nom)
            if os.path.isfile(p):
                total += os.path.getsize(p)
    return max(1, round(total / 1024 / 1024))


def pages(slugs=None):
    for slug, source in SOURCES.items():
        if slugs and slug not in slugs:
            continue
        dossier = os.path.join(POGO, slug)
        taille_mo = taille_carte_mo(slug, source)
        if source["type"] == "classic":
            nom4399 = source.get("loader_4399")
            if nom4399 is None:
                script_4399 = ""
            elif nom4399 in ("", ".z", ".sf"):
                script_4399 = ('<script src="/pogo/unity/4399' + nom4399
                               + '.js"></script>\n')
            else:   # Ví dụ "subwaySurf14.08".
                script_4399 = ('<script src="/pogo/unity/' + nom4399
                               + '.js"></script>\n')
            extras = "".join('<script src="' + s + '"></script>\n'
                             for s in source.get("extra", []))
            gabarit = TEMPLATE_CLASSIC.format(
                titre=source.get("titre_page", source.get("titre", slug)),
                slug=slug, json_local=f"/pogo/{slug}/build.json",
                script_4399=script_4399 + extras, taille_mo=taille_mo)
        else:
            gabarit = TEMPLATE_REBORN.format(titre=source.get("titre", slug),
                slug=slug, taille_mo=taille_mo)
        with open(os.path.join(dossier, "index.html"), "w", encoding="utf-8") as f:
            f.write(gabarit)
        print(f"đã tạo trang: /pogo/{slug}/")


def inventaire():
    for slug, source in SOURCES.items():
        dossier = os.path.join(POGO, slug)
        if not os.path.isdir(dossier):
            print(f"{slug}: CHƯA CÓ")
            continue
        total = 0
        manques = []
        attendus = (["build.json"] if source["type"] == "classic"
                    else ["reborn.json"] + ["Build/" + n for n in source["fichiers"]])
        for nom in attendus:
            p = os.path.join(dossier, nom)
            if os.path.isfile(p) and os.path.getsize(p) > 0:
                total += os.path.getsize(p)
            else:
                manques.append(nom)
        etat = "ĐẦY ĐỦ" if not manques else "thiếu " + ", ".join(manques)
        print(f"{slug}: {etat} ({total // 1024 // 1024} MB)")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "inventaire"
    args = sys.argv[2:]
    if cmd == "telecharger":
        telecharger(args or list(SOURCES))
    elif cmd == "branding":
        branding()
    elif cmd == "nospawn":
        nospawn(args or None)
    elif cmd == "pages":
        pages(args or None)
    elif cmd == "vignettes":
        pass
    else:
        inventaire()
