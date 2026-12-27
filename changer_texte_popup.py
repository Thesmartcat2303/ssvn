"""Đổi nội dung hộp thoại cảnh báo của trò chơi (mọi ngôn ngữ).

Nội dung nằm trong bảng bản địa hóa (TextAsset `*_locale`) của gói
`data.unity3d` nhúng trong `reborn-shared.data.br`. Tập lệnh này:
  1. lấy gói ra khỏi kho UnityWebData;
  2. sửa các khóa CLOUDSAVE_STATUS_ORIGIN_* của từng ngôn ngữ (UnityPy);
  3. nén lại gói (LZ4) và dựng lại kho chứa (cập nhật vị trí byte);
  4. cập nhật `reborn/config/shared-enhanced-local-*.json` (kích thước + sha256);
  5. tăng `?v=N` của `dataUrl` trong `index.html` (làm mới UnityCache).

Cách dùng — hai cách tùy chỉnh nội dung:

  A) sửa từ điển TEXTE bên dưới rồi chạy:
     python3 changer_texte_popup.py

  B) truyền bằng dòng lệnh (tiêu đề, dòng 1, dòng 2, [nút]):
     python3 changer_texte_popup.py "Tiêu đề" "Dòng 1\nDòng 2" "Ghi chú"
     python3 changer_texte_popup.py "Tiêu đề" "Dòng 1" "Ghi chú" "Nút bấm"

Trong nội dung, « \\n » là ký tự xuống dòng. Có thể chạy lại tập lệnh:
nó dùng tệp hiện có và áp dụng lại nội dung mới.
"""
import hashlib
import json
import re
import struct
import sys
import time

import UnityPy

BUILD = "telechargement/builds/shared/enhanced-local-20260907t045830z/Build"
DATA = BUILD + "/reborn-shared.data.br"
CONFIG = "telechargement/reborn/config/shared-enhanced-local-20260907t045830z.json"
INDEX = "telechargement/index.html"

# ←←← NỘI DUNG HỘP THOẠI MẶC ĐỊNH (áp dụng cho mọi ngôn ngữ) ↓↓↓
TEXTE = {
    "CLOUDSAVE_STATUS_ORIGIN_TITLE": "Bản sao trên máy",
    "CLOUDSAVE_STATUS_ORIGIN_INFO1": "Bạn đang chơi trên bản sao cục bộ —\nkhông cần kết nối mạng.",
    "CLOUDSAVE_STATUS_ORIGIN_INFO2": "Lượt chơi tại đây không được tính\ntrên speedrun.com.",
    # CLOUDSAVE_STATUS_ORIGIN_BUTTON: nút mở trang gốc;
    # bỏ dấu chú thích ở dòng dưới để đổi nhãn nút:
    # "CLOUDSAVE_STATUS_ORIGIN_BUTTON": "Tiếp tục",
}
# ↑↑↑


def textes_a_appliquer():
    """Ưu tiên đối số dòng lệnh: tiêu đề, info1, info2 [, nút]."""
    textes = dict(TEXTE)
    if len(sys.argv) >= 4:
        # Chuỗi « \n » gõ trong shell trở thành ký tự xuống dòng thật.
        args = [a.replace("\\n", "\n") for a in sys.argv[1:]]
        textes["CLOUDSAVE_STATUS_ORIGIN_TITLE"] = args[0]
        textes["CLOUDSAVE_STATUS_ORIGIN_INFO1"] = args[1]
        textes["CLOUDSAVE_STATUS_ORIGIN_INFO2"] = args[2]
        if len(args) >= 4:
            textes["CLOUDSAVE_STATUS_ORIGIN_BUTTON"] = args[3]
    return textes


def incrementer_version_data():
    """Làm mới UnityCache của trình duyệt: tăng ?v=N thành ?v=N+1 ở dataUrl."""
    h = open(INDEX, encoding="utf-8").read()
    m = re.search(r'reborn-shared\.data\.br\?v=(\d+)"', h)
    if m:
        h = h.replace(f'reborn-shared.data.br?v={m.group(1)}"',
                      f'reborn-shared.data.br?v={int(m.group(1)) + 1}"')
    else:  # Lần đầu: thêm tham số.
        h = h.replace('reborn-shared.data.br",', 'reborn-shared.data.br?v=1",')
    open(INDEX, "w", encoding="utf-8").write(h)
    print("index.html: đã làm mới bộ nhớ đệm dữ liệu")


def principal():
    textes = textes_a_appliquer()
    data = open(DATA, "rb").read()
    header_size = struct.unpack_from("<I", data, 16)[0]

    # Bảng tệp của kho chứa.
    i, entrees, contenus = 20, [], {}
    while i < header_size:
        off, sz, nl = struct.unpack_from("<III", data, i)
        i += 12
        nom = data[i:i + nl].decode()
        i += nl
        entrees.append([off, sz, nom])
        contenus[nom] = data[off:off + sz]

    # Sửa các bảng bản địa hóa trong gói.
    env = UnityPy.load(contenus["data.unity3d"])
    modifies = 0
    for obj in env.objects:
        if obj.type.name != "TextAsset":
            continue
        ta = obj.read()
        if not (ta.m_Name.endswith("_locale") and "CLOUDSAVE_STATUS_ORIGIN_TITLE" in (ta.m_Script or "")):
            continue
        table = json.loads(ta.m_Script)
        for cle, valeur in textes.items():
            if cle in table:
                table[cle] = valeur
        ta.m_Script = json.dumps(table, indent=2, ensure_ascii=True)
        ta.save()
        modifies += 1
    print(f"đã cập nhật {modifies} bảng bản địa hóa")

    t0 = time.time()
    nouveau_bundle = env.file.save(packer="lz4")
    print(f"đã nén lại gói: {len(nouveau_bundle)} byte ({time.time()-t0:.0f} giây)")

    contenus["data.unity3d"] = nouveau_bundle
    bout = bytearray(data[:header_size])
    pos, i = header_size, 20
    while i < header_size:
        nl = struct.unpack_from("<I", data, i + 8)[0]
        nom = data[i + 12:i + 12 + nl].decode()
        sz = len(contenus[nom])
        struct.pack_into("<I", bout, i, pos)
        struct.pack_into("<I", bout, i + 4, sz)
        i += 12 + nl
        pos += sz
    for off, sz, nom in entrees:
        bout += contenus[nom]
    open(DATA, "wb").write(bout)

    cfg = json.load(open(CONFIG, encoding="utf-8"))
    sha = hashlib.sha256(bout).hexdigest()
    cfg["dataUrlBytes"] = len(bout)
    cfg["dataUrlSha256"] = sha
    for part in cfg.get("dataParts", []):
        part["bytes"] = len(bout)
        part["sha256"] = sha
        part["compressedBytes"] = len(bout)
        part["compressedSha256"] = sha
    json.dump(cfg, open(CONFIG, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

    incrementer_version_data()
    print(f"hoàn tất: {len(bout)} byte — tải lại trang (Ctrl+F5) để xem hộp thoại")


if __name__ == "__main__":
    principal()
