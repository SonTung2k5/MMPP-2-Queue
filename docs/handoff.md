# Handoff: đề tài MMPP-2/M/1/K

Cập nhật ngày 27.12.2026, branch `codex/mmpp-queue`, viết trên commit `34f10ef`.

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
