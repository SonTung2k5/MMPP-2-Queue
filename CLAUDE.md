# CSKTM: đề tài môn Fundamentals of Data Communications (HUST)

## Đề tài

Hàng đợi hữu hạn với nguồn đến bùng nổ (MMPP-2/M/1/K), mô phỏng bằng ns-3.
Câu hỏi: ở cùng tải ρ, nguồn càng bùng nổ thì mất gói và trễ tăng bao nhiêu so với M/M/1/K?
Buffer phải lớn thêm bao nhiêu để giữ cùng mức mất gói?

Sản phẩm nộp (yêu cầu của project), phải có đủ ba:
1. Quyển báo cáo (survey, mô hình, giải thích). Định dạng và độ dài chưa rõ, hỏi trước khi viết.
2. Code chạy thí nghiệm, tái lập được.
3. Kết quả thí nghiệm/mô phỏng: dữ liệu thô và đồ thị.
Trạng thái (2026-12-21): thiết kế đã duyệt (theo plan), đã có plan, chưa có code.

## Yêu cầu bắt buộc (slide của lớp, ảnh trong `captured/`)

- Nộp: code tái lập được, dữ liệu thô, đồ thị, phần giải thích.
- Đề tài hàng đợi phải có: quét tải (load sweep), trace hàng đợi, so sánh với lý thuyết.
- Môi trường: Ubuntu, ns-3 (CMake, C++), Python 3.
- Đơn vị: goodput Mbps, RTT và one-way delay ms, queue occupancy packets (chỉ gói đang chờ, là Nq), loss % (gói không đến / gói đã phát).

## Quy tắc khi làm (Claude và Codex)

- Đọc spec và plan trước khi code. Không tự mở rộng ngoài phạm vi spec; phần mở rộng ở `docs/chuan-bi-bao-ve.md` mục 3.2 phải được người dùng đồng ý.
- Mọi số liệu và đồ thị trong báo cáo sinh từ dữ liệu thô, không nhập tay, không bịa. Lệch lý thuyết thì ghi nguyên nhân, không sửa số hay nới tiêu chí.
- Đạt: lý thuyết b = 1 khớp công thức đóng (< 1e-9); E0 đạt trước mọi thí nghiệm khác; sai số ns-3 ≤ 5% cho trễ, và cho mất gói khi P ≥ 0.1%.
- Một lệnh chạy lại được toàn bộ; cùng `RngRun` cho cùng kết quả.
- Người dùng phải bảo vệ bài: code đơn giản, giải thích được lý do của từng quyết định.
- Hỏi người dùng trước khi: viết quyển báo cáo (định dạng, độ dài), tải ns-3, `git push`.
- Không được thêm co-author vào commit hay pull request: không có dòng `Co-Authored-By`, "Generated with ..." hay link phiên làm việc của AI.
- Không sao chép repo MMPP-2 có sẵn (link trong spec, mục 2).

## Chưa rõ, cần hỏi giảng viên

Hình thức và ngày bảo vệ; có bắt buộc mạng hàng đợi, propagation delay, lỗi gói/bit không; có hỏi định tuyến và flow control không. Danh sách đầy đủ ở `docs/chuan-bi-bao-ve.md` mục 0.

## Directory

```
CLAUDE.md, AGENTS.md                           cùng nội dung, sửa cả hai
docs/
  01-Introduction.pdf
  02-System modeling-Random processes.pdf
  03-Queueing Theory.pdf                       lý thuyết nền của đề tài
  04-Routing.pdf, 04-DinhTuyen.pdf             định tuyến, ngoài phạm vi
  CSKTM_Assignment_Lương-Sơn-Tùng.pdf          bài tập M/M/∞
  Modeling and Analysis of Stochastic Systems 2nd Edition Kulkarni.pdf
  superpowers/specs/2026-12-07-mmpp-queue-design.md   thiết kế, đọc trước khi làm
  superpowers/plans/2026-12-21-mmpp-queue.md          kế hoạch thực hiện
  chuan-bi-bao-ve.md                                  cần học, làm, hiểu để bảo vệ
captured/                                             ảnh slide yêu cầu project
```

## Lưu ý

- Máy hiện tại (2026-12-21): Ubuntu 22.04 chạy trực tiếp, Python 3.10, g++ 11.4; chưa thấy ns-3, cmake, numpy. Đường dẫn `D:\...` và WSL trong plan/spec là của máy Windows cũ.
- Thư mục là git repo. Plan ghi repo công khai.
- `OnOffApplication` của ns-3 phát tốc độ không đổi trong pha ON, không phải MMPP.
- K gồm cả gói đang phục vụ, nên `DropTailQueue` `MaxSize` = K − 1 gói.
- Với MMPP, xác suất mất gói P = Σj λj·π(K, j) / λ̄, không phải xác suất hàng đợi đầy.
- Chạy Poisson (b = 1) khớp công thức M/M/1/K trước, rồi mới chạy MMPP.
- Slide 03, trang 42: công thức (3.68) và (3.70) sai. Khi ρ = 1: Nq = K(K−1)/(2(K+1)), Tq = (K−1)/(2λ).
- Trích dẫn trong survey mới dựa trên kết quả tìm kiếm, phải đọc toàn văn trước khi dùng.
