# Handoff: đề tài MMPP-2/M/1/K

Cập nhật ngày 28.12.2026, branch `codex/mmpp-queue`, viết trên commit `85a8dc1`.

## Đọc theo thứ tự

1. `CLAUDE.md` (giống `AGENTS.md`): đề tài, yêu cầu bắt buộc, quy tắc khi làm.
2. `docs/superpowers/specs/2026-12-07-mmpp-queue-design.md`: thiết kế đã duyệt.
3. `docs/superpowers/plans/2026-12-21-mmpp-queue.md`: kế hoạch 7 task.
4. `mmpp-queue/README.md`: cài đặt và chạy.
5. `mmpp-queue/results/notes.md`: điểm lệch E5 và lượt chạy bổ sung.
6. `docs/chuan-bi-bao-ve.md`: chuẩn bị bảo vệ, câu hỏi cần hỏi giảng viên (mục 0).

## Trạng thái

- Task 1–6 đã làm: code, dữ liệu thô E0–E5, sáu đồ thị.
- Task 7 (quyển báo cáo) chưa làm.
- Theo `notes.md`: trễ đạt 45/45 cấu hình. Mất gói chỉ có một điểm không đạt: E5, b = 2, K = 433, lệch 9,75% với 10 lượt, còn 1,71% với 50 lượt độc lập. Khoảng tin cậy vẫn cắt qua 1%, nên chưa xác nhận được ngưỡng mất gói này bằng mô phỏng.
- `origin/main` hơn branch này 2 commit, thêm `docs/Review/REVIEW_1.0.md` và `.docx` (rà soát tiến độ). Chưa merge. Đọc bằng `git show origin/main:docs/Review/REVIEW_1.0.md`.

## Việc tiếp theo: chạy lại E2 với K lớn hơn (chưa làm)

Lý do: K = 100 chưa phải giới hạn của b = 1,5 và b = 2. Tại K = 100, mất gói còn 0,80% (b = 1,5) và 11,99% (b = 2).

Đề xuất: giữ ρ = 0,8, τ = 100, b ∈ {1, 1,5, 2}, và thử thêm K = 200, 500, 700, 1000. Dải K mới là {5, 10, 20, 50, 100, 200, 500, 700, 1000}.

Cần sửa:

- `mmpp-queue/run.py`: dải K của E2 trong `sweep_points`.
- `mmpp-queue/test_run.py`: `test_sweep_sizes`, E2 từ 15 thành 27 điểm.
- `mmpp-queue/README.md`: tổng số lượt từ 432 thành 552.
- Spec (bảng thí nghiệm, dòng E2) và plan (Task 4): ghi dải K mới.
- `mmpp-queue/plot.py`: kiểm tra nhãn trục K của `e2_buffer.png`, vì 500, 700, 1000 có thể chồng nhau trên trục log.

Chạy lại (270 lượt, ghi đè `results/raw/E2.csv`):

```bash
python mmpp-queue/run.py E2 --jobs 8
python mmpp-queue/analyze.py
python mmpp-queue/plot.py
```

Lưu ý khi đọc kết quả:

- Làm mục 1 của "Việc còn lại" trước. K lớn dễ cho ra lượt mất 0 gói.
- Khi mất gói lý thuyết dưới 0,1%, tiêu chí 5% cho mất gói không áp dụng.
- Với b = 2 và K lớn, gói mất tập trung thành từng đợt, nên 10 lượt có thể lệch quá 5% như E5 tại K = 433. Khi đó thêm lượt độc lập và ghi nguyên nhân, không nới tiêu chí.

## Việc còn lại

1. **Sửa kiểm tra loss** (`mmpp-queue/analyze.py` dòng 49). Khi mô phỏng mất 0 gói mà mất gói lý thuyết ≥ 0,1%, `ok_loss` đang là `None`. Spec yêu cầu sai số ≤ 5% khi P ≥ 0,1%, nên trường hợp này phải là `False`. Plan (Task 5, Step 1) và `test_compare_skips_rare_loss` đang quy định ngược lại, phải sửa cả test. Theo `REVIEW_1.0`, dữ liệu hiện có không bị ảnh hưởng.
2. **Quyển báo cáo.** Hỏi người dùng định dạng, độ dài, mẫu và ngôn ngữ trước khi viết. Đọc toàn văn tài liệu survey trước khi trích dẫn. Bảng số liệu sinh từ CSV.
3. **Máy demo.** Chạy `hello-simulator`, chạy lại E4 và so checksum (lệnh ở README, mục 5), đo thời gian chạy.
4. **Đề xuất trong `REVIEW_1.0`, chưa được duyệt:** đưa 100 lượt E5 bổ sung vào `run.py`; xuất xác suất hệ thống đầy; tự sinh bảng K − 1 và K.

## Môi trường

- Kết quả hiện có được tạo bằng ns-3.47 trên Ubuntu 22.04. Plan ghi ns-3 và venv của lần chạy đó ở `/tmp/ns-3.47` và `/tmp/mmpp-venv`, là đường dẫn tạm nên có thể không còn.
- Máy Windows của chủ repo (`D:\CSKTM`) chưa có Ubuntu WSL2 và Python chưa cài `pytest`. Trên máy này chưa chạy lại test hay ns-3.

## Lưu ý khi làm

- `python mmpp-queue/run.py all` ghi đè CSV trong `results/raw/`. Lệnh này không tạo lại `E5_diagnostic.csv`; lệnh tạo nằm trong `notes.md`.
- Hỏi người dùng trước khi `git push`, tải ns-3, hoặc viết quyển báo cáo.
- Commit và pull request không được có co-author hay dòng ghi công cụ AI.
- Repo đang để công khai. Dùng email noreply của GitHub khi commit.
