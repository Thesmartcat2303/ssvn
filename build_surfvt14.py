#!/usr/bin/env python3
"""Đóng gói giao diện Volt Maps cùng bản build SurfVT14 được cung cấp trên máy.

Ví dụ:
  python3 build_surfvt14.py /duong/dan/public --check
  python3 build_surfvt14.py /duong/dan/public --output ./voltmaps-surfvt14

Công cụ không tải nội dung từ mạng và không biên dịch lại Unity.
"""

import argparse
import json
import os
from pathlib import Path
import shutil
import tempfile

import serve_localhost


GOC = Path(__file__).resolve().parent
TEP_GIAO_DIEN = ("index.html", "langue.js", "maps.json")
THU_MUC_BUILD = ("maps", "maps-shared")


def kiem_tra(dia_chi):
    public = Path(dia_chi).expanduser().resolve()
    if not public.is_dir():
        raise ValueError("Không tìm thấy thư mục public: " + str(public))
    for ten in THU_MUC_BUILD:
        if not (public / ten).is_dir():
            raise ValueError("Thiếu thư mục " + ten + "/ trong " + str(public))

    with (GOC / "telechargement" / "maps.json").open(encoding="utf-8") as f:
        danh_muc = json.load(f)
    serve_localhost.SURFVT_PUBLIC = str(public)
    san_sang = [slug for slug, info in danh_muc.items()
                if serve_localhost._surfvt_san_sang(info["surfvt"])]
    return public, san_sang, list(danh_muc)


def dong_goi(public, dich):
    if dich.exists():
        raise ValueError("Thư mục đầu ra đã tồn tại, hãy chọn tên khác: " + str(dich))
    if os.path.commonpath((str(public), str(dich))) == str(public):
        raise ValueError("Thư mục đầu ra phải nằm ngoài thư mục public.")
    dich.parent.mkdir(parents=True, exist_ok=True)
    tam = Path(tempfile.mkdtemp(prefix=".surfvt-build-", dir=str(dich.parent)))
    try:
        site = tam / "telechargement"
        site.mkdir()
        for ten in TEP_GIAO_DIEN:
            shutil.copy2(GOC / "telechargement" / ten, site / ten)
        vi = GOC / "telechargement" / "vi"
        if vi.is_dir():
            shutil.copytree(vi, site / "vi")
        shutil.copy2(GOC / "serve_localhost.py", tam / "serve_localhost.py")
        shutil.copy2(GOC / "README.vi.md", tam / "README.vi.md")
        shutil.copytree(public, tam / "surfvt-public")
        (tam / "CHAY.txt").write_text(
            "Trong thư mục này, chạy:\n"
            "SURFVT_PUBLIC=\"$PWD/surfvt-public\" python3 serve_localhost.py 8907\n"
            "Sau đó mở http://localhost:8907/\n",
            encoding="utf-8")
        os.replace(tam, dich)
    except Exception:
        shutil.rmtree(tam, ignore_errors=True)
        raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("public", help="Đường dẫn tới thư mục public của bản build SurfVT14")
    p.add_argument("--check", action="store_true", help="Chỉ kiểm tra, không tạo bản đóng gói")
    p.add_argument("--output", help="Thư mục đầu ra mới (bắt buộc khi đóng gói)")
    args = p.parse_args()
    try:
        public, san_sang, danh_muc = kiem_tra(args.public)
        print("Đã tìm thấy %d/%d bản đồ có các tệp WebGL cốt lõi." %
              (len(san_sang), len(danh_muc)))
        if san_sang:
            print("Có tệp:", ", ".join(san_sang))
        if len(san_sang) != len(danh_muc):
            print("Thiếu tệp:", ", ".join(s for s in danh_muc if s not in san_sang))
        if not san_sang:
            raise ValueError("Chưa có bản đồ nào đủ tệp cốt lõi; không tạo gói chạy.")
        if not args.check:
            if not args.output:
                p.error("Cần --output khi đóng gói")
            dich = Path(args.output).expanduser().resolve()
            dong_goi(public, dich)
            print("Đã tạo:", dich)
            print("Xem CHAY.txt trong thư mục đầu ra để chạy cục bộ.")
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as e:
        p.exit(1, "Lỗi: %s\n" % e)


if __name__ == "__main__":
    main()
