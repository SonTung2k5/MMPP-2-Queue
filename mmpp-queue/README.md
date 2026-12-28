# Mô phỏng MMPP-2/M/1/K

Mô phỏng một hàng đợi FIFO hữu hạn trên ns-3 và đối chiếu với lời giải Markov.
Chạy các lệnh của repo từ thư mục gốc.

## Chuẩn bị Ubuntu

Trên Windows, cài Ubuntu WSL2 nếu cần. Chạy `wsl --install -d Ubuntu`
trong PowerShell có quyền quản trị và kiểm tra `wsl -l -v` sau khi cài.

```bash
sudo apt install g++ python3 python3-venv git
python3 -m venv ~/.venvs/mmpp
source ~/.venvs/mmpp/bin/activate
python -m pip install -r mmpp-queue/requirements.txt 'cmake>=3.25' ninja
```

Tải và giải nén [ns-3.47](https://www.nsnam.org/releases/ns-3-47/download/)
trong thư mục home của Ubuntu. Chạy từ thư mục mã nguồn ns-3 vừa giải nén.

```bash
export NS3_DIR="$PWD"
./ns3 configure -d release --enable-modules=point-to-point --enable-examples
./ns3 build -j 4
./ns3 run hello-simulator
```

`NS3_DIR` phải trỏ tới thư mục chứa tệp `ns3` và thư mục `scratch/`.
Đặt lại biến này khi mở terminal mới.

## 1. Nắm các tham số trước khi chạy

| Tham số | Ý nghĩa | Ví dụ |
|---|---|---|
| `rho` | Tải trung bình, bằng tốc độ đến chia tốc độ phục vụ | `0.8` |
| `b` | Tốc độ đến pha cao chia tốc độ đến trung bình | `1` là Poisson, `2` là nguồn có pha im lặng |
| `tau` | Thời gian mỗi pha trung bình, tính bằng số lần thời gian phục vụ | `100` |
| `K` | Số gói tối đa trong cả hệ thống, gồm gói đang truyền | `20` nghĩa là tối đa 19 gói chờ |
| `run` | Chỉ số luồng con ngẫu nhiên cho lần lặp | `0` đến `9` |

Đường truyền 10 Mbps gửi trung bình 1.000 byte trên dây mỗi gói, nên
`μ = 10.000.000 / (8 × 1.000) = 1.250 gói/s`. Với `ρ = 0.8`, tốc độ
đến trung bình là 1.000 gói/s. Nếu `b = 1.5`, pha cao có tốc độ
1.500 gói/s và pha thấp 500 gói/s. Hai pha chiếm thời gian dài hạn
bằng nhau, nên tải trung bình giữ nguyên. Với `τ = 100`, mỗi pha kéo dài
trung bình `100/1.250 = 0,08 s`. Có thể đổi riêng `b` hoặc `τ` để
thấy ảnh hưởng của độ mạnh và thời gian kéo dài của đợt bùng nổ.

## 2. Tính kết quả lý thuyết

```bash
python -m pytest mmpp-queue -v
PYTHONPATH=mmpp-queue python - <<'PY'
from theory import mm1k, mmpp_metrics, min_buffer

print(mm1k(0.8, 20))
for b in (1, 1.5, 2):
    print(b, mmpp_metrics(0.8, b, 100, 20), min_buffer(0.8, b, 100))
PY
```

Trong `theory.py`, một trạng thái `(n, j)` ghi số gói trong hệ thống
và pha của nguồn. Gói đến chuyển `n → n+1` nếu `n < K`. Một lần phục
vụ xong chuyển `n → n−1` nếu `n > 0`. Đổi pha giữ nguyên `n`. Gói đến
lúc đầy bị loại và giữ nguyên trạng thái, nên sự kiện này không tạo ô
chuyển trạng thái trong ma trận tốc độ.

Bộ giải dựng ma trận thưa, giải `Qᵀπ = 0` với tổng xác suất bằng 1.
Ví dụ ở `K = 20` có 42 trạng thái. Để tính mất gói, nhân xác suất
đầy trong từng pha với tốc độ đến của pha đó, cộng lại rồi chia cho
tốc độ đến trung bình. Cách này cho pha cao trọng số lớn hơn vì
nhiều gói được phát trong pha đó. Trễ trung bình bằng số gói trong
hệ thống chia tốc độ gói được nhận, theo định luật Little. Khi `b = 1`,
kiểm thử xác nhận kết quả trùng công thức M/M/1/K. Với `ρ = 1`,
mọi mức chiếm dụng đồng đều và `P(mất) = 1/(K + 1)`.

## 3. Chạy một cấu hình ns-3 bằng tay

Từ thư mục gốc repo, chép nguồn vào scratch. Chạy hai lệnh `run` từ
thư mục ns-3 để so sánh cấu hình hợp lệ với lỗi đầu vào.

```bash
cp mmpp-queue/ns3/mmpp-queue.cc "$NS3_DIR/scratch/"
(
    cd "$NS3_DIR"
    ./ns3 build mmpp-queue
    ./ns3 run --no-build mmpp-queue -- --K=1
    ./ns3 run --no-build mmpp-queue -- --rho=0.8 --b=2 --tau=100 --K=20 --run=0 --header
)
```

Lệnh `--K=1` báo lỗi. Lệnh hợp lệ in tiêu đề và một dòng CSV. Với mặc định
1.000.000 lần phát, kỳ vọng `sent = 900000` và `sent = dropped + received`.
Chạy lại cùng tham số và `run` để xác nhận dòng CSV giống hệt.

Nguồn tạo hai bộ hẹn giờ độc lập cho lần đến và lần đổi pha. Nếu đổi
pha trước khi có gói, nguồn hủy lịch đến cũ và lấy thời gian chờ mới.
Trong pha có tốc độ bằng 0, chỉ có lịch đổi pha. Kích thước gói trên
dây lấy từ phân phối mũ, làm tròn theo byte và tính cả 2 byte PPP.
Vì tốc độ truyền cố định, thời gian truyền xấp xỉ phân phối mũ. Phép
làm tròn, giới hạn dưới hai byte, MTU và đồng hồ rời rạc của ns-3 tạo
sai khác nhỏ so với phân phối mũ liên tục trong lý thuyết.

Các số đếm gửi, nhận, rớt và trễ theo nhóm gói được phát sau warm-up.
Các gói này được theo tới lúc nhận xong, kể cả sau lần phát cuối.
Độ dài hàng đợi trung bình lấy diện tích dưới trace **số gói chờ**
chia thời gian đo từ hết warm-up đến lần phát cuối. Goodput đếm byte
payload thực nhận **trong khoảng thời gian đó**, rồi đổi sang Mbps.

## 4. Chạy theo từng thí nghiệm

```bash
python mmpp-queue/run.py E0 --jobs 8
python mmpp-queue/analyze.py
```

Mở `mmpp-queue/results/summary.csv`. E0 đạt khi cả bảy hàng có
`ok_T=True` và các ô `ok_loss` là `True` hoặc để trống. Sau khi E0
đạt, có thể chạy từng thí nghiệm bằng cách thay `E0` trong lệnh trên.

| Mã | Thay đổi | Cách đọc kết quả |
|---|---|---|
| E0 | Quét tải của nguồn Poisson | So sánh với lý thuyết để kiểm chứng cách mô phỏng và đo |
| E1 | Quét tải cho nguồn bùng nổ | So sánh cùng mức tải với đường Poisson lấy từ E0 |
| E2 | Quét K tại tải 0,8 | Đọc mức giảm mất gói và thay đổi trễ khi tăng dung lượng |
| E3 | Quét τ, giữ b = 2 | Xem ảnh hưởng của thời gian mỗi pha kéo dài |
| E4 | Ghi trace hai giây sau warm-up | Xem hàng đợi khi b = 1 và b = 2, mỗi cấu hình một lần chạy |
| E5 | Tìm K nhỏ nhất theo lý thuyết với mục tiêu mất gói 1% | Đối chiếu số đo tại K tìm được và đọc CI quanh ngưỡng |

Chạy lại trọn bộ từ đầu bằng một lệnh. Lệnh kiểm tra E0 trước khi
chuyển sang E1–E5. Với ns-3.47, mỗi cấu hình định lượng có 10 lần
lặp, tổng cộng 552 lượt kể cả hai trace E4.

```bash
python mmpp-queue/run.py all --jobs 8
```

Để gộp và vẽ lại từ CSV đã có, không cần chạy ns-3.

```bash
python mmpp-queue/plot.py
```

## 5. Đọc và tự kiểm tra đầu ra

- `results/raw/E0.csv` đến `E5.csv` chứa một dòng cho mỗi lượt, gồm
  tham số, chỉ số `run`, bộ đếm gói và số đo. `loss = dropped / sent`.
  `mean_delay_s` dùng giây và `mean_nq` dùng gói chờ.
- `results/summary.csv` chứa một dòng cho mỗi cấu hình. Các cột `*_ci`
  là nửa độ rộng khoảng tin cậy 95%, tính bằng
  `t(0,975; n−1) × s / √n`, với `s` là độ lệch chuẩn mẫu giữa các
  lần chạy. E4 chỉ có một lượt nên các ô CI để trống.
- `err_T` và `err_loss` là `|mô phỏng − lý thuyết| / lý thuyết`.
  Cờ đạt dùng ngưỡng 5%. Ô `ok_loss` trống khi mất gói lý thuyết
  dưới 0,1%. Trên ngưỡng đó, mô phỏng không quan sát được gói mất
  thì `ok_loss=False`. CI và cờ sai
  số trả lời hai câu hỏi khác nhau. CI mô tả bất định giữa các lượt,
  còn cờ kiểm tra độ lệch của trung bình so với mốc 5%.
- `results/figures/` có sáu hình chính và `e5_diagnostic.png`, vẽ từng lượt
  của E5 cạnh 50 lượt bổ sung trong `raw/E5_diagnostic.csv`. Điểm và thanh sai số là số đo ns-3,
  đường liền là lý thuyết tại các điểm đã quét. Trục mất gói dùng
  phần trăm, trục trễ dùng mili giây. Ở E4, đường ngang gạch đứt là
  giới hạn 19 gói chờ và mỗi bậc là một khoảng giữ nguyên độ dài hàng đợi.
- Với E5, so sánh mất gói lý thuyết tại `K−1` và `K` để xác nhận
  tính tối thiểu. So sánh trung bình ns-3 và CI với ngưỡng 1% để
  phân biệt trường hợp điểm đo qua ngưỡng với trường hợp có sát ngưỡng.

Có thể kiểm tra tái lập E4 bằng SHA-256 ngay trong repo.

```bash
sha256sum mmpp-queue/results/raw/E4*.csv > /tmp/mmpp-e4.sha
python mmpp-queue/run.py E4 --jobs 2
sha256sum -c /tmp/mmpp-e4.sha
```

Kết quả được tạo bằng ns-3.47 trên Ubuntu 22.04. Xem
[kết quả đối chiếu và phép thử bổ sung E2, E5](results/notes.md) để biết
các cấu hình vượt mức sai số trong 10 lượt ban đầu và cách chạy lại
các lượt độc lập dùng để kiểm tra kết quả đó.
