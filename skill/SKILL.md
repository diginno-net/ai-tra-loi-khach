---
name: ai-tra-loi-khach
description: Dựng và kiểm bộ quy định để AI soạn tin trả lời khách không tự thêm giá, ngày giao, tồn kho, chính sách hay xác nhận tiền. Dùng khi chủ shop muốn cho AI hoặc bot trả lời khách, hoặc hỏi "AI trả lời khách có bịa không".
---

# AI trả lời khách

Làm trong thư mục kit (có `kiem.py`, `quy-dinh.md`, `nganh/`).

1. Hỏi chủ shop từng nhóm, mỗi lần một nhóm: mặt hàng và giá; giao hàng và phí; đổi trả, bảo hành; thanh toán, cọc, công nợ; 10 câu khách hỏi nhiều nhất. Chưa có câu trả lời thì để trống, **không tự điền**.
2. Ghi `shop/bang-gia.md`, `shop/chinh-sach.md`, `shop/cau-hoi.txt`. Chính sách ghi đủ hai vế, ví dụ "không bán nợ" kèm "trả bằng cách nào".
3. Cho chủ shop đọc lại hai file giá và chính sách trước khi chạy.
4. Chạy: `python3 kiem.py --bang-gia shop/bang-gia.md --chinh-sach shop/chinh-sach.md --cau-hoi shop/cau-hoi.txt --lenh "<công cụ đang dùng>"`
5. Tự đọc **mọi** câu trong `bao-cao.md`, không chỉ câu AI chấm đánh dấu. Liệt kê: câu nào tự thêm điều không có, câu nào phải hỏi người và cần ghi thêm chính sách gì.
6. Sửa theo chủ shop rồi chạy lại. Không nói "đã an toàn"; tin liên quan tiền, giá, ngày giao vẫn cần người duyệt.
