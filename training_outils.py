#!/usr/bin/env python3
"""Training — lấy bản đồ luyện tập từ repo GitHub của tác giả.

Repo: https://github.com/ybenyedder/Map-training- (các bản build tự chứa,
trang <carte>.html, Build/ và các loader 4399/UnityLoader/poki). Mỗi trang
<slug>.html trở thành /training/<slug>/ trong bản sao, gồm:
  - bản sao index.html (máy chủ phục vụ thư mục thay vì tệp .html);
  - bản sửa « loaderContainer » trong master-loader.js (biến chưa được khai
    báo trong repo, khiến mã lỗi trước khi trò chơi tải);
  - Build/ và các loader được sao chép nguyên trạng.

Cách dùng:
  python3 training_outils.py recuperer   # sao chép/cập nhật repo và đồng bộ
  python3 training_outils.py inventaire  # xem trạng thái cục bộ
"""
import os
import re
import shutil
import subprocess
import sys

RACINE = os.path.dirname(os.path.abspath(__file__))
DEPOT = "https://github.com/ybenyedder/Map-training-.git"
CLONE = os.path.join(RACINE, "cache", "Map-training")
DEST = os.path.join(RACINE, "telechargement", "training")


def _url_authentifiee():
    """Repo ở chế độ riêng tư; dùng lại PAT đã cấu hình trong remote của repo
    volt-maps cục bộ (PAT CHỈ nằm trong .git/config, không nằm trong mã này)."""
    try:
        cfg = subprocess.run(
            ["git", "-C", RACINE, "config", "remote.origin.url"],
            capture_output=True, text=True, check=True).stdout.strip()
        m = re.match(r"https://([^@]+)@github\.com/", cfg)
        if m:
            return DEPOT.replace("https://", "https://" + m.group(1) + "@")
    except Exception:
        pass
    return DEPOT


def _recuperer_depot():
    if os.path.isdir(os.path.join(CLONE, ".git")):
        subprocess.run(["git", "-C", CLONE, "fetch", "origin"], check=True)
        subprocess.run(["git", "-C", CLONE, "reset", "--hard", "origin/HEAD"],
                       check=True)
    else:
        os.makedirs(os.path.dirname(CLONE), exist_ok=True)
        subprocess.run(["git", "clone", "--depth", "1", _url_authentifiee(), CLONE], check=True)


def _pages():
    """Các trang <slug>.html trong repo (mỗi bản đồ luyện tập có một trang)."""
    if not os.path.isdir(CLONE):
        return []
    return sorted(f[:-5] for f in os.listdir(CLONE)
                  if f.endswith(".html") and not f.startswith("index"))


def _fix_loader_container(dossier):
    """master-loader.js tham chiếu `loaderContainer` nhưng không khai báo biến;
    gây ReferenceError khi tải và khiến trò chơi không khởi động."""
    p = os.path.join(dossier, "master-loader.js")
    if not os.path.isfile(p):
        return
    src = open(p).read()
    if "var loaderContainer = document.getElementById" in src:
        return
    # Giữ nguyên đoạn tiếng Anh bên dưới để khớp chính xác với tệp JS nguồn.
    avant = ("// Remove hidden loader subtree to reduce style/layout work "
             "after gameplay begins.\n"
             "    if (loaderContainer.parentNode) loaderContainer"
             ".parentNode.removeChild(loaderContainer);")
    apres = ("// Remove hidden loader subtree to reduce style/layout work "
             "after gameplay begins.\n"
             "    var loaderContainer = document.getElementById"
             "(\"loader-container\");\n"
             "    if (loaderContainer && loaderContainer.parentNode) "
             "loaderContainer.parentNode.removeChild(loaderContainer);")
    if avant in src:
        open(p, "w").write(src.replace(avant, apres))
        print(f"  đã sửa loaderContainer ({os.path.basename(dossier)})")
    else:
        print("  ⚠️ không tìm thấy mẫu loaderContainer trong master-loader.js")


def _sync_slug(slug):
    source = CLONE
    dossier = os.path.join(DEST, slug)
    os.makedirs(dossier, exist_ok=True)
    # Toàn bộ repo là nội dung bản đồ (bản build, loader và trang).
    for nom in os.listdir(source):
        if nom == ".git":
            continue
        src = os.path.join(source, nom)
        if os.path.isdir(src):
            dst = os.path.join(dossier, nom)
            if os.path.isdir(dst):
                shutil.rmtree(dst)
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, os.path.join(dossier, nom))
    # Trang của repo trở thành index.html (máy chủ phục vụ thư mục).
    shutil.copy2(os.path.join(dossier, slug + ".html"),
                 os.path.join(dossier, "index.html"))
    _fix_loader_container(dossier)
    print(f"  đã đồng bộ /training/{slug}/")


def recuperer():
    _recuperer_depot()
    pages = _pages()
    if not pages:
        print("repo không có trang <carte>.html nào")
        return
    for slug in pages:
        _sync_slug(slug)
    # Kiểm tra các bản đồ cục bộ không còn trong repo.
    if os.path.isdir(DEST):
        for nom in os.listdir(DEST):
            if nom not in pages:
                print(f"  ⚠️ /training/{nom}/ không còn trong repo "
                      f"(vẫn giữ trên máy)")


def inventaire():
    if not os.path.isdir(DEST):
        print("chưa có bản đồ luyện tập cục bộ")
        return
    for nom in sorted(os.listdir(DEST)):
        dossier = os.path.join(DEST, nom)
        if not os.path.isdir(dossier):
            continue
        total = 0
        manques = []
        for racine, _, fichiers in os.walk(dossier):
            for f in fichiers:
                total += os.path.getsize(os.path.join(racine, f))
        if not os.path.isfile(os.path.join(dossier, "index.html")):
            manques.append("index.html")
        etat = "ĐẦY ĐỦ" if not manques else "thiếu " + ", ".join(manques)
        print(f"/training/{nom}/: {etat} ({total // 1024 // 1024} MB)")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "inventaire"
    if cmd == "recuperer":
        recuperer()
    elif cmd == "inventaire":
        inventaire()
    else:
        print(__doc__)
