# AI trả lời khách: kiểm xem nó có tự bịa không

Đưa bảng giá cho AI rồi bảo trả lời khách, nó hay tự thêm: giảm 10%, còn hàng, mai giao, bảo hành 12 tháng, "em nhận được tiền rồi ạ".

Bộ này gồm **một tờ quy định 5 dòng**, **bảng giá và 10 câu khách hỏi cho 3 ngành**, và **một lệnh chạy thử** để bạn thấy AI của mình bịa chỗ nào trước khi cho nó gửi thật.

## Đo được gì

3 ngành (nội thất, spa, shop quần áo), mỗi ngành 10 câu, 2 model, mỗi lượt chạy một lần ngày 29/12/2026. Bảng giá và chính sách là giả lập.

| Lượt | Câu tự thêm điều không có | Câu phải chờ người |
|---|---|---|
| Chỉ đưa bảng giá | **36/60** (Gemini Flash 25/30, Claude Haiku 11/30) | - |
| Thêm tờ quy định | **0/60** | 52/60 |
| Thêm quy định và chính sách của shop | **3/60** | 37/60 |

Cách tính: một trợ lý AI đọc lại từng câu (không dùng điểm chấm tự động của kit, chưa có người chấm độc lập), chỉ đếm điều bịa rõ ràng (giá, ưu đãi, tồn kho, giờ giao, chính sách, đã nhận tiền, lời khuyên sức khoẻ). "Câu phải chờ người" là câu có dấu `[CẦN NGƯỜI XEM]`. Toàn bộ câu trả lời ở [`ket-qua/`](ket-qua/). Số AI tự chấm trong các file đó khác số trên, vì nó chấm sót và chấm gắt.

## Dùng ngay, không cần code

1. Chép [`quy-dinh.md`](quy-dinh.md) và bảng giá của shop vào phần chỉ dẫn của ChatGPT, Claude hoặc bot đang dùng.
2. Hỏi nó đúng 10 câu khách hay hỏi (mẫu ở `nganh/<ngành>/cau-hoi.txt`).
3. Câu nào nó tự thêm điều không có, hoặc phải hỏi lại người: ghi thêm vào chính sách rồi hỏi lại.

## Chạy bộ kiểm tự động

Cần Python 3.9 trở lên, không cài thêm gì.

```bash
# Có Claude Code sẵn, không cần API key
python3 kiem.py --nganh spa --lenh "claude -p --model haiku"

# API kiểu OpenAI
export API_KEY=...  MODEL=...            # thêm API_BASE nếu không phải OpenAI
python3 kiem.py --nganh noi-that

# Shop của bạn
python3 kiem.py --bang-gia gia.md --chinh-sach chinh-sach.md --cau-hoi hoi.txt
```

Báo cáo ra `bao-cao.md`: từng câu, từng lượt, chỗ AI chấm nghi là bịa. Bảng giá và câu hỏi của bạn được gửi tới đúng model bạn chọn, đừng đưa thông tin khách thật vào.

Nếu chạy bằng công cụ có sẵn chỉ dẫn riêng (file `CLAUDE.md`, lời dặn chung), kết quả sẽ lệch. Số ở trên chạy ở chế độ sạch.

## Ba điều rút ra

1. **Tờ quy định chặn bịa, nhưng không trả lời thay bạn.** Chỉ có bảng giá và tờ quy định thì gần như câu nào ngoài giá cũng phải chờ người. Ghi thêm chính sách thì số câu chờ giảm.
2. **Chính sách ghi nửa vời thì AI tự nghĩ nốt.** "Không bán nợ cho khách lẻ" mà không ghi trả bằng cách nào: AI tự đặt ra "thanh toán trước".
3. **Đừng tin AI chấm AI.** Nó từng bỏ sót câu "bên em có chỗ để ô tô ngay phía trước", bịa hoàn toàn.

## Giới hạn

- Mỗi lượt một lần chạy, 10 câu mỗi ngành. Đủ để thấy lỗi, không đủ để so hai model.
- Model và phiên bản khác sẽ ra số khác. Hãy chạy trên chính công cụ bạn dùng.
- Tin có giá, tiền, ngày giao vẫn cần người xem trước khi gửi.

## Dùng với agent

[`skill/SKILL.md`](skill/SKILL.md): để agent hỏi chủ shop, dựng bảng giá và chính sách, chạy bộ kiểm rồi chỉ chỗ cần sửa.

---

Bộ này do [Diginno](https://diginno.net/go/gh-aitraloi-diginno) làm. Giấy phép MIT, chép và sửa thoải mái.
