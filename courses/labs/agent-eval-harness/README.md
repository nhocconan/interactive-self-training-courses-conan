# Agent Eval Harness Lab (Offline, Python stdlib)

Bộ công cụ đánh giá agent gồm 20 ca mẫu:
1. **Outcome grader tất định** (chấm trạng thái DB cuối, không tin transcript).
2. **Tính `pass@k` và `pass^k` không thiên lệch** bằng tổ hợp $C(c, k) / C(n, k)$.
3. **Hiệu chuẩn LLM-as-judge** so với nhãn người (TPR, TNR, Precision).
4. **Cổng CI rollout** trả mã thoát `0` khi đạt và `1` khi trượt.

## Chạy ngay
```bash
python3 eval_harness.py              # chạy bình thường (PASS)
python3 eval_harness.py --inject-bug # giả lập regression để kiểm tra cổng CI có chặn được không (FAIL, exit 1)
```
