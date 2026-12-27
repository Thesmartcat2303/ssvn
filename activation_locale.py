"""Kích hoạt hoàn toàn cục bộ cho trình chơi Reborn (tavvkkj / voltmaps).

Xử lý POST /reborn-api/v1/activate mà không cần mạng:

- gói nội dung (protectedContentEnvelope) được lấy lại từ phản hồi gần nhất
  của cùng bản đồ trong bộ nhớ đệm trên đĩa. Gói được mã hóa cho bước bắt tay
  ECDH P-256 *cố định* của service worker (raw/cle_ec_fixe.json), nên vẫn
  giải mã được ở mọi phiên;
- token kích hoạt (JWT EdDSA) được dựng lại với nonce Unity của yêu cầu hiện
  tại, rồi ký bằng khóa cục bộ (cle_activation.json).

Các chế độ (biến MODE_ACTIVATION, dùng khi chẩn đoán):
  rejoue  → gửi nguyên token trong bộ nhớ đệm (nonce/exp ban đầu)
  nonce   → dựng lại token nhưng chữ ký KHÔNG hợp lệ (kiểm tra máy khách có
            thật sự xác minh chữ ký Ed25519 không)
  forge   → dựng lại token và ký bằng khóa cục bộ (chế độ bình thường)
"""
import base64
import json
import os
import time

DOSSIER = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(DOSSIER, "cache")
FICHIER_CLE = os.path.join(DOSSIER, "cle_activation.json")

MODE = os.environ.get("MODE_ACTIVATION", "rejoue")  # rejoue | forge | nonce (chẩn đoán)

_index = None


def _b64url(brut: bytes) -> str:
    return base64.urlsafe_b64encode(brut).rstrip(b"=").decode("ascii")


def _b64url_decode(txt: str) -> bytes:
    return base64.urlsafe_b64decode(txt + "=" * ((4 - len(txt) % 4) % 4))


def _charger_index():
    """Ánh xạ slug đến phản hồi activate mới nhất trong bộ nhớ đệm trên đĩa."""
    global _index
    if _index is not None:
        return _index
    _index = {}
    if os.path.isdir(CACHE):
        for nom in os.listdir(CACHE):
            if not nom.startswith("reborn-api_v1_activate") or nom.endswith(".type"):
                continue
            chemin = os.path.join(CACHE, nom)
            try:
                with open(chemin, encoding="utf-8") as f:
                    d = json.load(f)
            except Exception:
                continue
            mtime = os.path.getmtime(chemin)
            for s in {d.get("slug"), d.get("routeSlug"), d.get("contentSlug")}:
                if not s:
                    continue
                if s not in _index or mtime > _index[s][0]:
                    _index[s] = (mtime, d)
    return _index


def _generer_cle():
    """Tạo cặp khóa Ed25519 cục bộ nếu chưa có; trả về {privee, publique}."""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    cle = Ed25519PrivateKey.generate()
    jeu = {"privee": _b64url(cle.private_bytes_raw()),
           "publique": _b64url(cle.public_key().public_bytes_raw()),
           "kid": "tvk-20260813-1",   # Cùng kid với nguồn (máy khách kiểm tra).
           "note": "khóa cục bộ — khóa công khai tương ứng đã được chỉnh trong reborn-shared.data.br"}
    with open(FICHIER_CLE, "w") as f:
        json.dump(jeu, f, indent=1)
    return jeu


def _cle_signature():
    if os.path.isfile(FICHIER_CLE):
        with open(FICHIER_CLE) as f:
            return json.load(f)
    return _generer_cle()


def _signer(privee_b64: str, message: bytes) -> bytes:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import load_der_private_key
    brut = _b64url_decode(privee_b64)
    # Không dùng hạt giống PKCS#8; dựng lại từ hạt giống thô 32 byte.
    cle = Ed25519PrivateKey.from_private_bytes(brut)
    return cle.sign(message)


def _token_reconstruit(template: dict, nonce_unity: str, signer: bool) -> str:
    parties = template["activationToken"].split(".")
    entete, charge = json.loads(_b64url_decode(parties[0])), json.loads(_b64url_decode(parties[1]))
    maintenant = int(time.time())
    charge["unityNonce"] = nonce_unity
    charge["origin"] = "https://tavvkkj.xyz"
    charge["iat"] = maintenant
    # TTL ngắn như phía nguồn (90 giây). Công cụ không kiểm tra lại hạn dùng
    # trong lúc chơi (đã quan sát các phiên trực tuyến kéo dài nhiều giờ),
    # nhưng TTL quá dài (+10 năm) làm bước kiểm tra claim thất bại.
    ttl = int(os.environ.get("TTL_JETON", "120"))
    charge["exp"] = maintenant + ttl
    message = _b64url(json.dumps(entete, separators=(",", ":")).encode()).encode() + b"." + \
        _b64url(json.dumps(charge, separators=(",", ":")).encode()).encode()
    if not signer:
        return (message + b"." + parties[2]).decode("ascii")
    cle = _cle_signature()
    signature = _b64url(_signer(cle["privee"], message))
    return (message + b"." + signature.encode("ascii")).decode("ascii")


def activer(corps: bytes):
    """Điểm vào của máy chủ: nội dung POST activate → (mã trạng thái, JSON, kiểu nội dung)."""
    try:
        requete = json.loads(corps or b"{}")
    except Exception:
        return 400, '{"erreur":"nội dung yêu cầu không hợp lệ"}'.encode("utf-8"), "application/json"
    slug = requete.get("slug") or requete.get("contentSlug") or ""
    nonce = str(requete.get("unityNonce") or "")
    index = _charger_index()
    entree = index.get(slug) or index.get(slug.replace("-reborn$", "")) or index.get(requete.get("contentSlug") or "")
    if not entree:
        return 404, json.dumps({"erreur": "không có phản hồi activate trong bộ nhớ đệm cho " + slug}, ensure_ascii=False).encode(), "application/json"
    template = entree[1]
    reponse = dict(template)
    # Đánh dấu biên nhận là chính thức; thiếu các trường này thì công cụ hiện
    # hộp thoại « Trang không chính thức » (IsOfficialReceipt / HostMatchesOfficial).
    reponse["officialReceipt"] = True
    reponse["isOfficialReceipt"] = True
    reponse["hostMatchesOfficial"] = True

    if MODE == "rejoue":
        pass                                   # Giữ nguyên token ban đầu.
    else:
        signer = (MODE == "forge")
        token = _token_reconstruit(template, nonce, signer)
        # Chép các trường trong payload vào phản hồi (khớp cấp cao nhất ↔ token).
        charge = json.loads(_b64url_decode(token.split(".")[1]))
        reponse["activationToken"] = token
        for champ in ("unityNonce", "iat", "exp", "origin"):
            if champ in charge:
                reponse[champ] = charge[champ]

    return 200, json.dumps(reponse, separators=(",", ":")).encode(), "application/json"
