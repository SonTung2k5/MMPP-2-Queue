# REVIEW_1.0

## Tiến độ đề tài MMPP-2/M/1/K

*Fundamentals of Data Communications   /   HUST   /   21.12.2026   /   main · 34f10ef* · [Tải bản Word](REVIEW_1.0.docx)

Nhóm đã có code, dữ liệu thô và sáu đồ thị cho E0–E5. Việc cần làm trước khi nộp là hoàn thiện quyển báo cáo, kiểm tra máy demo và chuẩn bị giải thích độ bất định của kết quả E5.

### Hai câu hỏi nghiên cứu

Ở cùng tải ρ = 0,8, K = 20 và τ = 100, khi chuyển từ Poisson sang nguồn bật/tắt, lý thuyết dự báo xác suất mất gói tăng khoảng 125,5 lần và trễ trung bình tăng 3,23 lần. Kết quả ns-3 gần với cả hai dự báo.

Để giữ mất gói ở mức tối đa 1%, dung lượng hệ thống tối thiểu theo lý thuyết tăng từ 14 lên 433 gói, tức khoảng 31 lần. Với nguồn bùng nổ, mô phỏng còn chưa đủ chính xác để xác nhận ngưỡng này.

### Tiến độ theo sản phẩm

| Hạng mục | Trạng thái | Bằng chứng hoặc việc còn lại |
| --- | --- | --- |
| Mô hình và code | Đã triển khai | Bộ giải Markov, mô phỏng ns-3 và bộ chạy tự động. Đã qua 21 kiểm thử Python. |
| Kết quả | Đủ E0–E5 | 432 lượt chính, 100 lượt bổ sung, hai trace và sáu đồ thị. Một điểm E5 vượt sai số 5%. |
| Giải thích ngắn | Đã có một phần | README và notes.md mô tả phương pháp, cách chạy và sai lệch E5. |
| Quyển báo cáo | Chưa viết | Cần chốt quy cách, đọc toàn văn tài liệu survey và sinh bảng từ CSV. |
| Bảo vệ | Chưa xác nhận | Cần chạy trên máy demo và tự kiểm tra khả năng trình bày. |

### Cách đọc mức tiến độ

Ước tính khoảng 70–75% khối lượng sản phẩm và khoảng 95% phần kỹ thuật đã hoàn thành. Đây là đánh giá theo khối lượng công việc, chưa bao gồm năng lực vấn đáp và chưa có trọng số chấm điểm của giảng viên.

Đối chiếu với [docs/chuan-bi-bao-ve.md](../chuan-bi-bao-ve.md) và hai tài liệu thiết kế, kế hoạch trong docs/superpowers/. Các đường dẫn kết quả ở những trang sau tính từ mmpp-queue/.

## 01   Kiểm chứng kỹ thuật

### Từ nguồn phát đến số đo

Nguồn MmppSource lấy mẫu thời gian đến và thời gian đổi pha độc lập. Khi đổi pha, nguồn hủy lịch đến cũ và lấy mẫu lại theo tốc độ mới. Pha có tốc độ bằng 0 chỉ lên lịch đổi pha. Cách này dựa trên tính không nhớ của phân phối mũ.

Hai nút nối qua đường truyền 10 Mbps, trễ lan truyền bằng 0. Kích thước gói trên dây có trung bình xấp xỉ 1.000 byte, gồm 2 byte PPP. Thời gian phục vụ trung bình là 0,8 ms. DropTailQueue chứa tối đa K − 1 gói vì một gói có thể đang truyền.

| Thành phần | Kết quả rà soát |
| --- | --- |
| [theory.py](../../mmpp-queue/theory.py) | Giải hệ cân bằng cho 2(K + 1) trạng thái. Xác suất mất gói bằng tổng λⱼπ(K,j) chia cho tốc độ đến trung bình. Khi b = 1, sai khác lớn nhất so với công thức đóng trên tập kiểm tra là 1,59 × 10⁻¹¹, dưới 10⁻⁹. |
| [ns3/mmpp-queue.cc](../../mmpp-queue/ns3/mmpp-queue.cc) | Đếm gói sau warm-up và theo dõi tới khi nhận xong. Trễ một chiều lấy thời điểm nhận trừ thời điểm phát. Nq là số gói chờ trung bình theo thời gian. |
| [run.py](../../mmpp-queue/run.py) | Seed 1, mỗi lượt phát 1 triệu gói và bỏ 100.000 gói đầu. Mỗi điểm dùng 10 giá trị run từ 0 đến 9, riêng E4 dùng run 0. Lệnh all kiểm tra E0 trước E1–E5. |
| [analyze.py](../../mmpp-queue/analyze.py) | Tổng hợp trung bình và khoảng tin cậy 95% theo phân phối t. CSV lưu trễ bằng giây, goodput bằng Mbps và loss dưới dạng tỷ lệ. |
| [plot.py](../../mmpp-queue/plot.py) | Vẽ lại thành công sáu hình từ dữ liệu thô. Đồ thị dùng phần trăm, mili giây và số gói chờ. |

### Phạm vi kiểm tra lại

Cả 532 dòng dữ liệu đều thỏa sent = dropped + received với 900.000 gói được tính mỗi lượt. Kết quả tổng hợp lại khớp [results/summary.csv](../../mmpp-queue/results/summary.csv) trong dung sai số thực. Các cấu hình trùng giữa các thí nghiệm dùng cùng run cho số đo giống nhau.

Dữ liệu gốc được ghi nhận trên Ubuntu 22.04 với ns-3.47. Máy Windows dùng để rà soát chưa có WSL. Lần kiểm tra này chạy Python với một số phiên bản thư viện khác [requirements.txt](../../mmpp-queue/requirements.txt) và chưa biên dịch hay chạy lại ns-3.

## 02   Tải, mất gói và độ trễ

### E0 và E1   /   Quét bảy mức tải từ 0,3 đến 1,1

![E0 – Kiểm chứng M/M/1/K với nguồn Poisson](../../mmpp-queue/results/figures/e0_poisson.png)

[Mở ảnh gốc E0](../../mmpp-queue/results/figures/e0_poisson.png) · [Dữ liệu E0](../../mmpp-queue/results/raw/E0.csv)

E0 đạt ở cả bảy mức tải. Tại ba mức tải thấp nhất, xác suất mất gói lý thuyết dưới 0,1% nên chỉ báo số đo. E1 dùng lại đường Poisson của E0 để so sánh với 14 cấu hình nguồn bùng nổ.

![E1 – Mất gói và trễ theo tải](../../mmpp-queue/results/figures/e1_load.png)

[Mở ảnh gốc E1](../../mmpp-queue/results/figures/e1_load.png) · [Dữ liệu E1](../../mmpp-queue/results/raw/E1.csv)

### So sánh tại ρ = 0,8, K = 20 và τ = 100

| b | P lý thuyết | P ns-3 | T tính (ms) | T đo (ms) | Nq tính (gói) |
| --- | --- | --- | --- | --- | --- |
| 1 | 0,2327% | 0,2309% | 3,813 | 3,808 | 3,006 |
| 1,5 | 8,2541% | 8,2487% | 7,814 | 7,822 | 6,435 |
| 2 | 29,2192% | 29,2390% | 12,331 | 12,341 | 8,162 |

Khi b = 2, tải tức thời trong pha cao là 1,6. Trong pha này gói đến nhanh hơn khả năng phục vụ. Khi hàng đợi đã đầy, các gói tiếp theo bị loại. Pha im lặng giúp hệ thống giải phóng hàng chờ nhưng không khôi phục được gói đã mất.

## 03   Buffer và thời gian pha

### E2   /   Dung lượng hệ thống

![E2 – Ảnh hưởng của dung lượng hệ thống](../../mmpp-queue/results/figures/e2_buffer.png)

[Mở ảnh gốc E2](../../mmpp-queue/results/figures/e2_buffer.png) · [Dữ liệu E2](../../mmpp-queue/results/raw/E2.csv)

Ở tải 0,8, tăng K giúp giảm mất gói nhưng làm tăng thời gian chờ. Khi chọn K, cần cân nhắc cả trễ của những gói được nhận.

### E3   /   Thời gian duy trì pha

![E3 – Ảnh hưởng của thời gian pha](../../mmpp-queue/results/figures/e3_timescale.png)

[Mở ảnh gốc E3](../../mmpp-queue/results/figures/e3_timescale.png) · [Dữ liệu E3](../../mmpp-queue/results/raw/E3.csv)

Với b = 2, khi τ lần lượt bằng 1, 10, 100 và 1.000 lần thời gian phục vụ, tỷ lệ mất gói đo được lần lượt là 0,88% · 8,77% · 29,24% · 36,46%. Pha cao kéo dài làm hàng đợi duy trì ở mức đầy lâu hơn.

### E4   /   Hai giây sau warm-up

![E4 – Số gói chờ trong hai giây sau warm-up](../../mmpp-queue/results/figures/e4_queue_trace.png)

[Mở ảnh gốc E4](../../mmpp-queue/results/figures/e4_queue_trace.png) · [Dữ liệu E4](../../mmpp-queue/results/raw/E4.csv)

Trace b = 1 đạt tối đa 17 gói chờ. Với b = 2, hàng đợi chạm giới hạn 19 gói. Mỗi trace minh họa một lượt chạy nên không có khoảng tin cậy giữa các lượt.

## 04   E5 và ngưỡng mất gói 1%

![E5 – Dung lượng tối thiểu và khoảng tin cậy của tỷ lệ mất gói](../../mmpp-queue/results/figures/e5_min_buffer.png)

[Mở ảnh gốc E5](../../mmpp-queue/results/figures/e5_min_buffer.png) · [Dữ liệu E5](../../mmpp-queue/results/raw/E5.csv)

| b | K | P lý thuyết | 10 lượt | 50 lượt mới | CI 95% của 50 lượt |
| --- | --- | --- | --- | --- | --- |
| 1 | 14 | 0,9117% | 0,9106% | — | — |
| 1,5 | 91 | 0,9833% | 1,0100% | 0,9963% | 0,9762% – 1,0164% |
| 2 | 433 | 0,9938% | 1,0908% | 1,0108% | 0,9650% – 1,0567% |

Ở K − 1, xác suất mất gói lý thuyết lần lượt là 1,1501%, 1,0107% và 1,0005%. Cả ba đều vượt 1%. Vì vậy K tối thiểu theo mô hình lần lượt là 14, 91 và 433 gói, tính cả gói đang truyền.

Tại K = 433, sai số mất gói giảm từ 9,75% trong 10 lượt đầu xuống 1,71% trong 50 lượt mới. Gói mất tập trung trong các đợt pha cao kéo dài. Cả hai khoảng tin cậy bổ sung vẫn cắt qua 1%, nên chưa thể xác nhận bằng mô phỏng rằng K = 91 và 433 đạt mục tiêu.

### Sai số tương đối lớn nhất theo thí nghiệm

| Mã | Số điểm | Số lượt | Trễ | Mất gói |
| --- | --- | --- | --- | --- |
| E0 | 7 | 70 | 0,203% | 0,772% |
| E1 | 14 | 140 | 0,337% | 0,385% |
| E2 | 15 | 150 | 0,530% | 3,649% |
| E3 | 4 | 40 | 0,097% | 0,433% |
| E4 | 2 | 2 | 0,703% | 4,556% |
| E5 | 3 | 30 | 0,623% | 9,752% |

Trễ đạt 45/45 điểm. Mất gói đạt 36/37 điểm thuộc diện đánh giá, 8 điểm dưới 0,1% được miễn. Bảng dùng các lượt chính. Kết quả bổ sung nằm trong [results/raw/E5_diagnostic.csv](../../mmpp-queue/results/raw/E5_diagnostic.csv).

## 05   Việc cần làm trước bảo vệ

### Ưu tiên kỹ thuật

| Vấn đề | Cách xử lý đề xuất |
| --- | --- |
| Kiểm tra loss | [analyze.py](../../mmpp-queue/analyze.py) dòng 49 bỏ qua trường hợp mô phỏng mất 0 gói dù lý thuyết ≥ 0,1%. Cần tính sai số 100% ở trường hợp này và sửa kiểm thử tương ứng. Dữ liệu hiện có không bị ảnh hưởng. |
| Tái lập E5 | Lệnh all tạo 432 lượt chính. Tích hợp thêm tùy chọn chạy 100 lượt bổ sung đang hướng dẫn riêng trong [results/notes.md](../../mmpp-queue/results/notes.md). |
| Đại lượng đối chiếu | Xuất xác suất hệ thống đầy để so sánh với P mất gói. Tự động tạo bảng K − 1 và K. Có thể vẽ goodput từ CSV hiện có. |
| Máy demo | Kiểm tra hello-simulator, chạy lại E4 cùng run và so sánh checksum. Đo thời gian chạy một điểm và cả bộ, chuẩn bị ví dụ ngắn. |

Lệnh chạy chính sau khi chuẩn bị môi trường theo [README.md](../../mmpp-queue/README.md)

~~~bash
python mmpp-queue/run.py all --jobs 8
~~~

### Quyển báo cáo và phạm vi đề tài

Xác nhận với giảng viên ngày, hình thức bảo vệ, mẫu, độ dài và ngôn ngữ báo cáo. Hỏi rõ yêu cầu về mạng hàng đợi, trễ lan truyền, lỗi gói hoặc bit, định tuyến, flow control và ý nghĩa ghi chú về ưu tiên theo lớp.

Đọc toàn văn tài liệu survey trước khi trích dẫn. Trình bày mô hình, phương pháp, kết quả E0–E5 và giới hạn thống kê. Sinh bảng từ CSV và đối chiếu từng số liệu với nguồn.

Các mở rộng cần thống nhất trước khi làm gồm tách trễ chờ, truyền và lan truyền, thử hai hàng đợi nối tiếp và mô hình lỗi có phát lại. Mô hình một chiều hiện chưa đo RTT.

### Tự kiểm tra trước khi vấn đáp

Vẽ topology và chuỗi trạng thái. Tự suy ra M/M/1/K, áp dụng Little với tốc độ đến hiệu dụng và giải bốn phương trình của bài 4.6 cho K = 1, b = 2. Luyện lại bài 4.1–4.5, nhất là cách suy ra kết quả mạng Jackson.

Giải thích từng file code, cách đổi pha, lý do dùng K − 1 và cách đọc CI 95%. Luyện 12 câu hỏi ở mục 6. Ôn routing, QoS và xin thêm slide chương 5 nếu cần ôn flow control.

Tài liệu ôn tập và các câu hỏi còn mở nằm trong [docs/chuan-bi-bao-ve.md](../chuan-bi-bao-ve.md), mục 0, 2, 4, 6 và 7.
