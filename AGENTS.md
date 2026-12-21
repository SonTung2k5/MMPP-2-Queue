# CSKTM: đề tài môn Fundamentals of Data Communications (HUST)

## Đề tài

Hàng đợi hữu hạn với nguồn đến bùng nổ (MMPP-2/M/1/K), mô phỏng bằng ns-3.
Câu hỏi: ở cùng tải ρ, nguồn càng bùng nổ thì mất gói và trễ tăng bao nhiêu so với M/M/1/K?
Buffer phải lớn thêm bao nhiêu để giữ cùng mức mất gói?

Sản phẩm nộp (yêu cầu của project), phải có đủ ba:
1. Quyển báo cáo (survey, mô hình, giải thích). Định dạng và độ dài chưa rõ, hỏi trước khi viết.
2. Code chạy thí nghiệm, tái lập được.
3. Kết quả thí nghiệm/mô phỏng: dữ liệu thô và đồ thị.
Trạng thái (2026-12-21): thiết kế đã duyệt, đang thực hiện.

## Directory

```
CLAUDE.md, AGENTS.md                           cùng nội dung, sửa cả hai
mmpp-queue/                                   code, hướng dẫn, kết quả
docs/
  01-Introduction.pdf
  02-System modeling-Random processes.pdf
  03-Queueing Theory.pdf                       lý thuyết nền của đề tài
  04-Routing.pdf, 04-DinhTuyen.pdf             định tuyến, ngoài phạm vi
  CSKTM_Assignment_Lương-Sơn-Tùng.pdf          bài tập M/M/∞
  Modeling and Analysis of Stochastic Systems 2nd Edition Kulkarni.pdf
  superpowers/plans/2026-12-21-mmpp-queue.md         kế hoạch triển khai
  superpowers/specs/2026-12-07-mmpp-queue-design.md   thiết kế, đọc trước khi làm
```

## Lưu ý

- Môi trường lớp: Ubuntu, ns-3 (CMake, C++). Workspace hiện chạy Ubuntu 22.04. Trên Windows có thể dùng Ubuntu WSL2.
- Thư mục là Git repo.
- `OnOffApplication` của ns-3 phát tốc độ không đổi trong pha ON, không phải MMPP.
- K gồm cả gói đang phục vụ, nên `DropTailQueue` `MaxSize` = K − 1 gói.
- Với MMPP, xác suất mất gói P = Σj λj·π(K, j) / λ̄, không phải xác suất hàng đợi đầy.
- Chạy Poisson (b = 1) khớp công thức M/M/1/K trước, rồi mới chạy MMPP.
- Đơn vị: goodput Mbps, one-way delay ms, queue occupancy packets, loss %.
- Trích dẫn trong survey mới dựa trên kết quả tìm kiếm, phải đọc toàn văn trước khi dùng.
