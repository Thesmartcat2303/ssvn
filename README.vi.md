# Volt Maps — thư viện bản đồ với trình chơi SurfVT14

[Bản gốc](README.md)

## Chọn ngôn ngữ

Mở `/vi/` để bật giao diện tiếng Việt, hoặc dùng ô **Ngôn ngữ / Language** trong thư viện bản đồ và trang Pogo để chuyển giữa **Tiếng Việt** và **Ngôn ngữ gốc**. Lựa chọn được lưu trên trình duyệt và áp dụng lại khi mở trang. Các trang giới thiệu và hướng dẫn tiếng Việt có tại `/vi/about`, `/vi/faq` và `/vi/transparency`.

Việc chọn tiếng Việt dịch giao diện của bản sao cục bộ; chữ nằm trong bản build Unity và các bundle gốc của trò chơi cần được xử lý riêng khi có tệp build.

Repo này giữ giao diện thư viện Volt Maps và mở các trang WebGL SurfVT14 khi có bản build trên máy. GitHub chỉ chứa mã giao diện và máy chủ; **không chứa tệp game**. Lựa chọn tiếng Việt áp dụng cho thư viện, còn chữ nằm trong Unity vẫn thuộc bản build gốc.

## Chạy với bản build SurfVT14 do bạn cung cấp

Chuẩn bị thư mục `public` có các thư mục `maps/` và `maps-shared/` từ bản build bạn có quyền sử dụng. Chỉ định đường dẫn tuyệt đối rồi chạy:

```bash
SURFVT_PUBLIC=/duong/dan/den/public python3 serve_localhost.py 8907
```

Mở `http://localhost:8907/`. Thư viện liệt kê 26 bản đồ và Subway Crackers; nút chơi chỉ bật khi máy chủ tìm thấy trang, loader, manifest và các tệp WebGL cốt lõi của bản đồ. Các đường dẫn trò chơi là `/maps/<ten-ban-do>/`. Khi chưa có thư mục build, trang vẫn hiện danh sách nhưng báo rõ rằng game chưa được cài. Bạn không cần chạy `installe.py` để dùng SurfVT14.

Nếu muốn tạo một thư mục chạy độc lập từ bản build đã có trên máy:

```bash
python3 build_surfvt14.py /duong/dan/den/public --check
python3 build_surfvt14.py /duong/dan/den/public --output ./voltmaps-surfvt14
cd voltmaps-surfvt14
SURFVT_PUBLIC="$PWD/surfvt-public" python3 serve_localhost.py 8907
```

Lệnh build chỉ kiểm tra và đóng gói các tệp trên máy, không tải nội dung từ mạng hoặc biên dịch lại Unity. Nếu thiếu tệp game, lệnh sẽ dừng trước khi tạo gói. Việc tìm thấy các tệp cốt lõi chưa thay thế cho thử chơi một màn bằng trình duyệt.

Không đưa tệp game hoặc các khóa riêng lên repo công khai. Trước khi phát hành website có nội dung game, hãy bảo đảm bạn có quyền phân phối nội dung đó.

## Ghi chú về bản Enhanced trước đây

Các mục bên dưới mô tả quy trình Reborn/Enhanced gốc và chỉ còn để tham khảo; chúng không cần cho tích hợp SurfVT14 hiện tại.

## Cài đặt

```bash
python3 installe.py                 # cài đặt / sửa chữa (chạy lại vẫn an toàn) + kiểm tra khởi động
python3 installe.py --prechauffer   # đồng thời lưu bản đồ vào bộ nhớ đệm (~1–2 giờ khi có mạng)
```

## Khởi động máy chủ

```bash
python3 serve_localhost.py 8907
```

Mặc định chạy ngoại tuyến (`ONLINE=1` cho phép dùng mạng làm phương án dự phòng). Sau đó mở **http://localhost:8907/** (công cụ yêu cầu dùng đúng tên máy `localhost`).

### Bản đồ

```text
http://localhost:8907/<carte>/reborn/enhanced   ví dụ: /paris/reborn/enhanced
http://localhost:8907/pogo/<carte>/?mode=pogo   ví dụ: /pogo/transylvania/
http://localhost:8907/training/<slug>/          ví dụ: /training/beijing/
```

Danh sách có 96 slug, trong đó **81 bản đồ chơi được** (các mục còn lại là slug APK cũ và `rio-de-janeiro`, mục làm ứng dụng SPA bị lỗi). Khi ngoại tuyến, `journey-to-the-east` (chưa từng được tải về) và `miami` (nội dung đã bị xóa ở nguồn) không hoạt động.

### Chế độ Pogo (các bản build từ ashuni.lol, bổ sung ngày 20/09/2026)

Có thêm chế độ **Pogo** trên 26 bản đồ: huy hiệu màu hổ phách `POGO` trên thẻ bản đồ trong thư viện, lựa chọn thứ ba trong hộp thoại và tuyến `/<carte>/reborn/pogo` chuyển đến `/pogo/<slug>/?mode=pogo` (trang chơi riêng). Các bản build lấy từ ashuni.lol, gồm hai kiến trúc:

- **reborn** (transylvania): `reborn.json` cùng các phần loader/framework/wasm/data, được khởi động bằng `createUnityInstance`; các phần dữ liệu được gộp thành một blob;
- **classic** (25 bản đồ còn lại): các bản build Unity 2018/2019 chạy bằng `UnityLoader.2019.2.js` (bản ashuni đã chỉnh cho các bản build chia mô-đun) cùng manifest `build.json`. Có bốn biến thể loader chia mô-đun tùy bản đồ: `4399.js`, `4399.z.js`, `4399.sf.js`, `subwaySurf14.08.js`; miami dùng bản build tiêu chuẩn.

Các điểm chính:

- **Bản build chọn chế độ Pogo qua URL của trang** (`?mode=pogo`, do `commun.js` đặt bắt buộc); phía trang không có mã phân tích chế độ này.
- `sauvegarde.bin` (13.971 byte): dữ liệu lưu đi kèm ashuni (đã mở khóa nhân vật, khoảng 996 triệu xu, không có phần hướng dẫn) được đưa vào hệ thống tệp Emscripten ở giai đoạn `preRun` (`sauvegarde.js`, md5 cho các biến thể URL, chuyển thể từ tính năng « save100 » của họ). Không có tệp này, trò chơi bắt đầu từ đầu và hiện phần hướng dẫn.
- `commun.js` còn cung cấp SDK Poki giả lập (stub chính thức của ashuni), cầu nối `initPokiBridge`/`commercialBreak`/`rewardedBreak`, giải nén linh hoạt gzip/brotli/dữ liệu không nén, vô hiệu hóa lớp phủ « trang web chính thức » và chặn chuyển hướng đến tavvkkj.xyz/ashuni.lol.
- Các tệp dự phòng asm.js (`*.asm.*.unityweb`) **không** được tải về (bangkok, cairo, paris): mọi trình duyệt hiện đại đều dùng wasm.
- **Đã tắt « Pogo xuất hiện trên mặt đất » (21/09):** các vật phẩm PogoStick được vô hiệu hóa trong 26 bản build (`pogo_outils.py nospawn`: đặt trọng số chọn của `PickupManager` về 0 và buộc tắt các `PickupSpawnPoint`; bản sao lưu `*.bak-original`). Vẫn có thể dùng Pogo bằng phím tùy chỉnh (mặc định P, `Game.StartPogostick`) và phím Cách ở transylvania.
- **Nút « Sửa chữa »** (`commun.js` v4): khi tải gặp lỗi nghiêm trọng (bộ nhớ đệm/idbfs hỏng), nút này xóa localStorage, IndexedDB và Cache Storage của nguồn trang rồi tải lại.
- Công cụ: `python3 pogo_outils.py inventaire|telecharger|pages|nospawn`.

### Chế độ Training (các bản build từ repo « Map-training- », bổ sung ngày 23/09/2026)

Các bản đồ Training tự chứa trong repo GitHub riêng tư của tác giả được phục vụ tại `/training/<slug>/` (trang Poki + `master-loader.js` + `Build/`):

- Hiện tại: **beijing** (44 MB). Trong hộp thoại của thư viện bản đồ, nút « Training » của beijing dẫn đến `/training/beijing/` (bảng `TRAINING_MAPS` trong `telechargement/index.html`); các bản đồ khác vẫn dùng chế độ Training của trình khởi chạy Enhanced.
- `master-loader.js` của repo tham chiếu `loaderContainer` mà chưa khai báo (gây ReferenceError lúc khởi động); bản sửa được áp dụng lại sau mỗi lần đồng bộ.
- Quy tắc bộ nhớ đệm giống `/pogo/`: bản build dùng `immutable` trong 30 ngày; trang và manifest dùng `no-cache`.
- Công cụ: `python3 training_outils.py recuperer|inventaire` (sao chép repo bằng PAT trong remote của volt-maps, không ghi PAT ra văn bản thuần).

## Máy chủ làm gì (`serve_localhost.py`)

- Phục vụ **bản sao cục bộ** của trang web (`telechargement/`, khoảng 900 MB: các trang, bản build Unity dùng chung, nội dung bản đồ, ảnh thu nhỏ, cấu hình).
- Xử lý URL gọn của SPA và các tuyến trò chơi `/<carte>/reborn/<mode>`.
- **Bộ nhớ đệm lưu trên đĩa** (`cache/`): lần truy cập đầu lấy qua mạng rồi lưu lại; các lần sau phục vụ từ đĩa (`X-Cache: HIT`). Có thể tìm tệp dù URL chứa tham số `?troCors`.
- **Kích hoạt hoàn toàn cục bộ**: yêu cầu `POST /reborn-api/v1/activate` được `activation_locale.py` xử lý (dùng lại gói dữ liệu đã lưu trong bộ nhớ đệm và tạo lại token có chữ ký bằng khóa cục bộ). `ACTIV_RESEAU=1` khôi phục proxy đến nguồn.
- **CORS phản chiếu** (một phần JavaScript tự tạo URL localhost cố định).

## Trình tự khởi động một bản đồ

1. `assetDelivery: "same-origin-protected-streaming"` (bản vá « tiêu chuẩn » làm hỏng quá trình bắt tay).
2. `assets/W4C2wK_u.js`: mở rộng bước kiểm tra URL (`kc()`) để chấp nhận `/builds/shared/` và `/reborn/content/`.
3. Kích hoạt cục bộ: **dùng lại** gói nội dung từ phản hồi đã lưu trong bộ nhớ đệm (được mã hóa cho quá trình bắt tay ECDH cố định của service worker) và dựng lại token (nonce Unity hiện tại, `iat`/`exp` mới), **ký bằng khóa cục bộ** (`cle_activation.json`).
4. `telechargement/index.html` (trình khởi chạy): can thiệp vào fetch/XHR và `window.open` (chuyển nút trong hộp thoại đến PayPal), cung cấp cầu nối `__TAVVKKJ_REBORN_LAUNCH__` để:
   - đồng bộ **nonce của công cụ** với claim trong token được phục vụ (ghi lại UTF-8/UTF-16 trong vùng nhớ heap);
   - chuyển gói dữ liệu cho service worker, rồi gửi một receipt **tối thiểu** cho công cụ;
   - dùng thời gian thực qua `__TVK_ENV__.dateNow` (đóng băng đồng hồ làm quá trình tải bị kẹt; nhảy giờ làm kiểm tra thất bại — công cụ không kiểm tra hạn dùng).
5. Framework `reborn-shared.framework.js.br` (**JavaScript không mã hóa**) đã được chỉnh:
   - vô hiệu hóa `_VoltmapsEnvSurface`/`_VoltmapsEnvProbe`;
   - chuyển `_ReconstructedRuntimeGetNowSeconds` và `_emscripten_date_now` sang `__TVK_ENV__.dateNow`;
   - nút trong hộp thoại dùng `location.assign` để đến PayPal;
   - tăng `?v=N` cho `frameworkUrl` (và `dataUrl`) sau mỗi lần sửa (UnityCache lập chỉ mục theo URL).
6. Service worker giải mã nội dung TVKSPK1 (khóa trong gói dữ liệu, bắt tay ECDH cố định `raw/cle_ec_fixe.json`).

## Bộ đếm giờ LiveSplit tích hợp (chuyển thể từ tavvkkj.xyz)

`telechargement/tro-timer.js` (được `index.html` tải trên các tuyến `/<carte>/reborn/<mode>`) dùng lại logic của « Cronômetro nativo » tích hợp trong trò chơi trên tavvkkj.xyz:

- **Do chính trò chơi điều khiển**: framework của bản build cung cấp `_RebornTimerEvent`, phát `tro:unity-runtime-event`; bắt đầu khi có `reborn:runStarted`; tạm dừng do chết khi có `reborn:playerDied`/`saveMeShown`/`runEnded`/`gameEnded`; tạm dừng do nhặt xu khi có `reborn:coinCollected` (chống kích hoạt lặp trong 380 ms sau khi bắt đầu và 220 ms giữa các tín hiệu); tạm dừng khi có `reborn:pause`; tiếp tục khi có `reborn:runResumed` (hoặc `reborn:resume` nếu trò chơi đã tạm dừng, sau khoảng đệm 450 ms).
- **Máy trạng thái LiveSplit** (NotRunning/Running/Paused/Ended): tách mốc, hoàn tác, đặt lại, tạm dừng; chặn nhấn lặp trong 300/600 ms; có thể đặt độ trễ.
- **Phím tắt mặc định**: Numpad1 (iniciar/split — bắt đầu/tách mốc), Numpad3 (resetar — đặt lại), Numpad2 (pular — bỏ qua, không có tác dụng như bản gốc), Numpad8 (desfazer — hoàn tác); có thể gán lại trong menu.
- **Cách vẽ canvas tương tự** (phông Century Gothic, chữ chuyển màu, đổ bóng, màu theo giai đoạn, định dạng 1 / 00:01 / 0:00:01, độ chính xác .2 / .23 / .234).
- **Tương tác**: kéo để di chuyển; kéo cạnh hoặc giữ Shift và kéo để đổi kích thước (50–500 × 20–150); nhấp đúp để đặt lại; nhấp một lần mở menu tùy chọn (Ações — Hành động / Básico — Cơ bản / Auto — Tự động / Overlay — Lớp phủ / Render — Hiển thị / Aparência — Giao diện / Atalhos — Phím tắt).
- **Cửa sổ bật ra riêng** Document Picture-in-Picture « TRO Timer ».
- **Cài đặt trong `tro_settings_v1`** (nhánh `nativeTimer`): dùng cùng khóa với tavvkkj.xyz; người chơi chỉnh bộ đếm giờ ở đó sẽ thấy cài đặt tại đây và ngược lại. Các khóa JSON khác được giữ nguyên.

## Các tập lệnh

| Tập lệnh | Chức năng |
|---|---|
| `installe.py` | Cài đặt/sửa chữa toàn bộ |
| `serve_localhost.py` | Máy chủ cục bộ, mặc định ngoại tuyến |
| `boot_test.py <slug>` | Khởi động đầy đủ và chụp `raw/boot_*.png` |
| `prechauffage.py` | Nạp trước vào bộ nhớ đệm (tiếp tục dựa trên `raw/prechauffe_etat.json`) |
| `mesure_fps.py` | Đo thời gian tải và FPS từng bản đồ |
| `diag_boot.py` | Chẩn đoán khi khởi động bị kẹt |
| `activation_locale.py` | Kích hoạt cục bộ (gói dữ liệu và token) |
| `pogo_outils.py` | Bản đồ Pogo: kiểm kê/tải về/tạo trang/tắt vật phẩm xuất hiện |
| `training_outils.py` | Bản đồ Training của repo GitHub: đồng bộ/kiểm kê |
| `audit_boot.py` | Kiểm tra bản sao đã triển khai: thư viện và quá trình khởi động Training/Pogo |
| `changer_texte_popup.py` | Tùy chỉnh hộp thoại cảnh báo (mọi ngôn ngữ) |
| `chasse_cle.py` / `brute_force_cle.py` | Tìm khóa công khai nhúng trong trò chơi (tệp lưu trữ) |

## Những điểm dễ gặp lỗi

- Không chạy lại nguyên trạng `patch_urls.py`.
- Với các đoạn mã đã nén: **không dùng chú thích `//`**; kiểm tra bằng `node --check`.
- Sau khi sửa framework/service worker: xóa dữ liệu hồ sơ trình duyệt và tăng `?v=N` (`frameworkUrl`, `dataUrl`), vì UnityCache lập chỉ mục theo URL.
- **Không bao giờ đóng băng `Date.now` trên toàn hệ thống** (loader sẽ bị kẹt), cũng không nhảy giờ (`activation_timeout`/`activation_expired`). Công cụ kiểm tra sự khớp nhau giữa `receipt.unityNonce`, nonce đã gửi và claim trong token; chữ ký cũng được kiểm tra (token của gateway thật là hợp lệ).
- Với các tệp `.br` lớn: wasm/data không được nén; framework là JavaScript thuần.
- Nên chạy máy chủ **tách khỏi phiên làm việc** (`setsid nohup … &`).

## Màn hình xám sau khi tải — chẩn đoán (13/09/2026)

Có ba nguyên nhân riêng biệt, đều đã được xử lý trong `telechargement/index.html`:

1. **Truy cập IP LAN qua HTTP** (`http://192.168.1.87:8907`): không phải ngữ cảnh bảo mật, nên công cụ từ chối (`Insecure connection not allowed` — « không cho phép kết nối không an toàn », chuỗi trong wasm) và service worker giải mã không thể đăng ký. **Cách khắc phục:** trình khởi chạy tự động chuyển đến đường hầm `https://nocoin.webtvmedia.net` (chỉ `localhost` được phục vụ trực tiếp).
2. **Cần thao tác của người dùng:** sau « Installed N scene delta root(s) » (thông báo đã cài đặt N gốc cảnh), trình chơi đợi một cú nhấp thật (do chính sách âm thanh và hộp thoại « trang không chính thức » do trò chơi vẽ) trước khi vẽ menu; nếu không, canvas đứng ở màn hình xám. **Cách khắc phục:** hiện lời nhắc « ▶ Click in the game to start » (« Nhấp vào trò chơi để bắt đầu », `#invite-demarrage`), chỉ mang tính hiển thị và ẩn ngay khi nhận sự kiện `reborn:menuShown` (lắng nghe trên `window`, **không phải** `document`).
3. **Trình khởi chạy có thêm mã theo dõi** (shim AudioContext, `devicePixelRatio: 1`, đồng hồ `__TVK_ENV__` đã đồng bộ…): công cụ đã khởi động (phát `menuShown`) nhưng **hình ảnh vẫn đứng yên**. Trình khởi chạy đơn giản trong repo này hiển thị trò chơi bình thường qua đường hầm cũng như trên máy cục bộ. Bản sao lưu của trình khởi chạy có mã theo dõi là `index.html.avant-fix-ecran-gris` trên máy chủ.

Đã kiểm tra ngày 13/09 qua đường hầm: thư viện → bản đồ → menu hiển thị → chơi trọn một lượt (chạy, nhặt xu, kết thúc) trên Paris; menu có chuyển động trên Tokyo; chuyển hướng từ LAN sang đường hầm hoạt động.

## Triển khai trên mạng LAN

```bash
rsync -az --exclude .profil_nav --exclude raw ./ volt@192.168.1.87:~/voltmaps/
ssh volt@192.168.1.87 'cd ~/voltmaps && setsid nohup python3 serve_localhost.py 8907 &'
```

## Đường hầm Cloudflare (nocoin.webtvmedia.net)

Phải cài đặt `cloudflared` **và kết nối** với tài khoản Cloudflare của tên miền:

```bash
cloudflared tunnel login
cloudflared tunnel create nocoin
cloudflared tunnel route dns nocoin nocoin.webtvmedia.net
cloudflared tunnel run --url http://localhost:8907 nocoin
```

## Kết quả

Chơi được 81/96 bản đồ; đã xác nhận chạy ngoại tuyến trên paris, tokyo, classic, winter-holiday, beijing-cn, space-station, underwater, new-york, seoul, haunted-hood, sydney, bali, copenhagen-super-runner, journey-through-china-cn (đã vào menu **và** chơi thử: bắt đầu lượt chơi, ghi điểm). Thời gian tải khoảng 3 giây; FPS trung bình 48,9. Xem chi tiết trong [bản dịch báo cáo](RAPPORT.vi.md), `raw/fps_cartes.json`.

## Giấy phép / ghi công

- Mã của bản sao: mã nguồn mở, do volt thực hiện.
- Nội dung trò chơi © SYBO Games — chỉ dùng cho mục đích cá nhân, không được lưu trữ để phục vụ công khai.
