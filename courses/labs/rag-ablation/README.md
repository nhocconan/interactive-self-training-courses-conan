# RAG Ablation Lab (Offline, Python stdlib)

Chạy thử nghiệm ablation giữa **Vector-only (mô phỏng)**, **BM25 (lexical)** và **Hybrid RRF + Tenant ACL filter** trên cùng một bộ `qrels` cố định (15 truy vấn, 30 đoạn tài liệu, 2 tenant).

## Chạy ngay
```bash
python3 ablate.py
```

Kết quả in ra `Recall@3`, `MRR` và số ca rò rỉ tenant (`ACL leaks`, bắt buộc = `0`).

## Tự mở rộng
- Sửa hằng số `RRF_K = 60` hoặc `BM25_K1 / BM25_B` trong `ablate.py` và so sánh `MRR`.
- Thêm 1 truy vấn có mã lỗi / tên riêng vào `qrels.json` và quan sát sự khác biệt giữa vector và lexical.
