# Thiết kế đề tài: Hàng đợi hữu hạn với nguồn đến bùng nổ (MMPP-2/M/1/K)

Ngày: 2026-12-07. Môn: Fundamentals of Data Communications (HUST). Trạng thái: chờ duyệt.

## 1. Mục đích

Chọn và thực hiện một đề tài thuộc mục "Queueing theory" của môn học: liên hệ tải và kích thước buffer với trễ và mất gói.

Câu hỏi nghiên cứu: ở cùng tải ρ, nguồn đến càng bùng nổ thì mất gói và trễ tăng bao nhiêu so với M/M/1/K? Buffer phải lớn thêm bao nhiêu để giữ cùng mức mất gói?

## 2. Mục tiêu, phi mục tiêu, điều phải tránh

**Mục tiêu** (theo slide "Learning outcomes and required evidence"):

- Quét tải (load sweep), trace hàng đợi, so sánh với lý thuyết.
- Sản phẩm nộp (yêu cầu của project), phải có đủ ba:
  1. Quyển báo cáo: survey, mô hình, phương pháp, kết quả, giải thích.
  2. Code chạy thí nghiệm, tái lập được.
  3. Kết quả thí nghiệm/mô phỏng: dữ liệu thô và đồ thị.

**Phi mục tiêu:** công thức lý thuyết mới; lưu lượng tự đồng dạng; định tuyến; TCP; lập lịch ngoài FIFO; nhiều chặng; Mininet.

**Điều phải tránh:**

- Đồ thị mô phỏng lệch lý thuyết mà không giải thích được.
- Dùng `OnOffApplication` rồi gọi là MMPP. Nó phát tốc độ không đổi trong pha ON.
- Sao chép [repo C++ đã làm MMPP-2](https://github.com/Saki882/finite-buffer-queue-study).

## 3. Ràng buộc

- Môi trường lớp học: Ubuntu, ns-3 với CMake và C++.
- Máy hiện tại chạy Windows. WSL chỉ có `docker-desktop`, chưa có Ubuntu. Cần cài Ubuntu (WSL2) và ns-3 trước, hoặc dùng một máy Ubuntu khác.
- Đơn vị theo slide "Measurements and units": goodput (Mbps), one-way delay (ms), queue occupancy (packets), loss (%).

## 4. Các cách làm đã cân nhắc

| Cách | Được | Mất |
|---|---|---|
| 1. ns-3 + lời giải số | Đúng môi trường lớp, ít code nhất | Khi lệch thì khó dò lỗi hơn |
| 2. Thêm bộ mô phỏng Python | Ba nguồn đối chiếu, chạy được khi chưa có ns-3 | Viết thêm code |
| 3. Mininet | Gần hệ thống thật | CPU dùng chung làm sai thời gian, khó so với lý thuyết |

**Đã chọn: cách 1.** Rủi ro dò lỗi được giảm bằng cách kiểm chứng trường hợp Poisson trước (E0).

## 5. Mô hình

### 5.1 Nguồn MMPP-2

Hai pha. Trong pha j, gói đến theo Poisson tốc độ λj. Hai pha có cùng tốc độ chuyển r, nên mỗi pha chiếm 50% thời gian.

- λ_cao = b·λ̄, λ_thấp = (2 − b)·λ̄, với 1 ≤ b ≤ 2.
- b = 1 là Poisson. b = 2 là nguồn ngắt quãng (IPP).
- Tải trung bình ρ = λ̄/μ không đổi khi thay b.
- Thời gian pha trung bình 1/r = τ/μ, với τ tính bằng số lần thời gian phục vụ trung bình.

### 5.2 Hàng đợi

Một server, FIFO, thời gian phục vụ phân phối mũ tốc độ μ. K là sức chứa cả hệ thống, **gồm cả gói đang phục vụ**.

### 5.3 Lời giải số

Chuỗi Markov trạng thái (n, j) với n = 0..K và j ∈ {0, 1}, gồm 2(K+1) trạng thái:

- (n, j) → (n+1, j) với tốc độ λj, khi n < K.
- (n, j) → (n−1, j) với tốc độ μ, khi n > 0.
- (n, j) → (n, 1−j) với tốc độ r.

Giải πQ = 0 và Σπ = 1. Từ π:

| Đại lượng | Công thức |
|---|---|
| Xác suất mất gói | P = Σj λj·π(K, j) / λ̄ |
| Số gói trong hệ thống | N = Σ n·π(n, j) |
| Số gói chờ | Nq = N − (1 − Σj π(0, j)) |
| Tốc độ gói được nhận | λ_eff = λ̄·(1 − P) |
| Trễ (Little) | T = N / λ_eff, Tq = Nq / λ_eff |

π(n, j) là xác suất đồng thời, và λ̄ = (λ0 + λ1)/2. Với MMPP, xác suất mất gói **không** bằng xác suất hàng đợi đầy π(K, 0) + π(K, 1), vì PASTA không áp dụng cho luồng này.

## 6. Mô phỏng ns-3

Các quyết định trong mục này là đề xuất của tôi, chưa được chạy thử.

- **Topology:** hai node nối point-to-point. Hàng đợi cần đo nằm ở cổng ra của node nguồn. Trễ truyền lan đặt bằng 0.
- **Không dùng IP/UDP.** Application gọi thẳng `NetDevice::Send` với protocol `0x0800`, vì header PPP của ns-3 chỉ nhận IPv4 hoặc IPv6. Cách này tránh queue disc mặc định của lớp traffic control và tránh header làm méo phân phối kích thước.
- **Kích thước gói:** kích thước trên dây S ~ Exp(1000 byte), payload = max(0, round(S) − 2) do header PPP dài 2 byte. Đặt `Mtu` = 65535. Link 10 Mbps, nên μ = 1250 gói/s.
- **Buffer:** `DropTailQueue` với `MaxSize` = (K − 1) gói, vì gói đang truyền đã rời hàng đợi. Chỉ dùng K ≥ 2.
- **Application MMPP:** viết riêng. Khi đổi pha, huỷ sự kiện đến đang chờ và rút lại theo tốc độ mới (tính không nhớ). Khi λj = 0 thì không lập lịch gói đến. Pha ban đầu chọn ngẫu nhiên 50/50.
- **Đo:** thời điểm gửi và nhận để tính trễ; sự kiện drop để tính mất gói; trace `PacketsInQueue` cho queue occupancy; byte payload nhận được cho goodput.
- **Thống kê:** mỗi điểm chạy 10 lần với `RngRun` khác nhau, mỗi lần 10^6 gói được phát. Bỏ 10% đầu làm warm-up. Báo trung bình và khoảng tin cậy 95%.

## 7. Thí nghiệm

| Mã | Cố định | Quét | Kết quả |
|---|---|---|---|
| E0 | b = 1, K = 20 | ρ ∈ {0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7} | Khớp công thức M/M/1/K |
| E1 | K = 20, τ = 100 | cùng dải ρ, b ∈ {1, 1.5, 2} | Mất gói và trễ theo tải |
| E2 | ρ = 0.8, τ = 100 | K ∈ {5, 10, 20, 50, 100, 200, 500, 700, 1000}, b ∈ {1, 1.5, 2} | Mất gói và trễ theo buffer |
| E3 | ρ = 0.8, K = 20, b = 2 | τ ∈ {1, 10, 100, 1000} | Ảnh hưởng độ dài đợt bùng nổ |
| E4 | ρ = 0.8, K = 20, τ = 100 | b ∈ {1, 2} | Trace hàng đợi theo thời gian |
| E5 | ρ = 0.8, τ = 100 | b ∈ {1, 1.5, 2} | K nhỏ nhất để mất gói ≤ 1% |

E5 tìm K bằng lời giải số (tới K = 2000), sau đó chạy ns-3 tại đúng các K tìm được để xác nhận.

## 8. Tiêu chí đạt

- Lời giải số với b = 1 trùng công thức đóng M/M/1/K (sai khác < 1e-9). Đây là phép tự kiểm tra trong code.
- E0 đạt trước khi chạy các thí nghiệm khác.
- Sai số tương đối giữa ns-3 và lý thuyết ≤ 5% cho trễ, và cho mất gói khi P ≥ 0.1%.
- Điểm có P < 0.1% chỉ báo số liệu, không đánh giá sai số, vì mất gói quá hiếm.
- Một lệnh chạy lại được toàn bộ dữ liệu thô (CSV) và đồ thị.
- Mọi số liệu và đồ thị trong quyển báo cáo sinh ra từ dữ liệu thô đó, không nhập tay.

## 9. Survey

Survey là một chương của quyển báo cáo.

| Tài liệu | Vai trò |
|---|---|
| [Paxson & Floyd, "Wide-Area Traffic: The Failure of Poisson Modeling", 1995](https://www.cs.auckland.ac.nz/compsci742s2c/resources/PF95.pdf) | Động cơ: lưu lượng thật bùng nổ hơn Poisson |
| [Leland và cộng sự, "On the Self-Similar Nature of Ethernet Traffic", 1994](https://web.stanford.edu/class/cs244/papers/selfsimilar.pdf) | Giới hạn: MMPP-2 không tái hiện tính tự đồng dạng |
| Heffes & Lucantoni, IEEE JSAC, 1986 | Dùng MMPP cho voice và data |
| Fischer & Meier-Hellstern, "The MMPP cookbook", Performance Evaluation | Tổng hợp công thức MMPP |
| [Phân tích quá trình mất gói trong MMPP+M/M/1/K (KTH)](https://people.kth.se/~gyuri/Pub/Alp-techrep.pdf) | Công trình gần nhất với đề tài |

Danh sách này mới dựa trên kết quả tìm kiếm. Người làm phải đọc toàn văn và xác nhận thông tin trích dẫn trước khi đưa vào báo cáo.

## 10. Phần để người làm quyết định

- Cấu trúc file. Gợi ý: thư mục `D:\CSKTM\mmpp-queue\` gồm một file C++ cho ns-3, `theory.py`, `run.py`, `plot.py`.
- Phiên bản ns-3 (bản ổn định mới nhất cài được).
- Kiểu đồ thị và định dạng CSV.
- Cấu trúc quyển báo cáo. Định dạng, độ dài và mẫu chưa rõ, phải hỏi người dùng trước khi viết.
- Ngôn ngữ báo cáo: tiếng Việt, trừ khi giảng viên yêu cầu khác (đề xuất của tôi).
