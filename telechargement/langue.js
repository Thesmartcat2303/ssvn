/* Bản dịch giao diện của bản sao cục bộ. Các khóa trò chơi và URL giữ nguyên. */
(function () {
  "use strict";
  var KHOA = "voltmaps_ngon_ngu";
  var ngonNgu = "goc";
  try { if (localStorage.getItem(KHOA) === "vi") ngonNgu = "vi"; } catch (e) {}

  var banDich = {
    "Volt Maps · SurfVT14 maps": "Volt Maps · bản đồ SurfVT14",
    "Volt Maps gallery for locally supplied SurfVT14 game builds.":
      "Thư viện Volt Maps dùng các bản build SurfVT14 do bạn cung cấp trên máy.",
    "Checking local builds…": "Đang kiểm tra bản build trên máy…",
    "No game files installed. Add your SurfVT14 public folder to play.":
      "Chưa có tệp trò chơi. Hãy thêm thư mục public của SurfVT14 để chơi.",
    "Volt Maps gallery with locally supplied SurfVT14 WebGL builds.":
      "Thư viện Volt Maps với các bản build WebGL SurfVT14 được cung cấp trên máy.",
    "Game content belongs to its respective owners.":
      "Nội dung trò chơi thuộc về các chủ sở hữu tương ứng.",
    "· locally supplied WebGL build files.":
      "· các tệp build WebGL được cung cấp trên máy.",
    "Available maps depend on the installed build files.":
      "Bản đồ có thể chơi phụ thuộc vào các tệp build đã cài.",
    "Open the local SurfVT14 build for this map.":
      "Mở bản build SurfVT14 trên máy cho bản đồ này.",
    "Play SurfVT14": "Chơi SurfVT14",
    "Launch this map in a separate game page.":
      "Mở bản đồ trên trang chơi riêng.",
    "Game files not installed for this map.":
      "Chưa cài tệp trò chơi cho bản đồ này.",
    "Volt Maps · offline mirror": "Volt Maps · bản sao ngoại tuyến",
    "Volt Maps — open source mirror of the Reborn WebGL player. 100% local, no data collected.":
      "Volt Maps — bản sao mã nguồn mở của Reborn WebGL. Chạy trên máy, không thu thập dữ liệu.",
    "search a map…": "Tìm bản đồ…",
    "Library": "Thư viện", "— all maps": "— tất cả bản đồ",
    "search": "tìm kiếm", "quit a run": "thoát màn chơi",
    "No map matches your search.": "Không tìm thấy bản đồ phù hợp.",
    "Open source project": "Dự án mã nguồn mở",
    "Volt Maps is a community mirror of the Reborn WebGL player. No account, no trackers, no data collected: everything runs on your machine, fully offline.":
      "Volt Maps là bản sao Reborn WebGL do cộng đồng duy trì. Không cần tài khoản, không theo dõi hay thu thập dữ liệu: mọi thứ chạy ngoại tuyến trên máy của bạn.",
    "Maps come from the official game content and remain the property of their respective owners.":
      "Các bản đồ lấy từ nội dung trò chơi chính thức và vẫn thuộc quyền sở hữu của các chủ sở hữu tương ứng.",
    "Support": "Ủng hộ",
    "The mirror is free and will stay that way. If it serves you, a donation helps keep it alive.":
      "Bản sao này miễn phí và sẽ tiếp tục miễn phí. Nếu thấy hữu ích, bạn có thể quyên góp để giúp duy trì dự án.",
    "Donate — paypal.me/AdamMezerai": "Quyên góp — paypal.me/AdamMezerai",
    "Technical": "Thông tin kỹ thuật",
    "Player": "Trình chơi", "· decryption service worker · persistent disk cache · locally signed activation.":
      "· service worker giải mã · bộ nhớ đệm trên đĩa · kích hoạt được ký cục bộ.",
    "Playable modes:": "Chế độ chơi:", "(unified build) and": "(bản build hợp nhất) và",
    "contenu du jeu © SYBO Games · miroir made by volt":
      "Nội dung trò chơi © SYBO Games · bản sao do volt thực hiện",
    "Carte": "Bản đồ", "Pick the version to launch — each mode has its own URL.":
      "Chọn phiên bản muốn chơi — mỗi chế độ có đường dẫn riêng.",
    "Enhanced": "Nâng cao", "Training": "Luyện tập", "Legacy": "Phiên bản cũ",
    "The enhanced edition — the full game, just like the original site.":
      "Phiên bản nâng cao — trò chơi đầy đủ như trên trang gốc.",
    "Training mode: learn the tracks and tricks.":
      "Chế độ luyện tập: làm quen đường chạy và các kỹ thuật.",
    "Pogo mode — ride the pogo stick!": "Chế độ Pogo — bật nhảy bằng gậy pogo!",
    "Cancel": "Hủy", "Loading…": "Đang tải…", "Preparing…": "Đang chuẩn bị…",
    "▶ Click in the game to start": "▶ Nhấp vào trò chơi để bắt đầu",
    "After loading, the engine waits for a real click before drawing the menu. If a warning popup appears, close it (✕) then click.":
      "Sau khi tải xong, hãy nhấp chuột để hiện menu. Nếu có cửa sổ cảnh báo, hãy đóng bằng ✕ rồi nhấp lại.",
    "Unable to launch the map": "Không thể mở bản đồ",
    "Retry": "Thử lại", "Clear Unity cache": "Xóa bộ nhớ đệm Unity",
    "Back to maps": "Về thư viện bản đồ",
    "All": "Tất cả", "★ favorites": "★ yêu thích", "maps": "bản đồ",
    "(aucun détail)": "(không có chi tiết)", "Préparation…": "Đang chuẩn bị…",
    "Build legacy indisponible": "Không có phiên bản cũ",
    "Ce miroir local ne contient que le build « Enhanced ». L'ancien build n'a jamais été récupéré avant d'être supprimé chez le site d'origine.":
      "Bản sao cục bộ chỉ có phiên bản Nâng cao. Phiên bản cũ chưa được tải về trước khi bị gỡ khỏi trang gốc.",
    "Activation de la carte…": "Đang kích hoạt bản đồ…",
    "Le chargement n'aboutit pas": "Tải quá lâu mà không có tiến triển",
    "Plus de deux minutes sans progression. Vérifie que le serveur local tourne (serve_localhost.py, port 8907) puis réessaie. Si le problème persiste, vide le cache Unity ci-dessous.":
      "Đã hơn hai phút mà chưa tải thêm. Hãy kiểm tra máy chủ cục bộ (serve_localhost.py, cổng 8907) rồi thử lại. Nếu vẫn lỗi, hãy xóa bộ nhớ đệm Unity.",
    "Téléchargement du moteur…": "Đang tải bộ máy trò chơi…",
    "Loader illisible": "Không đọc được bộ khởi chạy",
    "reborn-shared.loader.js n'a pas défini createUnityInstance (version en cache corrompue ?). Vide le cache Unity puis réessaie.":
      "reborn-shared.loader.js không khai báo createUnityInstance (có thể bản lưu trong bộ nhớ đệm bị hỏng). Hãy xóa bộ nhớ đệm Unity rồi thử lại.",
    "Initialisation du moteur…": "Đang khởi tạo trò chơi…",
    "Le moteur n'a pas pu démarrer": "Không thể khởi động trò chơi",
    "Loader introuvable": "Không tìm thấy bộ khởi chạy",
    "maps.json illisible — serveur local lancé ?": "Không đọc được maps.json — máy chủ cục bộ đã chạy chưa?",
    "États-Unis": "Hoa Kỳ", "United States": "Hoa Kỳ", "Thailand": "Thái Lan",
    "Spain": "Tây Ban Nha", "China": "Trung Quốc", "Germany": "Đức",
    "Egypt": "Ai Cập", "Subway City": "Thành phố tàu điện ngầm",
    "Denmark": "Đan Mạch", "Greece": "Hy Lạp", "Special": "Đặc biệt",
    "Islande": "Iceland", "United Kingdom": "Vương quốc Anh",
    "Russia": "Nga", "Arctic": "Bắc Cực", "France": "Pháp",
    "Brazil": "Brazil", "South Korea": "Hàn Quốc", "Orbital": "Quỹ đạo",
    "Metropolis": "Đô thị", "Japan": "Nhật Bản", "Ocean": "Đại dương",
    "Italy": "Ý", "Switzerland": "Thụy Sĩ", "Classic": "Cổ điển",
    "Redirection vers la galerie…": "Đang chuyển đến thư viện bản đồ…",
    "continuer": "tiếp tục", "Cartes Reborn · miroir local": "Bản đồ Reborn · bản sao cục bộ",
    "Cronômetro nativo LiveSplit": "Bộ đếm giờ LiveSplit",
    "LiveSplit nativo: clique para opcoes; arraste para mover; bordas ou Shift + arraste para redimensionar; duplo clique reseta.":
      "LiveSplit: nhấp để mở tùy chọn; kéo để di chuyển; kéo cạnh hoặc giữ Shift để đổi kích thước; nhấp đúp để đặt lại.",
    "Cronômetro": "Bộ đếm giờ", "Fechar menu": "Đóng menu",
    "Ações": "Thao tác", "Iniciar / Split": "Bắt đầu / Tách mốc",
    "Resetar": "Đặt lại", "Desfazer Split": "Hoàn tác tách mốc",
    "Pular Split": "Bỏ qua mốc", "Pausar": "Tạm dừng",
    "Focar popup": "Chuyển đến cửa sổ riêng", "Abrir popup": "Mở cửa sổ riêng",
    "Fechar popup": "Đóng cửa sổ riêng", "Básico": "Cơ bản",
    "Ativar cronômetro": "Bật bộ đếm giờ", "Clique alterna": "Nhấp để bật/tắt",
    "Touch inicia/reseta": "Chạm để bắt đầu/đặt lại",
    "Atalhos de teclado": "Phím tắt", "Auto": "Tự động",
    "Modo automático": "Chế độ tự động", "Iniciar partida": "Bắt đầu khi vào màn chơi",
    "Pausar moeda": "Tạm dừng khi nhặt xu", "Pausar morte": "Tạm dừng khi nhân vật chết",
    "Overlay": "Lớp phủ", "Largura": "Chiều rộng", "Altura": "Chiều cao",
    "Opacidade": "Độ mờ", "Permitir redimensionar": "Cho phép đổi kích thước",
    "Mouse atravessa enquanto roda": "Cho chuột xuyên qua khi đang chạy",
    "Render": "Hiển thị", "Formato": "Định dạng", "Precisão": "Độ chính xác",
    "Fundo": "Nền", "Decimais": "Cỡ chữ số thập phân",
    "Deslocamento vertical": "Dịch theo chiều dọc", "Centralizar": "Căn giữa",
    "Gradiente no texto": "Chuyển màu chữ", "Sobrescrever cor": "Ghi đè màu",
    "Aparência": "Giao diện", "Fonte": "Phông chữ", "Tamanho": "Cỡ chữ",
    "Peso": "Độ đậm", "Sombras no texto": "Đổ bóng chữ",
    "Rodando": "Đang chạy", "Parado": "Đã dừng", "Pausado": "Đã tạm dừng",
    "Finalizado": "Đã hoàn thành", "Fundo janela": "Nền cửa sổ",
    "Sombra": "Bóng", "Atalhos": "Phím tắt", "Atraso": "Độ trễ",
    "Prevenir toque duplo": "Chặn nhấn đúp",
    "Pressione uma tecla...": "Nhấn một phím...",
    "Resetar posição": "Đặt lại vị trí",
    "Plain": "Đơn sắc", "Vertical": "Chuyển màu dọc",
    "Horizontal": "Chuyển màu ngang",
    "PlainWithDeltaColor": "Đơn sắc theo chênh lệch",
    "VerticalWithDeltaColor": "Chuyển màu dọc theo chênh lệch",
    "HorizontalWithDeltaColor": "Chuyển màu ngang theo chênh lệch",
    "Popup externo nao esta disponivel neste navegador.":
      "Trình duyệt này không hỗ trợ cửa sổ đếm giờ riêng.",
    "TRO Timer": "Bộ đếm giờ TRO",
    "Afficher ou masquer le chronomètre": "Hiện hoặc ẩn bộ đếm giờ",
    "Chronomètre actif — cliquer pour masquer": "Bộ đếm giờ đang bật — nhấp để ẩn",
    "Chronomètre masqué — cliquer pour afficher": "Bộ đếm giờ đang ẩn — nhấp để hiện",
    "Espace": "Phím cách", "Flèche haut": "Mũi tên lên",
    "Flèche bas": "Mũi tên xuống", "Flèche gauche": "Mũi tên trái",
    "Flèche droite": "Mũi tên phải", "Entrée": "Enter",
    "Changer la touche du pogo": "Đổi phím điều khiển Pogo",
    "Cliquer puis appuyer sur la touche voulue pour le pogo":
      "Nhấp rồi nhấn phím muốn dùng cho Pogo",
    "cliquer pour changer": "nhấp để đổi phím",
    "· cliquer pour changer": "· nhấp để đổi phím",
    "Réparer et recharger": "Sửa lỗi và tải lại",
    "Réparation…": "Đang sửa lỗi…", "Échec du chargement.": "Không thể tải trò chơi.",
    "Le chargement du moteur a échoué (cache du navigateur ?). Clique sur « Réparer » pour effacer les données et recharger.":
      "Không thể tải trò chơi (có thể bộ nhớ đệm bị lỗi). Nhấp « Sửa lỗi và tải lại » để xóa dữ liệu cục bộ rồi tải lại.",
    "Le jeu a planté (données du navigateur peut-être corrompues). Clique sur « Réparer » pour les effacer et recharger.":
      "Trò chơi đã gặp lỗi (có thể dữ liệu trình duyệt bị hỏng). Nhấp « Sửa lỗi và tải lại » để xóa dữ liệu đó rồi tải lại.",
    "Fusion du contenu…": "Đang ghép nội dung…",
    "Démarrage du moteur…": "Đang khởi động trò chơi…",
    "loader introuvable": "Không tìm thấy bộ khởi chạy",
    "≈": "≈"
  };

  function dich(chu) {
    if (ngonNgu !== "vi" || !chu) return chu;
    var s = String(chu), g = s.trim().replace(/\s+/g, " ");
    var dau = (s.match(/^\s*/) || [""])[0], cuoi = (s.match(/\s*$/) || [""])[0];
    function giuKhoangTrang(banMoi) { return dau + banMoi + cuoi; }
    if (Object.prototype.hasOwnProperty.call(banDich, g))
      return giuKhoangTrang(banDich[g]);
    if (/^Add (.+) to favorites$/.test(g)) return giuKhoangTrang("Thêm " + RegExp.$1 + " vào mục yêu thích");
    if (/^Jouer à (.+)$/.test(g)) return giuKhoangTrang("Chơi bản đồ " + RegExp.$1);
    if (/^Carte inconnue : (.+)$/.test(g)) return giuKhoangTrang("Không tìm thấy bản đồ: " + RegExp.$1);
    if (/^Mapear (.+)$/.test(g)) return giuKhoangTrang("Gán phím cho " + dich(RegExp.$1));
    if (/^Limpar (.+)$/.test(g)) return giuKhoangTrang("Xóa phím cho " + dich(RegExp.$1));
    if (/^Chargement de (.+?) \(pogo\)… ≈ (\d+) Mo(.*)$/.test(g))
      return giuKhoangTrang("Đang tải bản đồ " + RegExp.$1 + " (Pogo)… ≈ " + RegExp.$2 + " MB" +
        (RegExp.$3 ? " (lần đầu: 1 đến 2 phút, những lần sau dùng bộ nhớ đệm)" : ""));
    if (/^Chargement… (.*)$/.test(g)) return giuKhoangTrang("Đang tải… " + RegExp.$1);
    if (/^Téléchargement du contenu (.*)$/.test(g)) return giuKhoangTrang("Đang tải nội dung " + RegExp.$1);
    if (/^Le chargement n[’']aboutit pas \(serveur local (.*)$/.test(g))
      return giuKhoangTrang("Tải quá lâu mà chưa xong (máy chủ cục bộ " + RegExp.$1
        .replace("lancé ? build incomplet ?). Réessaie, ou recharge la page.",
                 "đã chạy chưa? Bản build có đủ tệp không?). Hãy thử lại hoặc tải lại trang."));
    if (/^Le fichier (.+) n'a pas pu être chargé\. Le serveur local est-il lancé sur le port 8907 \?$/.test(g))
      return giuKhoangTrang("Không thể tải tệp " + RegExp.$1 + ". Máy chủ cục bộ đã chạy trên cổng 8907 chưa?");
    return chu;
  }

  function dichNut(nut) {
    if (nut.nodeType === 3) {
      if (nut.parentNode && !/^(SCRIPT|STYLE|CODE|PRE|TEXTAREA)$/i.test(nut.parentNode.nodeName)) {
        var moi = dich(nut.nodeValue);
        if (moi !== nut.nodeValue) nut.nodeValue = moi;
      }
      return;
    }
    if (nut.nodeType !== 1 && nut.nodeType !== 9) return;
    if (nut.nodeType === 1) {
      if (/^(SCRIPT|STYLE|CODE|PRE|TEXTAREA)$/i.test(nut.nodeName)) return;
      ["aria-label", "title", "placeholder", "alt", "content"].forEach(function (ten) {
        if (nut.hasAttribute(ten)) {
          var cu = nut.getAttribute(ten), moi = dich(cu);
          if (moi !== cu) nut.setAttribute(ten, moi);
        }
      });
    }
    for (var c = nut.firstChild; c; c = c.nextSibling) dichNut(c);
  }

  function ganBoChon() {
    var cho = document.createElement("label");
    cho.className = "volt-lang-switch";
    var ten = document.createElement("span");
    ten.textContent = "Ngôn ngữ / Language";
    cho.appendChild(ten);
    var select = document.createElement("select");
    select.id = "volt-ngon-ngu";
    select.setAttribute("aria-label", "Chọn ngôn ngữ / Select language");
    [["goc", "Ngôn ngữ gốc / Original"], ["vi", "Tiếng Việt"]].forEach(function (muc) {
      var o = document.createElement("option"); o.value = muc[0]; o.textContent = muc[1]; select.appendChild(o);
    });
    select.value = ngonNgu;
    select.addEventListener("change", function () {
      try { localStorage.setItem(KHOA, select.value); } catch (e) {}
      location.reload();
    });
    cho.appendChild(select);
    var header = document.querySelector("#vue-galerie header");
    if (header) {
      header.appendChild(cho);
      if (ngonNgu === "vi") {
        var viLink = document.createElement("a");
        viLink.href = "/vi/about";
        viLink.textContent = "Tài liệu tiếng Việt";
        viLink.className = "volt-vi-docs";
        var footer = document.querySelector("#vue-galerie footer .bas");
        if (footer) footer.appendChild(viLink);
      }
    }
    else {
      cho.classList.add("volt-lang-pogo");
      document.body.appendChild(cho);
    }
    var st = document.createElement("style");
    st.textContent = ".volt-lang-switch{display:flex;align-items:center;gap:6px;font:12px system-ui,sans-serif;color:#edf0f7;white-space:nowrap}" +
      ".volt-lang-switch select{font:inherit;background:#12161f;color:inherit;border:1px solid #596176;border-radius:6px;padding:5px}" +
      ".volt-lang-pogo{position:fixed;bottom:8px;right:8px;z-index:10001;background:#0a0c11bb;padding:5px;border-radius:6px}" +
      ".volt-vi-docs{margin-left:12px;color:#45c8d6}" +
      "@media(max-width:640px){.volt-lang-switch:not(.volt-lang-pogo) span{display:none}" +
      ".volt-lang-switch:not(.volt-lang-pogo){margin-left:auto}" +
      ".volt-lang-switch select{max-width:142px}}";
    document.head.appendChild(st);
  }

  window.voltLang = { code: ngonNgu, t: dich };
  document.addEventListener("DOMContentLoaded", function () {
    if (ngonNgu === "vi") {
      document.documentElement.lang = "vi";
      dichNut(document.documentElement);
      new MutationObserver(function (danhSach) {
        danhSach.forEach(function (m) {
          if (m.type === "characterData") dichNut(m.target);
          else if (m.type === "attributes") dichNut(m.target);
          else m.addedNodes.forEach(dichNut);
        });
      }).observe(document.documentElement, {
        childList: true, subtree: true, characterData: true,
        attributes: true, attributeFilter: ["aria-label", "title", "placeholder", "alt"]
      });
    }
    ganBoChon();
  });
})();
