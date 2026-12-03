# Loop Crash, Resume & Idempotency Receipt Lab (Offline, Python stdlib)

Thực hành vòng lặp agent có biên tài nguyên (`max_steps`, `max_cost_usd`), **convergence guard**, **sổ biên nhận (receipt ledger)** và **idempotency key** cho công cụ có side effect (`create_ticket`).

## Kịch bản kiểm chứng
```bash
# 1. Xóa state cũ và chạy vòng lặp với lỗi sập ở bước 3
rm -f state.json tickets.json
python3 loop_runner.py --crash-at 3 || true

# 2. Khôi phục từ checkpoint và chạy nốt
python3 loop_runner.py --resume

# 3. Kiểm chứng: đủ 5 ticket, 0 trùng lặp, không vượt ngân sách
python3 loop_runner.py --verify
```
