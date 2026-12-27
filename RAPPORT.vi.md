# Báo cáo cuối cùng — chạy voltmaps.xyz trên máy cục bộ (Subway Surfers WebGL)

[Bản gốc](RAPPORT.md)

Ngày: 11/09/2026 · Môi trường: localhost:8907 (`serve_localhost.py`), Chromium 1280×720 (`--use-gl=angle`), hồ sơ `.profil_nav`, bộ nhớ đệm đã được nạp trước (bản build và nội dung của 96 bản đồ đã được tải xuống đĩa).

## Tổng quan phạm vi hỗ trợ

| Hạng mục | Kết quả |
|---|---|
| Slug trong danh sách của trang | **96** |
| Bản đồ WebGL chơi được trên máy cục bộ | **81** (khởi động, chơi và đo đạc đều đạt) |
| Mục không hoạt động trong danh sách | **15** |
| Bản build Unity dùng chung | `enhanced-local-20260907t045830z` (khoảng 250 MB, lưu cục bộ) |
| Nội dung bản đồ đã tải trước | khoảng 324 MB trong `cache/` |

**15 mục không hoạt động** không phải do cách thiết lập bản sao cục bộ:

- 14 slug có hậu tố là số phiên bản (`barcelona-1-107-0`, `rio-1-7-3`, `tokyo-1-84`…) là **các mục APK cũ** trong danh sách: không có dữ liệu WebGL tương ứng, nên SPA không tải được nội dung.
- `rio-de-janeiro` làm chính SPA React bị lỗi (`TypeError: Cannot read properties of null (reading 'map')` trong `assets/COrjv8-3.js`) **ngay trước khi** công cụ Unity được khởi tạo. Đây là mục lỗi từ trang gốc, không phụ thuộc localhost. Bản đồ Rio chơi được dùng slug `rio`.

## Số đo từng bản đồ (tải và chơi)

Phương pháp (`mesure_fps.py`): `goto` → canvas → kết thúc màn hình mở đầu → **đo thời gian tải**; chờ 12 giây (màn hình tải bên trong trò chơi); bắt đầu chơi (phím Cách); **đo rAF trong 12 giây** (FPS trung bình/tối thiểu, độ lệch chuẩn).

**Thời gian tải trung bình: 3,0 giây** (nhanh nhất 2,4 giây, chậm nhất 3,3 giây); toàn bộ dữ liệu lấy từ đĩa cục bộ. **FPS trung bình chung: 48,9** (trung vị 49,1; khoảng 43,0–59,9; độ lệch chuẩn giữa các bản đồ 2,2). FPS tối thiểu rất thấp (khoảng 0,5) là do các khựng hình nhỏ ở đầu lượt chơi khi dựng cảnh, không phải hiệu năng sau khi ổn định.

| # | Bản đồ | Thời gian tải (giây) | FPS trung bình | FPS tối thiểu |
|---|-------|----------------|-----------|---------|
| 1 | [atlanta](http://localhost:8907/atlanta/reborn/original) | 3.3 | 54.4 | 0.2 |
| 2 | [bali](http://localhost:8907/bali/reborn/original) | 3.2 | 47.8 | 0.5 |
| 3 | [bangkok](http://localhost:8907/bangkok/reborn/original) | 2.5 | 49.9 | 0.5 |
| 4 | [barcelona](http://localhost:8907/barcelona/reborn/original) | 2.5 | 49.5 | 0.5 |
| 5 | [beijing](http://localhost:8907/beijing/reborn/original) | 2.6 | 43.0 | 0.5 |
| 6 | [beijing-cn](http://localhost:8907/beijing-cn/reborn/original) | 2.6 | 48.3 | 0.5 |
| 7 | [berlin](http://localhost:8907/berlin/reborn/original) | 2.6 | 49.8 | 0.5 |
| 8 | [buenos-aires](http://localhost:8907/buenos-aires/reborn/original) | 2.5 | 48.0 | 0.5 |
| 9 | [cairo](http://localhost:8907/cairo/reborn/original) | 2.6 | 49.1 | 0.5 |
| 10 | [chang-an-cn](http://localhost:8907/chang-an-cn/reborn/original) | 2.5 | 46.9 | 0.5 |
| 11 | [chicago](http://localhost:8907/chicago/reborn/original) | 2.6 | 46.0 | 0.5 |
| 12 | [chicago-3-11](http://localhost:8907/chicago-3-11/reborn/original) | 2.6 | 49.2 | 0.5 |
| 13 | [classic](http://localhost:8907/classic/reborn/original) | 2.5 | 49.7 | 0.6 |
| 14 | [copenhagen](http://localhost:8907/copenhagen/reborn/original) | 2.4 | 48.7 | 0.5 |
| 15 | [copenhagen-super-runner](http://localhost:8907/copenhagen-super-runner/reborn/original) | 2.5 | 48.9 | 0.5 |
| 16 | [cosmic-crossroads](http://localhost:8907/cosmic-crossroads/reborn/original) | 2.6 | 46.1 | 0.5 |
| 17 | [dubai](http://localhost:8907/dubai/reborn/original) | 2.5 | 47.4 | 0.5 |
| 18 | [dunhuang](http://localhost:8907/dunhuang/reborn/original) | 2.6 | 50.4 | 0.5 |
| 19 | [easter-ireland](http://localhost:8907/easter-ireland/reborn/original) | 2.5 | 47.0 | 0.5 |
| 20 | [edinburgh-cn](http://localhost:8907/edinburgh-cn/reborn/original) | 2.6 | 46.8 | 0.5 |
| 21 | [greece](http://localhost:8907/greece/reborn/original) | 2.5 | 50.3 | 0.5 |
| 22 | [guangzhou-cn](http://localhost:8907/guangzhou-cn/reborn/original) | 2.6 | 44.9 | 0.5 |
| 23 | [guilin-cn](http://localhost:8907/guilin-cn/reborn/original) | 2.6 | 50.6 | 0.6 |
| 24 | [hangzhou](http://localhost:8907/hangzhou/reborn/original) | 2.7 | 48.9 | 0.5 |
| 25 | [harbin-cn](http://localhost:8907/harbin-cn/reborn/original) | 2.5 | 50.6 | 0.5 |
| 26 | [haunted-hood](http://localhost:8907/haunted-hood/reborn/original) | 2.5 | 49.5 | 0.5 |
| 27 | [havana](http://localhost:8907/havana/reborn/original) | 2.5 | 46.5 | 0.5 |
| 28 | [hawaii](http://localhost:8907/hawaii/reborn/original) | 2.5 | 46.8 | 0.5 |
| 29 | [hong-kong](http://localhost:8907/hong-kong/reborn/original) | 3.2 | 47.0 | 0.5 |
| 30 | [houston](http://localhost:8907/houston/reborn/original) | 3.1 | 43.8 | 0.5 |
| 31 | [iceland](http://localhost:8907/iceland/reborn/original) | 3.2 | 48.8 | 0.6 |
| 32 | [journey-through-china-cn](http://localhost:8907/journey-through-china-cn/reborn/original) | 3.3 | 48.4 | 0.6 |
| 33 | [journey-to-the-east](http://localhost:8907/journey-to-the-east/reborn/original) | 3.1 | 59.9 | 20.0 |
| 34 | [kenya](http://localhost:8907/kenya/reborn/original) | 3.2 | 49.2 | 0.6 |
| 35 | [las-vegas](http://localhost:8907/las-vegas/reborn/original) | 3.1 | 48.9 | 0.6 |
| 36 | [london](http://localhost:8907/london/reborn/original) | 3.1 | 48.3 | 0.5 |
| 37 | [lunar-new-year](http://localhost:8907/lunar-new-year/reborn/original) | 3.2 | 50.2 | 0.5 |
| 38 | [luoyang](http://localhost:8907/luoyang/reborn/original) | 3.1 | 50.2 | 0.5 |
| 39 | [macau-cn](http://localhost:8907/macau-cn/reborn/original) | 3.1 | 49.8 | 0.5 |
| 40 | [marrakesh](http://localhost:8907/marrakesh/reborn/original) | 3.2 | 49.8 | 0.6 |
| 41 | [mexico](http://localhost:8907/mexico/reborn/original) | 3.2 | 48.0 | 0.5 |
| 42 | [mexico-city](http://localhost:8907/mexico-city/reborn/original) | 3.2 | 51.3 | 0.6 |
| 43 | [miami](http://localhost:8907/miami/reborn/original) | 3.1 | 46.9 | 0.5 |
| 44 | [monaco](http://localhost:8907/monaco/reborn/original) | 3.2 | 49.2 | 0.5 |
| 45 | [moscow](http://localhost:8907/moscow/reborn/original) | 3.2 | 49.6 | 0.5 |
| 46 | [mumbai](http://localhost:8907/mumbai/reborn/original) | 3.2 | 48.9 | 0.5 |
| 47 | [new-orleans](http://localhost:8907/new-orleans/reborn/original) | 3.2 | 50.6 | 0.6 |
| 48 | [new-york](http://localhost:8907/new-york/reborn/original) | 3.2 | 49.7 | 0.5 |
| 49 | [north-pole](http://localhost:8907/north-pole/reborn/original) | 3.1 | 48.1 | 0.5 |
| 50 | [oxford](http://localhost:8907/oxford/reborn/original) | 3.2 | 49.7 | 0.5 |
| 51 | [paris](http://localhost:8907/paris/reborn/original) | 3.2 | 50.1 | 0.5 |
| 52 | [paris-cn](http://localhost:8907/paris-cn/reborn/original) | 3.2 | 50.1 | 0.6 |
| 53 | [peru](http://localhost:8907/peru/reborn/original) | 3.2 | 50.6 | 0.5 |
| 54 | [prague](http://localhost:8907/prague/reborn/original) | 3.2 | 49.5 | 0.5 |
| 55 | [rio](http://localhost:8907/rio/reborn/original) | 3.1 | 49.1 | 0.6 |
| 56 | [rome](http://localhost:8907/rome/reborn/original) | 3.2 | 44.1 | 0.5 |
| 57 | [saint-petersburg](http://localhost:8907/saint-petersburg/reborn/original) | 3.2 | 46.2 | 0.5 |
| 58 | [sakura-tokyo](http://localhost:8907/sakura-tokyo/reborn/original) | 3.2 | 47.9 | 0.5 |
| 59 | [san-francisco](http://localhost:8907/san-francisco/reborn/original) | 3.2 | 51.2 | 0.6 |
| 60 | [sao-paulo](http://localhost:8907/sao-paulo/reborn/original) | 3.3 | 49.7 | 0.6 |
| 61 | [seoul](http://localhost:8907/seoul/reborn/original) | 3.1 | 49.1 | 0.5 |
| 62 | [shenzhen](http://localhost:8907/shenzhen/reborn/original) | 3.1 | 49.3 | 0.5 |
| 63 | [shenzhen-showdown](http://localhost:8907/shenzhen-showdown/reborn/original) | 3.3 | 49.7 | 0.6 |
| 64 | [singapore](http://localhost:8907/singapore/reborn/original) | 3.2 | 50.5 | 0.5 |
| 65 | [space-station](http://localhost:8907/space-station/reborn/original) | 3.2 | 49.8 | 0.5 |
| 66 | [st-petersburg](http://localhost:8907/st-petersburg/reborn/original) | 3.3 | 49.6 | 0.5 |
| 67 | [subway-city](http://localhost:8907/subway-city/reborn/original) | 3.1 | 47.1 | 0.5 |
| 68 | [suzhou](http://localhost:8907/suzhou/reborn/original) | 3.2 | 52.8 | 0.5 |
| 69 | [sydney](http://localhost:8907/sydney/reborn/original) | 3.2 | 50.8 | 0.5 |
| 70 | [tokyo](http://localhost:8907/tokyo/reborn/original) | 3.2 | 50.0 | 0.5 |
| 71 | [transylvania](http://localhost:8907/transylvania/reborn/original) | 3.2 | 48.7 | 0.5 |
| 72 | [underwater](http://localhost:8907/underwater/reborn/original) | 3.3 | 46.2 | 0.5 |
| 73 | [vancouver](http://localhost:8907/vancouver/reborn/original) | 3.3 | 50.8 | 0.5 |
| 74 | [vancouver-spring](http://localhost:8907/vancouver-spring/reborn/original) | 3.2 | 48.7 | 0.6 |
| 75 | [venice](http://localhost:8907/venice/reborn/original) | 3.2 | 47.0 | 0.5 |
| 76 | [venice-beach](http://localhost:8907/venice-beach/reborn/original) | 3.3 | 50.6 | 0.5 |
| 77 | [washington-dc](http://localhost:8907/washington-dc/reborn/original) | 3.1 | 48.4 | 0.5 |
| 78 | [winter-holiday](http://localhost:8907/winter-holiday/reborn/original) | 3.2 | 47.9 | 0.5 |
| 79 | [winter-wonderland](http://localhost:8907/winter-wonderland/reborn/original) | 3.2 | 48.8 | 0.6 |
| 80 | [wuhan](http://localhost:8907/wuhan/reborn/original) | 3.1 | 48.1 | 0.5 |
| 81 | [zurich](http://localhost:8907/zurich/reborn/original) | 3.2 | 49.8 | 0.5 |

## Phần nào chạy cục bộ, phần nào cần mạng

- **Cục bộ**: trang web, các trang, bản build Unity (wasm + data + framework), nội dung mã hóa của 81 bản đồ, cấu hình, phản hồi API đã lưu trong bộ nhớ đệm (`cache/`, header `X-Cache: HIT`). Với phần dữ liệu lớn, máy chủ cũng hoạt động khi đặt `OFFLINE=1`.
- **Trực tuyến (khoảng 2 KB mỗi lần khởi động)**: `POST /reborn-api/v1/activate`. Nonce do công cụ Unity tạo ở phía máy khách; máy chủ ký nonce trong `activationToken`, rồi mã C# kiểm tra token. Không thể dùng lại phản hồi khi ngoại tuyến (nonce không thể đoán trước); đây là điểm đánh đổi được ghi trong README ở thời điểm báo cáo.

## Cách chạy lại các bài kiểm tra

```bash
cd /home/pc/web/benchmark-voltmaps
python3 serve_localhost.py 8907          # máy chủ (có thể chạy tách phiên: setsid nohup … &)
python3 boot_test.py <slug>              # khởi động một bản đồ và chụp ảnh
python3 mesure_fps.py <slug>…            # đo thời gian tải và FPS (tự tiếp tục)
python3 prechauffage.py                  # nạp trước bộ nhớ đệm (tự tiếp tục)
```

Dữ liệu gốc: `raw/fps_cartes.json`, `raw/prechauffe_etat.json`; ảnh chụp trong `raw/fps/`, `raw/prechauffe/`, `raw/boot_*.png`.
