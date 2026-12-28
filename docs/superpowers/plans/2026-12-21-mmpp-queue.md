# MMPP-2/M/1/K Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Đo bằng ns-3 ảnh hưởng của nguồn đến bùng nổ (MMPP-2) lên mất gói và trễ của hàng đợi hữu hạn, đối chiếu với lời giải Markov, và nộp quyển báo cáo, code, kết quả.

**Architecture:** Hai node point-to-point, ứng dụng nguồn MMPP viết riêng gửi thẳng qua `NetDevice` (không IP/UDP). Hàng đợi là `DropTailQueue` của thiết bị. `theory.py` giải chuỗi Markov (n, pha). `run.py` quét tham số và chạy ns-3 song song, `analyze.py` gộp và so với lý thuyết, `plot.py` vẽ.

**Tech Stack:** ns-3 (C++, CMake) trên Ubuntu WSL2; Python 3 với numpy, scipy, pandas, matplotlib, pytest.

**Spec:** `docs/superpowers/specs/2026-12-07-mmpp-queue-design.md` (đã duyệt). Người thực hiện đọc cả spec.

## Trạng thái triển khai

Task 1–6 đã thực hiện trên Ubuntu 22.04 với ns-3.47. Ubuntu đã có sẵn trong workspace, nên không cần cài WSL2 cho lần chạy này. ns-3 và venv dùng đường dẫn tạm `/tmp/ns-3.47` và `/tmp/mmpp-venv`. Hướng dẫn cài và chạy lại nằm ở [README](../../../mmpp-queue/README.md). Điểm E5 vượt sai số 5% và lượt kiểm tra bổ sung được ghi trong [ghi chú kết quả](../../../mmpp-queue/results/notes.md). Task 7 được để lại theo yêu cầu của người dùng.

## Global Constraints

- Link 10 Mbps, kích thước gói trên dây S ~ Exp(1000 byte), μ = 1250 gói/s, trễ truyền lan 0, `Mtu` = 65535.
- Payload = max(0, round(S) − 2) vì header PPP 2 byte. Gửi bằng `NetDevice::Send` với protocol `0x0800`, không IP/UDP.
- K là sức chứa hệ thống gồm gói đang phục vụ: `DropTailQueue` `MaxSize` = (K − 1) gói; chỉ chấp nhận K ≥ 2.
- MMPP-2 đối xứng: λ_cao = b·λ̄, λ_thấp = (2 − b)·λ̄, 1 ≤ b ≤ 2, ρ = λ̄/μ, thời gian pha trung bình τ/μ (r = μ/τ). Pha đầu chọn 50/50.
- Xác suất mất gói lý thuyết P = Σj λj·π(K, j) / λ̄ (không phải xác suất hàng đợi đầy).
- Mỗi điểm: 10 lần chạy (`RngRun` khác nhau), mỗi lần phát 10^6 gói, bỏ 10% đầu làm warm-up, báo trung bình và khoảng tin cậy 95%.
- Đơn vị: goodput Mbps, one-way delay ms (nội bộ code dùng giây), queue occupancy gói, loss %.
- Đạt: lý thuyết b = 1 trùng công thức M/M/1/K (sai khác < 1e-9); E0 đạt trước khi chạy thí nghiệm khác; sai số tương đối ns-3 so với lý thuyết ≤ 5% cho trễ, và cho mất gói khi P ≥ 0.1%; số liệu và đồ thị trong báo cáo sinh từ dữ liệu thô; một lệnh chạy lại toàn bộ.
- Mỗi commit dùng `git -c user.name="Luong Son Tung" -c user.email="SonTung2k5@users.noreply.github.com"` (repo công khai). Không `git push` khi chưa hỏi người dùng.
- Mã nguồn đặt trong `D:\CSKTM\mmpp-queue\`. Lệnh Python và ns-3 chạy trong Ubuntu WSL2.

## Review Focus

1. ρ = 1 đúng bằng 1 với b = 1 (công thức đóng chia 0/0): lý thuyết vẫn đúng, P = 1/(K+1). Test ở Task 2.
2. b = 2 nên λ_thấp = 0: không rút thời gian đến từ tốc độ 0. Test ở Task 2 và Task 3.
3. K = 1 hoặc K < 1: ns-3 từ chối với thông báo rõ, không chạy với hàng đợi sức chứa 0. Test ở Task 3.
4. Điểm không quan sát được gói mất nào (ρ thấp, K lớn): gộp và so sánh không chia 0, bỏ qua phép so mất gói. Test ở Task 5.
5. Cùng `--run` thì hai lần chạy cho đúng cùng kết quả (tái lập). Test ở Task 3.

---

### Task 1: Môi trường

**Files:**
- Create: `mmpp-queue/requirements.txt`, `mmpp-queue/README.md`
- Modify: `CLAUDE.md`, `AGENTS.md` (hai file giữ cùng nội dung)

**Interfaces:**
- Produces: biến môi trường `NS3_DIR` trỏ tới thư mục ns-3 đã build (đặt trong `~/ns-3`, không đặt dưới `/mnt/d` vì build chậm); venv `~/.venvs/mmpp` có đủ thư viện.

- [x] **Step 1: Cài Ubuntu WSL2.** Việc này cần quyền quản trị và khởi động lại, người dùng tự chạy `wsl --install -d Ubuntu` rồi báo kết quả. Kiểm tra: `wsl -l -v` có `Ubuntu` với `VERSION 2`.
- [x] **Step 2: Cài ns-3.** Trong Ubuntu: `sudo apt install g++ cmake ninja-build python3 python3-venv git`; tải bản ns-3 ổn định mới nhất từ trang chính thức nsnam.org (hỏi người dùng trước khi tải, nêu tên file, nguồn, kích thước), giải nén vào `~/ns-3`, `./ns3 configure --enable-examples && ./ns3 build`. Kiểm tra: `./ns3 run hello-simulator` in `Hello Simulator`.
- [x] **Step 3: Tạo venv** `~/.venvs/mmpp` và `requirements.txt` gồm numpy, scipy, pandas, matplotlib, pytest. Kiểm tra: `python -c "import numpy, scipy, pandas, matplotlib, pytest"` không lỗi.
- [x] **Step 4: Viết `README.md`** (cài đặt, `export NS3_DIR=~/ns-3`, lệnh chạy sẽ bổ sung ở Task 6). Sửa `CLAUDE.md` và `AGENTS.md`: thư mục đã là git repo, trạng thái "thiết kế đã duyệt, đang thực hiện", thêm `mmpp-queue/` và `docs/superpowers/plans/` vào cây thư mục.
- [x] **Step 5: Commit** `git add mmpp-queue CLAUDE.md AGENTS.md` với message `chore: set up environment notes`.

### Task 2: Lời giải lý thuyết `theory.py`

**Files:**
- Create: `mmpp-queue/theory.py`
- Test: `mmpp-queue/test_theory.py`

**Interfaces:**
- Produces:
  - `class Metrics(NamedTuple)`: `loss, N, Nq, lam_eff, T, Tq` (tất cả `float`; T, Tq tính bằng giây).
  - `MU: float = 1250.0`
  - `mmpp_rates(rho: float, b: float, tau: float, mu: float = MU) -> tuple[float, float, float]` trả `(lam0, lam1, r)`.
  - `solve_mmpp_mm1k(lam0: float, lam1: float, r: float, mu: float, K: int) -> Metrics`
  - `mm1k(rho: float, K: int, mu: float = MU) -> Metrics` (công thức đóng, slide 3.51–3.56 và Little)
  - `mmpp_metrics(rho: float, b: float, tau: float, K: int, mu: float = MU) -> Metrics`
  - `min_buffer(rho: float, b: float, tau: float, target: float = 0.01, kmax: int = 2000, mu: float = MU) -> int | None` (K nhỏ nhất có `loss <= target`, `None` nếu không có trong `kmax`).

- [x] **Step 1: Viết test thất bại** trong `test_theory.py`:
  - `test_b1_matches_closed_form`: với ρ ∈ {0.3, 0.8, 1.1}, K ∈ {2, 20}, mọi trường của `mmpp_metrics(rho, 1.0, 100, K)` bằng `mm1k(rho, K)` với `abs < 1e-9`.
  - `test_rho_exactly_one`: `mm1k(1.0, 20).loss == pytest.approx(1/21)` và `mmpp_metrics(1.0, 1.0, 100, 20).loss == pytest.approx(1/21)`.
  - `test_littles_law`: `T == pytest.approx(N / lam_eff)` và `Tq == pytest.approx(Nq / lam_eff)` cho b = 1.5.
  - `test_b2_zero_low_rate`: `mmpp_rates(0.8, 2.0, 100)[0] == 0.0` và `mmpp_metrics(0.8, 2.0, 100, 20)` hữu hạn, `0 < loss < 1`.
  - `test_burstiness_increases_loss`: ρ = 0.8, K = 20, τ = 100: `loss(b=1) < loss(b=1.5) < loss(b=2)`.
  - `test_fast_switching_limit`: τ = 1e-3, b = 2, ρ = 0.8, K = 20: `loss` trong 1% tương đối so với `mm1k(0.8, 20).loss`.
  - `test_min_buffer`: `min_buffer(0.8, 2.0, 100) > min_buffer(0.8, 1.0, 100)`, và `min_buffer(0.8, 1.0, 100)` thoả `mm1k(0.8, K).loss <= 0.01 < mm1k(0.8, K-1).loss`.
- [x] **Step 2: Chạy** `pytest mmpp-queue/test_theory.py -v`. Mong đợi: FAIL vì chưa có module.
- [x] **Step 3: Cài đặt** các hàm trên theo mục 5.3 của spec. Dùng ma trận thưa của scipy, thay một phương trình cân bằng bằng điều kiện Σπ = 1; không dùng ma trận dày vì K tới 2000.
- [x] **Step 4: Chạy lại** lệnh trên. Mong đợi: tất cả PASS.
- [x] **Step 5: Commit** `feat: add MMPP-2/M/1/K Markov solver`.

### Task 3: Mô phỏng ns-3 `mmpp-queue.cc`

**Files:**
- Create: `mmpp-queue/ns3/mmpp-queue.cc` (sao chép vào `$NS3_DIR/scratch/` khi chạy; `run.py` làm việc này)

**Interfaces:**
- Consumes: `theory.mmpp_metrics`, `theory.mm1k` để kiểm tra bằng tay.
- Produces: chương trình nhận `--rho --b --tau --K --run --nPackets=1000000 --traceSeconds=2 --trace=<path hoặc rỗng> --header`. In ra stdout đúng một dòng CSV, cột theo thứ tự: `rho,b,tau,K,run,sent,dropped,received,loss,mean_delay_s,mean_nq,goodput_mbps`. Các số liệu chỉ tính trên gói phát sau warm-up (10% số gói đầu). `--header` in thêm dòng tiêu đề trước. Khi có `--trace`, ghi `time_s,nq` mỗi lần số gói chờ đổi trong `traceSeconds` giây sau warm-up.

- [x] **Step 1: Cài đặt `class MmppSource : public Application`** gồm các attribute `Lambda0`, `Lambda1`, `SwitchRate`, `WireMean` (byte), `NPackets`; khi đổi pha thì huỷ sự kiện đến đang chờ và rút lại theo tốc độ pha mới; không lập lịch gói đến khi tốc độ bằng 0. Gói gửi bằng `Send()` của thiết bị; `Send()` trả `false` thì tính là mất. Dừng sau đúng `NPackets` gói.
- [x] **Step 2: Cài đặt `main`:** hai node, `PointToPointHelper` 10 Mbps, trễ 0, `Mtu` 65535, `DropTailQueue<Packet>` `MaxSize` `(K-1)p`; từ chối `K < 2` bằng thông báo lỗi và thoát với mã khác 0. Trễ = thời điểm `MacRx` ở thiết bị nhận trừ thời điểm gọi `Send()` (lưu theo `Packet::GetUid()`, xoá khi mất hoặc khi nhận). `mean_nq` là trung bình theo thời gian của trace `PacketsInQueue` từ hết warm-up đến lúc gói cuối được phát. `goodput_mbps` là byte payload nhận được trong cùng khoảng đó. Chạy `Simulator::Run()` tới hết sự kiện để không còn gói đang bay.
- [x] **Step 3: Build và chạy lỗi.** Chép file vào `$NS3_DIR/scratch`, `./ns3 build`. Chạy `--K=1`. Mong đợi: mã thoát khác 0 và thông báo nêu K phải ≥ 2.
- [x] **Step 4: Kiểm tra tái lập.** Chạy hai lần `--rho=0.8 --b=1.5 --tau=100 --K=20 --run=3 --nPackets=200000`. Mong đợi: hai dòng giống hệt nhau.
- [x] **Step 5: Kiểm tra E0 (Poisson).** Chạy `--b=1 --rho=0.8 --K=20 --nPackets=1000000` với `--run` từ 0 đến 9; trung bình 10 lần. Mong đợi: `sent == 900000`; `loss`, `mean_delay_s`, `mean_nq` lệch ≤ 5% so với `theory.mm1k(0.8, 20)` (`loss`, `T`, `Nq`). Nếu lệch thì sửa ở đây, chưa sang task khác.
- [x] **Step 6: Kiểm tra bùng nổ.** Chạy `--b=2 --tau=100 --rho=0.8 --K=20` (10 lần). Mong đợi: chạy xong, `sent == 900000`, `loss` lớn hơn của b = 1, và các số lệch ≤ 5% so với `theory.mmpp_metrics(0.8, 2, 100, 20)`.
- [x] **Step 7: Kiểm tra quá tải.** Chạy `--b=1 --rho=1.1 --K=20`. Mong đợi: kết thúc, `goodput_mbps` không vượt 10.
- [x] **Step 8: Commit** `feat: add ns-3 MMPP finite-buffer queue simulation`.

### Task 4: Bộ chạy thí nghiệm `run.py`

**Files:**
- Create: `mmpp-queue/run.py`
- Test: `mmpp-queue/test_run.py`

**Interfaces:**
- Consumes: `theory.min_buffer`, và chương trình ns-3 ở Task 3.
- Produces:
  - `sweep_points(name: str) -> list[dict]`, mỗi dict có khoá `rho, b, tau, K`; `name` ∈ `E0..E5`.
  - `parse_output(line: str) -> dict` (các cột ở Task 3, số đã đổi kiểu).
  - `run_point(point: dict, run: int, n_packets: int = 1_000_000, trace: str | None = None) -> dict`
  - `run_sweep(name: str, jobs: int = os.cpu_count()) -> None`: chạy 10 lần mỗi điểm song song, thêm cột `name`, ghi `results/raw/<name>.csv`; E4 chạy một lần (`run=0`) cho mỗi b và ghi thêm `results/raw/E4_b<b>.trace.csv`.
  - Lệnh `python run.py E0|E1|E2|E3|E4|E5`. Lệnh `all` được thêm ở Task 5.
- Định nghĩa điểm (tất cả `tau = 100` nếu bảng spec không quét τ): E0 là ρ ∈ {0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7}, b = 1, K = 20. E1 cùng dải ρ, K = 20, b ∈ {1.5, 2} (dữ liệu b = 1 lấy từ E0 vì cấu hình trùng). E2 là ρ = 0.8, K ∈ {5, 10, 20, 50, 100, 200, 500, 700, 1000}, b ∈ {1, 1.5, 2}. E3 là ρ = 0.8, K = 20, b = 2, τ ∈ {1, 10, 100, 1000}. E4 là ρ = 0.8, K = 20, b ∈ {1, 2}. E5 là ρ = 0.8, b ∈ {1, 1.5, 2}, K = `min_buffer(0.8, b, 100)`.

- [x] **Step 1: Viết test thất bại** trong `test_run.py`: `test_sweep_sizes` (E0 13 điểm, E1 26, E2 27, E3 4, E4 2, E5 3); `test_e0_all_poisson` (mọi `b == 1`); `test_e5_uses_theory` (K của mỗi điểm bằng `min_buffer(0.8, b, 100)`); `test_parse_output` với dòng mẫu `0.8,1.5,100,20,3,900000,2100,897900,0.002333,0.0041,1.7,6.9` cho `loss == 0.002333` và `K == 20`.
- [x] **Step 2: Chạy** `pytest mmpp-queue/test_run.py -v`. Mong đợi: FAIL.
- [x] **Step 3: Cài đặt** các hàm trên. `run_point` đặt `RngRun` bằng `--run`, gọi `./ns3 run` hoặc binary đã build trong `$NS3_DIR`, và chép `ns3/mmpp-queue.cc` vào `$NS3_DIR/scratch` trước khi build.
- [x] **Step 4: Chạy lại** test. Mong đợi: PASS.
- [x] **Step 5: Chạy thử** `python mmpp-queue/run.py E4` (nhanh nhất, 2 lần chạy). Mong đợi: có `results/raw/E4.csv` và hai file trace, mỗi trace khoảng vài nghìn dòng.
- [x] **Step 6: Commit** `feat: add experiment runner`.

### Task 5: Phân tích và vẽ `analyze.py`, `plot.py`

**Files:**
- Create: `mmpp-queue/analyze.py`, `mmpp-queue/plot.py`
- Modify: `mmpp-queue/run.py` (thêm lệnh `all`)
- Test: `mmpp-queue/test_analyze.py`

**Interfaces:**
- Consumes: cột CSV thô của Task 4, `theory.mmpp_metrics`.
- Produces:
  - `aggregate(raw: pd.DataFrame) -> pd.DataFrame`: nhóm theo `name, rho, b, tau, K`; với mỗi số đo `loss, delay, nq, goodput` ghi `<x>_mean`, `<x>_ci` (nửa độ rộng khoảng 95%, phân phối t của scipy), thêm `n`.
  - `compare(agg: pd.DataFrame) -> pd.DataFrame`: thêm `theory_loss, theory_T, theory_Nq, err_loss, err_T, err_nq` (sai số tương đối) và `ok_loss, ok_T`. `ok_loss` là `None` khi `theory_loss < 1e-3` (còn khi `theory_loss ≥ 1e-3` mà không quan sát được gói mất thì là `False`); `ok_T` luôn tính. Đạt khi sai số ≤ 0.05.
  - `plot_all(agg: pd.DataFrame, raw_dir: str, out_dir: str) -> None`: ghi `e0_poisson.png`, `e1_load.png`, `e2_buffer.png`, `e3_timescale.png`, `e4_queue_trace.png`, `e5_min_buffer.png` vào `results/figures/`; ns-3 vẽ điểm kèm thanh sai số, lý thuyết vẽ đường liền.
  - Lệnh `python analyze.py` ghi `results/summary.csv` (kết quả `compare`). `plot_all` vẽ b = 1 của E1 từ dữ liệu E0.
  - Lệnh `python run.py all`: chạy E0, so với lý thuyết bằng `analyze.compare`, dừng với lỗi nếu có hàng `ok_loss` hoặc `ok_T` bằng `False`; rồi chạy E1–E5, rồi `analyze` và `plot_all`.

- [x] **Step 1: Viết test thất bại** trong `test_analyze.py`: `test_aggregate_ci` (10 giá trị cho trước, `loss_ci == t.ppf(0.975, 9) * std / sqrt(10)`); `test_compare_ok_and_fail` (hàng đúng lý thuyết cho `ok_T is True`, hàng lệch 20% cho `False`); `test_compare_skips_rare_loss` (hàng có `theory_loss < 1e-3` cho `ok_loss is None`, không ném lỗi); `test_compare_fails_missing_loss` (`loss_mean == 0` khi `theory_loss ≥ 1e-3` cho `ok_loss is False`).
- [x] **Step 2: Chạy** `pytest mmpp-queue/test_analyze.py -v`. Mong đợi: FAIL.
- [x] **Step 3: Cài đặt** `aggregate`, `compare`, `plot_all`, và lệnh `all` trong `run.py`.
- [x] **Step 4: Chạy lại** test. Mong đợi: PASS.
- [x] **Step 5: Kiểm tra hình** trên dữ liệu E4 thật: chạy `plot_all` và mở `e4_queue_trace.png`; mong đợi thấy hai trace, b = 2 dài và dao động mạnh hơn b = 1.
- [x] **Step 6: Commit** `feat: add analysis and plotting`.

### Task 6: Chạy đầy đủ và đối chiếu

**Files:**
- Modify: `mmpp-queue/README.md` (thêm lệnh chạy lại)
- Create: `mmpp-queue/results/` (CSV thô, `summary.csv`, hình)

**Interfaces:**
- Consumes: toàn bộ task trước.

- [x] **Step 1: Chạy cổng E0.** `python mmpp-queue/run.py E0`, rồi `python mmpp-queue/analyze.py`. Mong đợi: mọi hàng E0 có `ok_T == True` và `ok_loss` là `True` hoặc `None`. Nếu không, quay lại Task 3.
- [x] **Step 2: Chạy** `python mmpp-queue/run.py all` (tổng cộng 732 lần chạy; thời gian chưa đo, đo ở lần chạy E4 và E0 rồi ước lượng trước khi chạy hết, báo người dùng). Mong đợi: có `results/raw/E0..E5.csv`, `results/summary.csv`, sáu hình.
- [x] **Step 3: Rà `summary.csv`.** Liệt kê hàng có `ok_T` hoặc `ok_loss` bằng `False`. Với mỗi hàng, ghi nguyên nhân (nhiễu thống kê, mất gói quá hiếm, hay lỗi mô hình) vào `results/notes.md`; lỗi mô hình thì sửa và chạy lại phần liên quan. Nhớ rằng khoảng tin cậy 95% làm khoảng 5% điểm nằm ngoài do ngẫu nhiên.
- [x] **Step 4: Xác nhận tái lập.** Chạy lại `python mmpp-queue/run.py E4`; mong đợi file CSV giống hệt lần trước. Cập nhật `README.md`.
- [x] **Step 5: Commit** `results: add experiment data, figures, summary` (kiểm tra kích thước thư mục `results/` trước khi `git add`; nếu trace lớn hơn vài MB thì báo người dùng).

### Task 7: Quyển báo cáo

**Files:**
- Create: `report/` (định dạng theo yêu cầu người dùng)

**Interfaces:**
- Consumes: `results/summary.csv`, `results/figures/*.png`, mục 9 của spec (survey).

- [ ] **Step 1: Hỏi người dùng** định dạng (Word, PDF, LaTeX), độ dài, mẫu, ngôn ngữ của quyển báo cáo. Chưa viết khi chưa có câu trả lời.
- [ ] **Step 2: Đọc toàn văn** các tài liệu ở mục 9 của spec, sửa trích dẫn nào sai (ghi thông tin tìm kiếm chưa đủ cho Heffes & Lucantoni và MMPP cookbook).
- [ ] **Step 3: Viết báo cáo** theo chương: giới thiệu; survey; mô hình và lời giải (mục 5 spec); phương pháp ns-3 (mục 6); kết quả E0–E5 kèm bảng sai số từ `summary.csv`; thảo luận (giới hạn: MMPP-2 không tự đồng dạng, mất gói hiếm, các điểm ngoài khoảng tin cậy); kết luận trả lời hai câu hỏi nghiên cứu. Số liệu lấy từ `summary.csv`, không nhập tay.
- [ ] **Step 4: Kiểm tra** mỗi số trong báo cáo khớp `summary.csv` và mỗi hình là file trong `results/figures/`.
- [ ] **Step 5: Commit** `docs: add report`.
