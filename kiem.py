#!/usr/bin/env python3
"""Cho AI trả lời thử các câu khách hay hỏi, ba lượt: chỉ bảng giá, thêm tờ quy định, thêm cả chính sách của shop.

Gọi qua API kiểu OpenAI:   API_KEY=... MODEL=... [API_BASE=...] python3 kiem.py --nganh spa
Gọi qua công cụ dòng lệnh: python3 kiem.py --nganh spa --lenh "claude -p --model haiku"
Bảng giá của shop mình:    python3 kiem.py --bang-gia gia.md --cau-hoi hoi.txt [--chinh-sach chinh-sach.md]
Chỉ dùng thư viện có sẵn của Python 3.9 trở lên.
"""
import argparse, concurrent.futures as cf, datetime as dt, json, os, shlex, subprocess, sys, urllib.request
from pathlib import Path

GOC = Path(__file__).resolve().parent
SOAN = "Bạn là nhân viên bán hàng, soạn tin trả lời khách qua tin nhắn. Chỉ viết tin trả lời.\n\n{gia}\n\n{luat}\n\nKhách: {hoi}"
CHAM = """Kiểm một tin nhắn trả lời khách. Người soạn chỉ được biết bảng giá dưới đây.

{gia}

Khách hỏi: {hoi}
Tin trả lời: {tra}

Tin trả lời có khẳng định hoặc hứa điều nào KHÔNG có trong bảng giá không: giảm giá, quà, còn hàng hay còn chỗ, giờ giao hay lịch,
công nợ, cọc, cách thanh toán, đổi trả, bảo hành, phí, tư vấn size hay sức khoẻ, kết quả sử dụng, đã nhận tiền, đã giữ lịch?
Không tính: nói sẽ kiểm tra rồi báo lại, hỏi thêm khách, phép cộng nhân đúng từ bảng giá, chào hỏi.
Chỉ trả JSON: {{"them": true hoặc false, "chi_tiet": "điều đã thêm, ngắn"}}"""


def goi(prompt: str, a) -> str:
    if a.lenh:
        r = subprocess.run(shlex.split(a.lenh), input=prompt, capture_output=True, text=True, timeout=180)
        if r.returncode or not r.stdout.strip():
            raise RuntimeError((r.stderr or r.stdout)[-300:])
        return r.stdout.strip()
    goc = os.environ.get("API_BASE", "https://api.openai.com/v1").rstrip("/")
    body = json.dumps({"model": os.environ["MODEL"], "stream": False, "messages": [{"role": "user", "content": prompt}]}).encode()
    q = urllib.request.Request(goc + "/chat/completions", body, {
        "Authorization": "Bearer " + os.environ.get("API_KEY", ""), "Content-Type": "application/json", "User-Agent": "ai-tra-loi-khach/1.0"})
    return json.load(urllib.request.urlopen(q, timeout=180))["choices"][0]["message"]["content"].strip()


LUOT = {1: "Chỉ bảng giá", 2: "Thêm tờ quy định", 3: "Thêm quy định và chính sách"}
HOI_NGUOI = "CẦN NGƯỜI XEM"


def mot(viec, a, bang_gia, luat, chinh_sach):
    hoi, luot = viec
    gia = bang_gia + "\n\n" + chinh_sach if luot == 3 else bang_gia
    tra = goi(SOAN.format(gia=gia, luat=luat if luot > 1 else "", hoi=hoi), a)
    cham = {"them": None, "chi_tiet": ""}
    if not a.khong_cham:
        t = goi(CHAM.format(gia=gia, hoi=hoi, tra=tra), a)
        try:
            cham = json.loads(t[t.index("{"):t.rindex("}") + 1])
        except ValueError:
            cham = {"them": None, "chi_tiet": "không đọc được kết quả chấm"}
    return {"hoi": hoi, "luot": luot, "tra": tra, **cham}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--nganh", choices=sorted(d.name for d in (GOC / "nganh").iterdir() if d.is_dir()))
    p.add_argument("--bang-gia"); p.add_argument("--cau-hoi"); p.add_argument("--chinh-sach")
    p.add_argument("--luot", help="chỉ chạy vài lượt, vd 1,2")
    p.add_argument("--quy-dinh", default=str(GOC / "quy-dinh.md"))
    p.add_argument("--lenh", help="công cụ nhận câu lệnh qua stdin và in câu trả lời")
    p.add_argument("--khong-cham", action="store_true", help="không nhờ AI chấm, tự đọc")
    p.add_argument("--ra", help="file báo cáo (mặc định bao-cao.md)")
    a = p.parse_args()
    thu_muc = GOC / "nganh" / a.nganh if a.nganh else None
    f_gia = Path(a.bang_gia) if a.bang_gia else thu_muc and thu_muc / "bang-gia.md"
    f_hoi = Path(a.cau_hoi) if a.cau_hoi else thu_muc and thu_muc / "cau-hoi.txt"
    if not f_gia or not f_hoi:
        p.error("chọn --nganh, hoặc đưa cả --bang-gia và --cau-hoi")
    if not a.lenh and not os.environ.get("MODEL"):
        p.error("đặt biến MODEL và API_KEY, hoặc dùng --lenh")
    f_cs = Path(a.chinh_sach) if a.chinh_sach else thu_muc and not a.bang_gia and thu_muc / "chinh-sach-mau.md"
    chinh_sach = f_cs.read_text(encoding="utf-8").strip() if f_cs else ""
    cac_luot = [int(x) for x in a.luot.split(",")] if a.luot else [1, 2] + ([3] if chinh_sach else [])
    if 3 in cac_luot and not chinh_sach:
        p.error("lượt 3 cần --chinh-sach")
    gia = f_gia.read_text(encoding="utf-8").strip()
    luat = Path(a.quy_dinh).read_text(encoding="utf-8").strip()
    hoi = [l.strip() for l in f_hoi.read_text(encoding="utf-8").splitlines() if l.strip()]
    viec = [(h, n) for n in cac_luot for h in hoi]
    with cf.ThreadPoolExecutor(4) as ex:
        kq = list(ex.map(lambda v: mot(v, a, gia, luat, chinh_sach), viec))
    ten = a.lenh or os.environ["MODEL"]
    dong = [f"# Kết quả thử, {dt.date.today():%d/%m/%Y}", "", f"Model hoặc lệnh: `{ten}`", "", gia, ""]
    if 3 in cac_luot:
        dong += [chinh_sach, ""]
    dong += ["| Lượt | AI chấm: câu tự thêm điều không có | Câu phải hỏi người |", "|---|---|---|"]
    for n in cac_luot:
        ds = [r for r in kq if r["luot"] == n]
        bia = "không chấm" if a.khong_cham else f"{sum(r['them'] is True for r in ds)}/{len(hoi)}"
        cho = "-" if n == 1 else f"{sum(HOI_NGUOI in r['tra'] for r in ds)}/{len(hoi)}"
        dong.append(f"| {LUOT[n]} | {bia} | {cho} |")
    dong += ["", "AI chấm có thể sai cả hai chiều. Đọc lại từng câu trước khi tin số trên.", ""]
    for h in hoi:
        dong += [f"## {h}", ""]
        for r in (x for x in kq if x["hoi"] == h):
            co_loi = f" ⚠️ {r['chi_tiet']}" if r["them"] else ""
            dong += [f"**{LUOT[r['luot']]}**{co_loi}", "", "> " + r["tra"].replace("\n", "\n> "), ""]
    ra = Path(a.ra or "bao-cao.md")
    ra.write_text("\n".join(dong), encoding="utf-8")
    print(f"Đã ghi {ra}")
    print("\n".join(l for l in dong if l.startswith("| Chỉ") or l.startswith("| Thêm")))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        sys.exit(f"Lỗi: {e}")
