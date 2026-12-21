# Chuẩn bị bảo vệ bài tập lớn: MMPP-2/M/1/K

Môn Fundamentals of Data Communications (HUST). Lập ngày 2026-12-21.

Nguồn: 4 ảnh slide trong `captured/`, ghi chú gợi ý đề tài của lớp, slide trong `docs/`, spec và plan trong `docs/superpowers/`. Ký hiệu "S3.38" là slide chương 3, trang 38.

## 0. Việc cần hỏi giảng viên trước

- [ ] Ngày và hình thức bảo vệ (vấn đáp, slide, demo chạy code)?
- [ ] Quyển báo cáo: định dạng, độ dài, mẫu, ngôn ngữ? Slide chỉ ghi "a short explanation".
- [ ] Đề tài một hàng đợi MMPP-2/M/1/K đã đủ chưa, hay bắt buộc có **mạng hàng đợi**?
- [ ] Có bắt buộc đo propagation delay, lỗi gói, lỗi bit không?
- [ ] Định tuyến và flow control có bị hỏi vấn đáp không, dù đề tài thuộc hàng đợi?
- [ ] Ghi chú lớp có cụm "xác suất cod thiên vị lớp" không đọc được. Ý là gì (hàng đợi ưu tiên theo lớp?)?

## 1. Yêu cầu

### 1.1 Phải nộp

Slide "Learning outcomes and required evidence": **reproducible code, raw data, plots, short explanation**.

| Phần lý thuyết | Phải làm được | Bằng chứng | Với đề tài này |
|---|---|---|---|
| Queueing | Liên hệ tải và buffer với trễ, mất gói | Load sweep, queue trace, so với lý thuyết | **Phần chính** (E0–E5) |
| Routing | Dự đoán đường đi, giải thích đổi đường | Path cost, bảng định tuyến, packet capture | Ngoài đề tài |
| Flow control | Giải thích cửa sổ và phản hồi ACK | Đồ thị window/utilization, TCP trace | Ngoài đề tài |

Cách tôi hiểu: mỗi đề tài chọn một hàng trong bảng. Cần xác nhận với giảng viên (mục 0).

### 1.2 Môi trường và đơn vị

- Ubuntu; ns-3 (CMake, C++); Python 3. Mininet có trên lớp nhưng đề tài không dùng.
- Cần biết trước: Python cơ bản, hàm và callback C++, địa chỉ IP, gói tin, TCP/UDP.

| Đại lượng | Định nghĩa | Đơn vị |
|---|---|---|
| Application goodput | Byte ứng dụng nhận được (không tính trùng) / khoảng thời gian | Mbps |
| RTT | Thời gian cho một yêu cầu và trả lời | ms |
| One-way delay | Lúc nhận − lúc phát | ms |
| Queue occupancy | Số gói **đang chờ** ở một hàng đợi ra | packets |
| Loss | Gói không đến / gói đã phát | % |

Queue occupancy là Nq (không tính gói đang phục vụ), không phải N.

### 1.3 Gợi ý của lớp và cách đề tài đáp ứng

| Gợi ý | Trạng thái |
|---|---|
| Mô phỏng hàng đợi với tiến trình đến khác Poisson | Có: MMPP-2 |
| Các kích thước queue khác nhau | Có: E2, E5 |
| Mô phỏng và tính tay, xem có khớp không | Có: E0 và lời giải Markov |
| Kích thước gói khác nhau | Một phần: kích thước gói phân phối mũ; chưa so phân phối khác |
| Queueing, transmission delay, thời gian vào/ra | Một phần: đo trễ tổng; nên tách thêm (mục 3.2) |
| Propagation delay | Đang đặt 0 |
| Mạng hàng đợi | Chưa có |
| Lỗi gói, lỗi bit | Chưa có |
| FIFO mở rộng (RR, WRR), QoS, routing, TCP | Ngoài phạm vi |

## 2. Cần học và hiểu

Học theo thứ tự. Đánh dấu khi **tự giải thích được không nhìn tài liệu**.

### 2.1 Xác suất và tiến trình ngẫu nhiên (chương 2)

- [ ] Kỳ vọng, phương sai; phân phối mũ, Poisson, Gamma.
- [ ] Tính không nhớ của phân phối mũ (S2.27). Dùng khi đổi pha trong code.
- [ ] Tiến trình Poisson: định nghĩa, khoảng cách giữa hai lần đến phân phối mũ, gộp và tách luồng (S2.40–48).
- [ ] Đo đạc, emulation, simulation, mô hình giải tích khác nhau thế nào (S2.9–10).

| | Mininet (emulation) | ns-3 (simulation) |
|---|---|---|
| Chạy | Tiến trình Linux và protocol stack thật | Mô hình chạy bằng bộ lập lịch sự kiện |
| Thời gian | Thời gian thực | Thời gian mô phỏng |
| Mục đích | Thử lệnh và ứng dụng thật | Điều khiển mô hình, xem trạng thái bên trong |
| Hạn chế | CPU, kernel dùng chung làm sai thời gian | Kết quả phụ thuộc giả thiết mô hình |

### 2.2 Hàng đợi (chương 3, phần quan trọng nhất)

- [ ] Ký hiệu Kendall (S3.6–7). Trong M/M/1/K, K là sức chứa cả hệ thống.
- [ ] ρ = λ/(cμ); điều kiện ổn định; vì sao hàng đợi hữu hạn vẫn có trạng thái dừng khi ρ ≥ 1.
- [ ] Little: N = λT. Với hàng đợi hữu hạn phải dùng λ_eff = λ(1 − P).
- [ ] Birth-death process, viết phương trình cân bằng (S3.34–35).
- [ ] M/M/1/∞: p_n = (1−ρ)ρⁿ, N = ρ/(1−ρ), T = 1/(μ−λ) (S3.26–32).
- [ ] M/M/1/K: p_n, P_B, N, Nq, T (S3.36–42). **Chứng minh được từ đầu.**
- [ ] M/M/c, Erlang C, M/M/c/c, Erlang B (S3.44–57).
- [ ] M/G/1 và M/D/1 (S3.62–67): phương sai thời gian phục vụ ảnh hưởng trễ.
- [ ] Mạng Jackson mở, đóng, nối tiếp; định lý đầu ra Poisson (S3.70–81).
- [ ] Store-and-forward; d_e2e = Σ(t_p + t_s + t_q) (S3.83–90).

Bốn loại trễ: **processing** (xử lý header, bỏ qua trong đề tài), **queueing** (chờ), **transmission** t_s = L/C, **propagation** t_p = l/v.

Cảnh báo slide S3.42: (3.68) và (3.70) sai. Khi ρ = 1 đúng ra là Nq = K(K−1)/(2(K+1)) và Tq = (K−1)/(2λ). Thử K = 2: Nq = 1/3, công thức slide cho 1/6. Câu "ρ → ∞ chiếm 50%" trên cùng slide phải là ρ → 1. Nên hỏi lại giảng viên.

### 2.3 MMPP-2 (phần riêng của đề tài, không có trong slide)

- [ ] Poisson có tốc độ do chuỗi Markov 2 pha điều khiển. Pha j đến với tốc độ λj, đổi pha với tốc độ r.
- [ ] λ_cao = bλ̄, λ_thấp = (2−b)λ̄, 1 ≤ b ≤ 2. b = 1 là Poisson; b = 2 là IPP (bật/tắt).
- [ ] τ = độ dài pha trung bình tính bằng số lần phục vụ: 1/r = τ/μ.
- [ ] Trạng thái (n, j), 2(K+1) trạng thái; vẽ được sơ đồ và viết πQ = 0.
- [ ] Vì sao xác suất mất gói P = Σj λj·π(K,j)/λ̄ chứ không phải π(K,0) + π(K,1): gói đến nhiều hơn đúng lúc pha cao, là lúc hàng đợi hay đầy, nên PASTA không áp dụng.
- [ ] Vì sao cùng ρ mà bùng nổ làm mất gói tăng: trong pha cao tải tức thời bρ, nếu bρ > 1 thì hàng đợi dồn lại; pha thấp không bù được phần đã mất.
- [ ] Hai giới hạn: τ → 0 thì như Poisson; τ → ∞ thì là trung bình (theo số gói) của hai M/M/1/K tải bρ và (2−b)ρ.
- [ ] Giới hạn mô hình: MMPP-2 không có tính tự đồng dạng (Leland và cộng sự); Paxson & Floyd cho thấy Poisson không đủ cho lưu lượng thật. Đọc toàn văn trước khi trích.

### 2.4 ns-3 và thống kê

- [ ] Node, NetDevice, Channel, Application, Queue; `Simulator::Schedule`; trace source và callback.
- [ ] Vì sao không dùng `OnOffApplication`: pha ON phát tốc độ không đổi, không phải Poisson.
- [ ] Vì sao `DropTailQueue MaxSize` = K−1: gói đang truyền đã rời hàng đợi.
- [ ] Vì sao kích thước gói phân phối mũ: thời gian phục vụ = L/C, nên mũ theo L cho "M" thứ hai.
- [ ] Vì sao không dùng IP/UDP: tránh header làm méo phân phối kích thước và tránh queue disc của traffic control.
- [ ] Seed và `RngRun`, warm-up, trung bình, khoảng tin cậy 95% (10 lần chạy, phân phối t).

### 2.5 Kiến thức ngoài đề tài có thể bị hỏi

Chỉ cần hiểu và giải thích được, không cần code. `docs/` chưa có slide chương 5 (flow control), phải xin thêm.

**Định tuyến (chương 4)**

- [ ] Chạy tay được Dijkstra và Bellman-Ford trên một đồ thị nhỏ, ra cây đường đi ngắn nhất và bảng định tuyến.
- [ ] Phân biệt cây khung nhỏ nhất (Prim, Kruskal: tổng trọng số nhỏ nhất) với cây đường đi ngắn nhất (từ một gốc).
- [ ] Phân biệt thuật toán (cách tính đường) với giao thức (cách các router trao đổi thông tin để tính).
- [ ] Trọng số cạnh quyết định "tốt nhất" là gì: 1/băng thông, độ trễ, số chặng.

| | Distance vector | Link state | Path vector |
|---|---|---|---|
| Thuật toán | Bellman-Ford phân tán | Dijkstra tại mỗi router | Chọn đường theo chính sách |
| Router biết gì | Khoảng cách do láng giềng báo | Toàn bộ topology (trong vùng) | Danh sách AS trên đường đi |
| Trao đổi | Bảng khoảng cách, với láng giềng | Trạng thái link, flooding toàn vùng | Đường đi, giữa các AS |
| Độ phức tạp tính toán | O(V·E) | O(V²), hoặc O((V+E) log V) với heap | Phụ thuộc chính sách |
| Mở rộng | Hội tụ chậm, có count-to-infinity | Tốn bộ nhớ và flooding; OSPF chia area | Dùng được cho toàn Internet |
| Ví dụ | RIP | OSPF | BGP |

- [ ] Multipath routing: chia tải trên nhiều đường; rủi ro gói đến sai thứ tự.
- [ ] Adaptive routing theo queue size: tránh nút nghẽn; rủi ro dao động đường đi.

**Flow control**

Đặt a = t_p/t_s, W là cửa sổ (gói), p là xác suất lỗi gói, k là số bit số thứ tự. Bỏ qua thời gian phát ACK.

| | Khi lỗi | Hiệu suất, không lỗi | Hiệu suất, có lỗi (W ≥ 1+2a) | Cửa sổ tối đa |
|---|---|---|---|---|
| Stop-and-Wait | Gửi lại gói đó | 1/(1+2a) | (1−p)/(1+2a) | 1 |
| Go-Back-N | Gửi lại từ gói lỗi trở đi | min(1, W/(1+2a)) | (1−p)/(1+2ap) | 2^k − 1 |
| Selective Repeat | Chỉ gửi lại gói lỗi | min(1, W/(1+2a)) | 1−p | 2^(k−1) |

- [ ] Phân biệt flow control (bảo vệ bên nhận) với congestion control (bảo vệ mạng).
- [ ] TCP Reno: tăng tuyến tính, giảm nửa cửa sổ khi mất gói. CUBIC: cửa sổ tăng theo hàm bậc ba của thời gian từ lần mất gói trước. BBR: ước lượng băng thông nút cổ chai và RTT nhỏ nhất, không lấy mất gói làm tín hiệu chính.
- [ ] Liên hệ đề tài: Reno và CUBIC lấp đầy buffer, nên buffer lớn làm tăng trễ (bufferbloat).

**Lập lịch và QoS** (chữ D trong ký hiệu Kendall)

- [ ] FIFO: đơn giản, luồng bùng nổ làm hại luồng khác.
- [ ] Priority: lớp cao trễ thấp, lớp thấp có thể bị bỏ đói.
- [ ] Round Robin: chia lượt đều; gói to thì được nhiều băng thông hơn. WRR: chia lượt theo trọng số.
- [ ] QoS đánh giá bằng băng thông, trễ, jitter, mất gói.

## 3. Cần làm

### 3.1 Phần chính (theo plan)

Chi tiết từng bước ở `docs/superpowers/plans/2026-12-21-mmpp-queue.md`. Đường dẫn `D:\...` và WSL trong plan viết cho máy Windows cũ; máy hiện tại là Ubuntu 22.04.

| Bước | Việc | Xong khi |
|---|---|---|
| 1 | Cài ns-3 và thư viện Python | `hello-simulator` chạy được |
| 2 | `theory.py` | b = 1 khớp công thức đóng (< 1e-9) |
| 3 | `mmpp-queue.cc` | Poisson khớp M/M/1/K trong 5% |
| 4 | `run.py` | Cùng `--run` cho cùng kết quả |
| 5 | `analyze.py`, `plot.py` | Có bảng sai số và 6 hình |
| 6 | Chạy E0–E5 | Mọi điểm lệch đều giải thích được |
| 7 | Quyển báo cáo | Số liệu sinh từ CSV |

| Mã | Quét | Trả lời câu gì |
|---|---|---|
| E0 | ρ, Poisson | Mô phỏng có đúng không |
| E1 | ρ × b | Mất gói, trễ theo tải |
| E2 | K × b | Ảnh hưởng buffer |
| E3 | τ | Ảnh hưởng độ dài đợt bùng nổ |
| E4 | trace | Hàng đợi biến động ra sao |
| E5 | b | Buffer tối thiểu để mất gói ≤ 1% |

### 3.2 Mở rộng đề xuất (chưa có trong spec, làm sau phần chính)

Xếp theo mức ưu tiên tôi đề nghị, dựa trên ghi chú của lớp:

1. **Tách trễ** thành queueing + transmission + propagation, thêm một lần chạy có t_p > 0. Ít code.
2. **Hai hàng đợi nối tiếp**, so với tính tay T = Σ 1/(μi − λ). Gói giữ nguyên kích thước ở hop sau nên thời gian phục vụ hai nút không độc lập, mô phỏng có thể lệch công thức Jackson. So với trường hợp rút lại kích thước ở mỗi hop để giải thích.
3. **Lỗi gói** p_e có phát lại (ARQ): λ_thực = λ/(1−p_e). Lỗi bit: p_e = 1 − (1−BER)^(8L), L tính bằng byte.

## 4. Bài tính tay nên tự làm được

Số chung: C = 10 Mbps, gói trung bình 1000 byte.

**4.1 Trễ một chặng.** t_s = 8000/10⁷ = 0,8 ms, μ = 1250 gói/s. Đường dài 1000 km, v = 2·10⁸ m/s: t_p = 5 ms.

**4.2 M/M/1/K, K = 3, ρ = 0,8.** p0 = 1/(1+0,8+0,64+0,512) = 0,339. P_B = 0,512·p0 = 17,3%. N = 1,22; Nq = N − (1−p0) = 0,564; λ_eff = 1000·(1−0,173) = 827 gói/s; T = N/λ_eff = 1,48 ms.

**4.3 Hai M/M/1 nối tiếp**, λ = 1000 gói/s, giả thiết Jackson: mỗi nút T = 1/(1250−1000) = 4 ms, tổng 8 ms.

**4.4 Mạng Jackson S3.81.** λ = (20, 10, 10, 4) req/s; ρ = (0,6; 0,4; 0,5; 0,24); N = 3,48; T = N/γ = 0,87 s; P(mạng rỗng) = 0,091.

**4.5 Cửa sổ trượt**, số liệu ở 4.1: a = 5/0,8 = 6,25. Stop-and-Wait đạt 1/13,5 = 7,4%. Cần W ≥ 13,5, tức 14 gói, để dùng hết đường truyền.

**4.6 MMPP, K = 1, b = 2.** Tự viết 4 phương trình cân bằng cho (0,0), (0,1), (1,0), (1,1), giải rồi tính P. Đây là cách tốt để hiểu công thức mất gói.

## 5. Giá trị lý thuyết để đối chiếu

ρ = 0,8, μ = 1250 gói/s. Tính bằng script nháp ngày 2026-12-21 (đã khớp công thức đóng ở b = 1). `theory.py` phải cho lại các số này.

K = 20, τ = 100:

| b | Mất gói P | P(hệ đầy) | N (gói) | Nq (gói) | T (ms) | K tối thiểu để P ≤ 1% |
|---|---|---|---|---|---|---|
| 1 | 0,23% | 0,23% | 3,80 | 3,01 | 3,81 | 14 |
| 1,5 | 8,25% | 5,59% | 7,17 | 6,44 | 7,81 | 91 |
| 2 | 29,22% | 14,75% | 8,73 | 8,16 | 12,33 | 433 |

K = 20, b = 2, theo τ:

| τ | 1 | 10 | 100 | 1000 | → ∞ |
|---|---|---|---|---|---|
| P | 0,87% | 8,77% | 29,22% | 36,49% | 37,50% |

Câu cần nhớ: cùng tải 0,8 và buffer 20, chuyển từ Poisson sang bật/tắt làm mất gói tăng từ 0,23% lên 29%, và cần buffer lớn hơn khoảng 30 lần để giữ mức 1%.

## 6. Câu hỏi bảo vệ dự kiến

| Câu hỏi | Ý trả lời |
|---|---|
| Vì sao chọn MMPP? | Lưu lượng thật bùng nổ hơn Poisson, mà MMPP vẫn là Markov nên giải được để kiểm chứng |
| Đóng góp của em là gì? | Đo và đối chiếu bằng ns-3. Không có công thức lý thuyết mới |
| Làm sao biết mô phỏng đúng? | E0 khớp M/M/1/K, lời giải số b = 1 khớp công thức đóng, rồi mới chạy MMPP |
| ρ < 1 sao vẫn mất gói? | Buffer hữu hạn và đến ngẫu nhiên |
| ρ > 1 hệ có ổn định không? | Có, vì số trạng thái hữu hạn; phần dư bị loại |
| Vì sao trễ tăng ít hơn mất gói? | Buffer hữu hạn chặn độ dài hàng; T tối đa cỡ K/μ |
| Tăng buffer có phải lúc nào cũng tốt? | Giảm mất gói nhưng tăng trễ |
| Vì sao ns-3 lệch lý thuyết? | Nhiễu thống kê, quá độ, mất gói hiếm, kích thước gói làm tròn byte, hoặc lỗi mô hình |
| Khoảng tin cậy 95% nghĩa là gì? | Lặp lại nhiều lần thì khoảng 95% số khoảng dựng được chứa giá trị thật |
| Little áp dụng ở đây thế nào? | Dùng λ_eff của gói được nhận |
| Giới hạn của đề tài? | Một nút, FIFO, 2 pha, không tự đồng dạng, không có phản hồi TCP |
| TCP thì kết quả còn đúng không? | Không trực tiếp: TCP giảm tốc khi mất gói, còn nguồn ở đây không phản hồi |

## 7. Checklist trước ngày bảo vệ

- [ ] Một lệnh chạy lại được dữ liệu và đồ thị trên máy sẽ demo.
- [ ] Mọi số trong báo cáo khớp file CSV; mọi trục đồ thị có đơn vị.
- [ ] Tài liệu trích dẫn đã đọc toàn văn.
- [ ] Giải thích được từng file code, kể cả phần do AI viết.
- [ ] Vẽ được tay: topology, sơ đồ trạng thái M/M/1/K và MMPP-2/M/1/K.
- [ ] Đã nhẩm thời gian chạy demo; nếu lâu thì chuẩn bị chạy một điểm với ít gói hơn.
