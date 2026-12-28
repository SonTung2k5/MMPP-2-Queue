# Handoff: đề tài MMPP-2/M/1/K

Cập nhật ngày 28.12.2026, branch `main` (đã merge `codex/mmpp-queue`).

## Đọc theo thứ tự

1. `CLAUDE.md` (giống `AGENTS.md`): đề tài, yêu cầu bắt buộc, quy tắc khi làm.
2. `docs/superpowers/specs/2026-12-07-mmpp-queue-design.md`: thiết kế đã duyệt.
3. `docs/superpowers/plans/2026-12-21-mmpp-queue.md`: kế hoạch 7 task.
4. `mmpp-queue/README.md`: cài đặt và chạy.
5. `mmpp-queue/results/notes.md`: điểm lệch E2, E5 và lượt chạy bổ sung.
6. `docs/chuan-bi-bao-ve.md`: chuẩn bị bảo vệ, câu hỏi cần hỏi giảng viên (mục 0).

## Trạng thái

- Task 1–6 đã làm: code, dữ liệu thô E0–E5, sáu đồ thị chính và `e5_diagnostic.png`.
- Task 7 (quyển báo cáo) chưa làm.
- E0 và E1 quét ρ đến 1,7 (thêm 1,2–1,7); mọi tải mới đều đạt tiêu chí.
- E2 đã chạy lại với K ∈ {5, 10, 20, 50, 100, 200, 500, 700, 1000}. Kiểm tra loss đã sửa: mất 0 gói khi lý thuyết ≥ 0,1% cho `ok_loss=False`.
- Theo `notes.md`: trễ đạt 75/75 cấu hình. Mất gói có ba điểm không đạt với 10 lượt, đều ở b = 2: E2 tại K = 500, 700 và E5 tại K = 433. Cả ba còn dưới 5% với 50 lượt độc lập. Khoảng tin cậy tại K = 433 vẫn cắt qua 1%, nên chưa xác nhận được ngưỡng mất gói này bằng mô phỏng.
- Rà soát tiến độ của nhóm: `docs/Review/REVIEW_1.0.md` và `.docx`.

## Việc còn lại

1. **Quyển báo cáo.** Hỏi người dùng định dạng, độ dài, mẫu và ngôn ngữ trước khi viết. Đọc toàn văn tài liệu survey trước khi trích dẫn. Bảng số liệu sinh từ CSV.
2. **Đề xuất trong `REVIEW_1.0`, chưa được duyệt:** đưa 100 lượt E5 bổ sung vào `run.py`; xuất xác suất hệ thống đầy; tự sinh bảng K − 1 và K.

## Môi trường

- Máy Ubuntu 22.04: ns-3.47 ở `~/ns-3.47`, venv ở `~/.venvs/mmpp`. Bản cũ ở `/tmp` mất sau khi khởi động lại.
- Trên máy này, `run.py all --jobs 8` (732 lượt) mất 119 giây và cho CSV, hình trùng từng byte khi chạy lại; `hello-simulator` chạy được.
- Máy Windows của chủ repo (`D:\CSKTM`) chưa có Ubuntu WSL2 và Python chưa cài `pytest`. Trên máy này chưa chạy lại test hay ns-3.

## Lưu ý khi làm

- `python mmpp-queue/run.py all` ghi đè CSV trong `results/raw/`. Lệnh này không tạo lại `E2_diagnostic.csv` và `E5_diagnostic.csv`; lệnh tạo nằm trong `notes.md`.
- Hỏi người dùng trước khi `git push`, tải ns-3, hoặc viết quyển báo cáo.
- Commit và pull request không được có co-author hay dòng ghi công cụ AI.
- Repo đang để công khai. Dùng email noreply của GitHub khi commit.
