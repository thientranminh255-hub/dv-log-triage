# dv-log-triage

[English](README.md)

Trợ lý phân loại lỗi (triage) cho xác minh thiết kế số (DV), dùng mô hình ngôn ngữ lớn. Công cụ đọc log mô phỏng,
phân loại **nguyên nhân gốc** của lỗi và gợi ý bước debug tiếp theo.

Đây là dự án học tập, làm song song với việc xác minh UART và AXI4-Lite (SystemVerilog / UVM).

## Ví dụ

```bash
python classify.py logs/uart_baud_mismatch.log --lang vi
```

```json
{
  "category": "baud_rate_mismatch",
  "module": "uart",
  "reason": "Driver gửi dữ liệu ở 115200 baud nhưng monitor lấy mẫu ở 9600 baud.",
  "next_step": "Kiểm tra thanh ghi cấu hình và bộ chia xung của bên truyền và bên nhận."
}
```

## Các nhãn phân loại

| Nhãn | Ý nghĩa |
|---|---|
| `baud_rate_mismatch` | Bên truyền và bên nhận dùng baud rate hoặc hệ số chia khác nhau |
| `address_decode_error` | Truy cập sai địa chỉ hoặc địa chỉ nằm ngoài bản đồ thanh ghi |
| `handshake_timeout` | Bắt tay VALID/READY không bao giờ hoàn tất |
| `fifo_overflow` | Ghi dữ liệu vào FIFO đã đầy hoặc mất dữ liệu |
| `no_error` | Test đạt (chỉ có thông báo info hoặc warning) |
| `other` | Mọi lỗi không có bằng chứng trực tiếp cho các nhãn trên (reset, clock, parity, lỗi biên dịch...) |

## Cách hoạt động

1. Log được gửi tới một mô hình Gemini cùng system prompt định nghĩa từng nhãn.
2. Mô hình phải trả về JSON theo schema cố định (category, module, reason, next_step).
3. `evaluate.py` so nhãn dự đoán với nhãn viết tay và báo độ chính xác.

Prompt yêu cầu tìm nguyên nhân gốc thay vì triệu chứng, và chỉ chọn một nhãn cụ thể khi log có bằng chứng
trực tiếp. Một từ chung chung như "mismatch" không được coi là bằng chứng.

## Cài đặt

```bash
git clone https://github.com/thientranminh255-hub/dv-log-triage.git
cd dv-log-triage
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # rồi điền Gemini API key vào .env
```

## Cách dùng

```bash
python classify.py <file_log>                # phân loại một log
python classify.py <file_log> --lang vi      # giải thích bằng tiếng Việt (nhãn vẫn bằng tiếng Anh)
python evaluate.py                           # độ chính xác trên logs/ với labels.json
python evaluate.py logs_heldout labels_heldout.json
python list_models.py                        # các mô hình key của bạn dùng được
```

Cấu hình trong `.env`: `GEMINI_API_KEY`, `GEMINI_MODEL`, `TRIAGE_LANG` (`en` hoặc `vi`).

## Đánh giá

Toàn bộ log là log **tổng hợp**, viết tay để mô phỏng đầu ra của UVM/SVA.

| Phiên bản prompt | Bộ phát triển (13 log) | Bộ kiểm tra riêng (6 log) | Ghi chú |
|---|---|---|---|
| v1 | 13/13 | 5/6 | `parity_fail.log` bị phân loại thành `baud_rate_mismatch` trong 5/5 lần chạy vì từ "mismatch" bị coi là bằng chứng |
| v2 | 13/13 | 6/6 | Thêm định nghĩa cho từng nhãn và quy tắc bằng chứng trực tiếp |

Mô hình sử dụng: `gemini-3.5-flash-lite`, đánh giá ngày `2026-12-13`.

Các mô hình khác đã thử trên 5 log đầu: `gemini-3.5-flash-lite`, `gemini-3.8-flash`,
`gemini-4-hydrogen` đều đạt 5/5.

## Hạn chế

- Toàn bộ log là log tổng hợp và ngắn. Đầu ra thật của simulator (Questa, VCS, Vivado) nhiễu hơn và chưa được thử.
- Bộ kiểm tra riêng đã được xem trước khi viết prompt v2, nên kết quả v2 trên bộ này **không phải ước lượng khách quan**.
- Chỉ có 6 nhãn và tổng cộng 19 log, nên các con số độ chính xác có độ bất định lớn.
- Nhãn do một người viết; một số log mơ hồ (ví dụ lỗi clock gating có thể giống handshake timeout).

## Kế hoạch

- [ ] Thêm log từ testbench UART / AXI4-Lite thật với lỗi được cài cố ý
- [ ] Tạo bộ kiểm tra riêng mới sau khi đã chốt prompt
- [ ] So sánh các mô hình về chi phí, độ trễ và độ chính xác
- [ ] Chỉ trích xuất các dòng lỗi liên quan với log rất dài