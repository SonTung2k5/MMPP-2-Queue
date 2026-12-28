# Hiểu project và lộ trình học

Lập ngày 2026-12-27. File này trả lời hai câu: project đang làm gì, và học theo thứ tự nào.
Danh sách kiến thức và câu hỏi bảo vệ đầy đủ đã có ở [chuan-bi-bao-ve.md](chuan-bi-bao-ve.md).

Ký hiệu: "S3.38" là slide chương 3, trang 38.

---

## Phần A. Project làm gì

### A1. Câu chuyện đời thường

Một quầy thu ngân, cả quán chứa tối đa 20 người (19 người xếp hàng, 1 người đang được phục vụ).
Ai đến lúc quán đầy thì bỏ đi.

Trung bình mỗi giờ quầy đủ sức phục vụ 100 người, và có 80 người đến.

- **Trường hợp 1:** khách đến lác đác, ngẫu nhiên đều cả ngày.
- **Trường hợp 2:** vẫn trung bình 80 người/giờ, nhưng dồn thành đợt. Lúc thì 160 người/giờ, lúc thì không ai.

Ở trường hợp 2, trong đợt đông quầy không kịp phục vụ nên người ta bỏ về. Lúc vắng quầy ngồi không,
và thời gian ngồi không đó không để dành được cho đợt sau. Vì vậy cùng một lượng khách trung bình
mà số người bỏ về tăng rất mạnh.

Trong mạng: quầy là **cổng ra của một router**, khách là **gói tin**, chỗ chứa là **buffer**,
người bỏ về là **gói mất**.

### A2. Câu hỏi của đề tài

1. Ở cùng tải trung bình, nguồn càng bùng nổ thì mất gói và trễ tăng bao nhiêu?
2. Buffer phải lớn thêm bao nhiêu để mất gói vẫn ≤ 1%?

Câu trả lời ngắn (ρ = 0,8, K = 20, τ = 100):

| Nguồn | Mất gói | Trễ | K tối thiểu để mất ≤ 1% |
|---|---|---|---|
| Poisson (b = 1) | 0,23% | 3,8 ms | 14 |
| Bùng nổ vừa (b = 1,5) | 8,25% | 7,8 ms | 91 |
| Bật/tắt (b = 2) | 29,2% | 12,3 ms | 433 |

### A3. Bốn tham số

| Tham số | Nghĩa | Trong ví dụ quầy |
|---|---|---|
| ρ = λ̄/μ | Tải trung bình | 80/100 |
| b | Độ mạnh của đợt: tốc độ pha cao / trung bình, từ 1 đến 2 | 160/80 = 2 |
| τ | Độ dài đợt, tính bằng số lần phục vụ | Đợt đông kéo dài bao lâu |
| K | Sức chứa cả hệ, **gồm cả gói đang phát** | 20 chỗ |

Số cố định: link 10 Mbps, gói trung bình 1000 byte, nên μ = 1250 gói/s và thời gian phát
trung bình 0,8 ms.

Pha cao đến với tốc độ b·λ̄, pha thấp (2−b)·λ̄. Hai pha đổi qua lại cùng một tốc độ r = μ/τ,
nên mỗi pha chiếm nửa thời gian và trung bình luôn là λ̄. Đổi b không đổi tải. Đây là điểm then chốt
để so sánh công bằng.

### A4. Tên "MMPP-2/M/1/K" đọc thế nào (ký hiệu Kendall, S3.6–7)

- **MMPP-2:** quá trình đến là Poisson, nhưng tốc độ nhảy giữa 2 mức theo một chuỗi Markov.
- **M:** thời gian phục vụ phân phối mũ (do kích thước gói phân phối mũ).
- **1:** một server (một đường link).
- **K:** sức chứa cả hệ.

### A5. Hai cách tính cùng một thứ

```
 (ρ, b, τ, K)
      │
      ├──► theory.py  giải chuỗi Markov bằng đại số   ──► số "lý thuyết"  ─┐
      │                                                                    ├─► analyze.py so sai số
      └──► mmpp-queue.cc  ns-3 phát 1 triệu gói thật  ──► CSV thô (run.py) ┘        │
                                                                                    ▼
                                                                summary.csv ──► plot.py ──► 6 hình
```

Vì sao cần cả hai:

- Lời giải toán chính xác cho **mô hình**, nhưng người viết có thể viết sai công thức.
- Mô phỏng đi theo từng gói, không dùng công thức nào ở trên.
- Hai đoạn code dùng hai phương pháp khác nhau mà ra cùng số thì khó có chuyện cả hai cùng cài sai.
  Cách này không kiểm tra được mô hình có giống lưu lượng thật hay không.
- Riêng b = 1 còn có công thức đóng M/M/1/K trong slide làm trọng tài thứ ba.

Đề tài **không** có công thức lý thuyết mới. Đóng góp là mô phỏng, đối chiếu và định lượng.

---

## Phần B. Mô hình, hiểu bằng tay

### B1. Trạng thái

Muốn biết tương lai, chỉ cần biết hai thứ: đang có bao nhiêu gói (n) và nguồn đang ở pha nào (j).

```
 pha cao   (0,1) ──λ1──► (1,1) ──λ1──► (2,1) ─ … ─► (K,1)
             ▲  ◄──μ──     ▲   ◄──μ──    ▲              ▲
           r │ │ r       r │ │ r       r │ │ r        r │ │ r
             │ ▼           │ ▼           │ ▼            │ ▼
 pha thấp  (0,0) ──λ0──► (1,0) ──λ0──► (2,0) ─ … ─► (K,0)
                ◄──μ──        ◄──μ──
```

Có 2(K+1) trạng thái. Ở trạng thái dừng, với mỗi trạng thái: **dòng xác suất ra = dòng vào**
(S3.35). Viết hết các phương trình, thêm tổng xác suất = 1, giải ra π(n, j). Đó là toàn bộ việc
của `solve_mmpp_mm1k` trong [theory.py](../mmpp-queue/theory.py).

### B2. Vì sao mất gói không bằng xác suất đầy (chỗ quan trọng nhất)

M/M/1/K trong slide có P_B = p_K (S3.39). Điều đó đúng vì gói đến Poisson "nhìn thấy" hệ đúng
như trung bình theo thời gian (tính chất PASTA). Với MMPP, gói đến **dồn vào pha cao**, mà pha cao
là lúc hàng hay đầy. Nên tỉ lệ gói gặp đầy lớn hơn tỉ lệ thời gian đầy:

```
P = [λ0·π(K,0) + λ1·π(K,1)] / λ̄
```

### B3. Bài tính tay nên làm: K = 1, b = 2

Không có chỗ chờ, pha thấp không phát gói, đặt a = λ1 = 2λ̄. Bốn phương trình:

```
(0,0):  r·p00        = μ·p10 + r·p01
(0,1):  (a + r)·p01  = μ·p11 + r·p00
(1,0):  (μ + r)·p10  = r·p11
(1,1):  (μ + r)·p11  = a·p01 + r·p10
thêm:   p01 + p11 = 1/2        (một nửa thời gian ở pha cao)
```

Giải ra: đặt k = a(μ+r) / (μ(μ+2r)), thì p11 = k / (2(1+k)) và **P = k/(1+k)**.

Thay số ρ = 0,8, τ = 100 (a = 2000, μ = 1250, r = 12,5):

| | Giá trị |
|---|---|
| Xác suất hệ đầy p10 + p11 | 31,0% |
| Xác suất mất gói P | **61,3%** |
| Poisson cùng tải, K = 1: ρ/(1+ρ) | 44,4% |

Mất gói gần gấp đôi xác suất đầy, đúng vì gói chỉ đến lúc pha cao. Tự dựng lại được bảng này là
đã hiểu lõi của đề tài.

### B4. Hai giới hạn để kiểm tra trực giác (K = 20, b = 2, ρ = 0,8)

| τ | 1 | 10 | 100 | 1000 | → ∞ |
|---|---|---|---|---|---|
| Mất gói | 0,87% | 8,77% | 29,2% | 36,5% | 37,5% |

- τ rất nhỏ: đổi pha nhanh hơn hàng đợi kịp phản ứng, nên gần như Poisson (0,23%).
- τ rất lớn: mỗi pha dài như vô tận. Pha cao là một M/M/1/K tải 1,6, mất 1 − 1/1,6 = 37,5%.
  Pha thấp không có gói.

Bài học: không chỉ đợt **mạnh** (b) mà đợt **dài** (τ) mới làm hại buffer.

---

## Phần C. Đi qua code

| File | Việc | Chỗ cần đọc |
|---|---|---|
| [theory.py](../mmpp-queue/theory.py) | Lời giải Markov, công thức M/M/1/K, tìm K tối thiểu | `solve_mmpp_mm1k` (dòng 29), `mm1k` (81), `min_buffer` (98) |
| [mmpp-queue.cc](../mmpp-queue/ns3/mmpp-queue.cc) | Một lượt mô phỏng, in một dòng CSV | `MmppSource` (166), `Measurements` (22), `main` (295) |
| [run.py](../mmpp-queue/run.py) | Định nghĩa E0–E5, chạy 10 lượt mỗi điểm | `sweep_points` (31), `run_sweep` (108) |
| [analyze.py](../mmpp-queue/analyze.py) | Trung bình, khoảng tin cậy 95%, sai số | `aggregate` (24), `compare` (36) |
| [plot.py](../mmpp-queue/plot.py) | Vẽ 6 hình | đọc sau cùng |

### Đời một gói tin trong ns-3

1. `SchedulePacket` rút thời gian chờ theo phân phối mũ với tốc độ của pha hiện tại.
2. Nếu pha đổi trước khi gói kịp phát, `ChangePhase` huỷ lịch cũ và rút lại. Làm được vậy vì phân
   phối mũ **không nhớ** (S2.27).
3. `SendPacket` rút kích thước gói theo phân phối mũ, tạo gói, gọi `NetDevice::Send`.
4. Nếu buffer đầy, `Send` trả về false và gói được đếm là mất (`RecordSend`).
5. Nếu không, gói xếp hàng trong `DropTailQueue` (chứa K−1 gói), rồi phát lên link 10 Mbps.
6. Bên nhận, `Receive` tính trễ = lúc nhận − lúc gửi.
7. Mỗi khi độ dài hàng đổi, `QueueChanged` cộng diện tích để ra Nq trung bình theo thời gian.

Ba quyết định hay bị hỏi:

- **Không dùng `OnOffApplication`:** pha ON của nó phát đều tăm tắp, không phải Poisson.
- **`MaxSize` = K−1:** gói đang phát đã rời hàng đợi.
- **Không dùng IP/UDP:** header làm kích thước gói hết phân phối mũ, và ns-3 chèn thêm một hàng
  đợi ở lớp traffic control.

---

## Phần D. Kết quả nói gì

| Mã | Thay đổi | Kết luận |
|---|---|---|
| E0 | Tải, Poisson | Mô phỏng khớp công thức đóng, nên công cụ đo đáng tin |
| E1 | Tải × b | Bùng nổ làm mất gói xuất hiện sớm: tại ρ = 0,7, b = 2 đã mất 20% |
| E2 | Buffer × b | Poisson gần như hết mất gói khi K ≈ 50; b = 2 ở K = 100 vẫn mất 12% |
| E3 | τ | Đợt dài làm mất gói tăng tới trần 37,5% |
| E4 | Trace | b = 2: hàng hoặc đầy hoặc rỗng |
| E5 | K tối thiểu | 14 → 91 → 433 |

Hãy mở hình trong [results/figures](../mmpp-queue/results/figures/) và tự nói kết luận của từng hình.

### Hai điểm tinh tế phải giải thích được

**1. Trên hình E1, tại ρ = 1,1, trễ của b = 1,5 (9,9 ms) thấp hơn Poisson (10,8 ms).**
Bùng nổ không phải lúc nào cũng làm tăng trễ. Trễ chỉ tính trên gói **được nhận**. Với b = 1,5,
khoảng 33% gói được nhận đến trong pha thấp, lúc hàng ngắn (trễ 3,8 ms); phần còn lại chịu
12,9 ms. Trung bình ra 9,9 ms. Poisson quá tải thì hàng gần đầy suốt. Đổi lại, b = 1,5 mất 24%
gói so với 10,5%. Với b = 2, đường trễ cắt xuống dưới Poisson muộn hơn, từ ρ = 1,4: tại ρ = 1,7 là
14,2 ms so với 14,9 ms, nhưng mất 66% so với 41%. Hàng cạn trong pha im lặng, nên các gói đến lúc
hàng đang đầy lên lại chờ ngắn hơn.

**2. E5, b = 2, K = 433 không đạt: lệch 9,75%.**
Với buffer lớn, gói chỉ mất trong những đợt dài hiếm gặp, và các gói mất dính chùm với nhau. Một
triệu gói không phải một triệu quan sát độc lập. Thêm 50 lượt thì lệch còn 1,71%, nhưng khoảng
tin cậy vẫn cắt qua 1%, nên chưa xác nhận được bằng mô phỏng là mất gói dưới hay trên 1%.
Chi tiết ở [notes.md](../mmpp-queue/results/notes.md). Đừng giấu điểm này khi bảo vệ.

---

## Phần E. Lộ trình học

Đi lần lượt. Chỉ sang chặng sau khi tự trả lời được câu kiểm tra mà không nhìn tài liệu.

| Chặng | Học | Trong slide | Bên ngoài (vì slide thiếu) | Câu kiểm tra |
|---|---|---|---|---|
| 1. Xác suất | Kỳ vọng, phương sai, phân phối mũ, Poisson | S2.16–30 | — | Tính không nhớ là gì? |
| 2. Tiến trình Poisson | Định nghĩa, khoảng đến phân phối mũ, gộp/tách | S2.36–46 | — | Số gói đến và khoảng cách giữa hai gói theo phân phối nào? |
| 3. Hàng đợi cơ bản | Kendall, ρ, định luật Little | S3.4–16 | — | Vì sao phải dùng λ(1−P) trong Little khi buffer hữu hạn? |
| 4. M/M/1 và M/M/1/K | Birth-death, phương trình cân bằng, p_n, P_B, N, T | S3.26–42 | — | Tự suy ra p_i của M/M/1/K. ρ > 1 sao vẫn ổn định? |
| 5. Chuỗi Markov liên tục | Ma trận tốc độ Q, giải πQ = 0 | chỉ nhắc ở S3.34 | (a), (b) | Viết được Q cho K = 1 ở mục B3 |
| 6. PASTA | Gói đến thấy gì | không có | (b), (c) | Vì sao M/M/1/K có P_B = p_K mà MMPP thì không? |
| 7. MMPP-2 | Định nghĩa, ghép với hàng đợi | không có | (d), (e) và phần B file này | Tự làm lại B3 và B4 |
| 8. ns-3 | Node, NetDevice, Channel, Application, trace | không có | (f) | Kể lại đời một gói tin (phần C) |
| 9. Thống kê mô phỏng | Seed, warm-up, khoảng tin cậy | không có | (g) | Vì sao 10 lượt, và khoảng tin cậy nói gì? |

Ghép với code: học xong chặng 4 thì đọc `mm1k`; xong chặng 7 thì đọc `solve_mmpp_mm1k`; xong
chặng 8 thì đọc `mmpp-queue.cc`; xong chặng 9 thì đọc `analyze.py` và `notes.md`.

### Nguồn bên ngoài

- **(a)** V. Fodor, KTH EP2200, "Markov chains, Birth-death process, Poisson process":
  <https://kth.se/social/files/56a891a1f276540658e88721/birthdeath-16.pdf> (32 slide).
- **(b)** Kulkarni, *Modeling and Analysis of Stochastic Systems*, có sẵn trong `docs/`.
  Số trang in (trang PDF = trang in + 23): CTMC chương 6 tr. 189; trạng thái dừng §6.10 tr. 233;
  PASTA định lý 7.3 tr. 283; M/M/1/K §7.3.2 tr. 294. Sách nặng toán, chỉ đọc các mục này.
- **(c)** Adan và Resing, *Queueing Systems*, §3.5 "PASTA property" tr. 27:
  <https://iadan.win.tue.nl/queueing.pdf>. Dễ đọc hơn Kulkarni.
- **(d)** Wikipedia, "Markovian arrival process", mục MMPP:
  <https://en.wikipedia.org/wiki/Markovian_arrival_process>. Đọc để biết cách viết bằng ma trận.
  Để học thì được, không nên trích trong báo cáo.
- **(e)** Dán và Fodor, "Analysis of the Packet Loss Process in an MMPP+M/M/1/K queue":
  <https://people.kth.se/~gyuri/Pub/Alp-techrep.pdf>. Đọc mục 3 để thấy mô hình.
  Lưu ý: bài này tính **phân bố số gói mất trong một khối n gói**, của một nguồn MMPP trộn với nền
  Poisson. Nó không tính cùng đại lượng với đề tài, nên khi viết survey phải nói rõ khác nhau.
- **(f)** ns-3 Tutorial, chương 5 (khái niệm) và 8 (tracing):
  <https://www.nsnam.org/docs/tutorial/html/conceptual-overview.html>,
  <https://www.nsnam.org/docs/tutorial/html/tracing.html>.
- **(g)** NIST Handbook, "Confidence Limits for the Mean":
  <https://www.itl.nist.gov/div898/handbook/eda/section3/eda352.htm>.

Cho báo cáo (chưa mở kiểm tra trong lần này, phải đọc toàn văn trước khi trích): Paxson & Floyd
1995 và Leland và cộng sự 1994, link ở mục 9 của
[spec](superpowers/specs/2026-12-07-mmpp-queue-design.md).

---

## Phần F. Chỗ slide cần cẩn thận

- **S3.42:** công thức (3.68), (3.70) sai. Khi ρ = 1 đúng là Nq = K(K−1)/(2(K+1)),
  Tq = (K−1)/(2λ). Câu "ρ → ∞ chiếm 50%" phải là ρ → 1.
- **S3.41:** slide nói luồng được nhận là Poisson với tốc độ λ(1−p_k). Theo mình câu này không đúng
  chặt chẽ: gói chỉ bị loại đúng lúc hệ đầy, không phải loại ngẫu nhiên độc lập, nên đây không phải
  phép tách Poisson ở S2.46. Kết quả N = λ(1−p_k)·T vẫn đúng, vì Little không cần luồng đến là
  Poisson. Nên hỏi lại giảng viên trước khi nói khác slide trong buổi bảo vệ.
