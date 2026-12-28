# Đối chiếu thí nghiệm

Dữ liệu chính chạy bằng ns-3.47 trên Ubuntu 22.04, với seed gốc 1.
Mỗi lượt phát 1.000.000 gói và bỏ 100.000 gói đầu. E0, E1, E2, E3
và E5 dùng `run=0..9`. E4 dùng `run=0` để lấy trace.

E0 đạt ở cả 13 mức tải. Sai số tương đối lớn nhất ở E0 là 0.203% cho trễ và 0.772% cho mất gói trong các hàng có đánh giá mất gói.
Toàn bộ 75 cấu hình đạt cờ sai số trễ, lệch lớn nhất 2,42% (E2, b = 2, K = 1000).
Có ba hàng `ok_loss=False`, đều ở b = 2, ρ = 0,8, τ = 100: E2 tại K = 500
và K = 700, E5 tại K = 433.

## E0 và E1 ở tải quá mức

E0 và E1 quét ρ từ 0,3 đến 1,7. Ở E1, mọi cấu hình đạt cả hai tiêu chí
có đánh giá; sai số lớn nhất là 0,689% cho trễ và 0,672% cho mất gói.
Tại ρ = 1,7, mất gói là 41,16% (b = 1), 43,97% (b = 1,5) và 65,70% (b = 2).
Trễ của b = 2 thấp hơn Poisson từ ρ = 1,4, và của b = 1,5 thấp hơn từ
ρ = 1,1, vì trễ chỉ tính trên gói được nhận.

## E2 với dung lượng lớn

E2 quét K ∈ {5, 10, 20, 50, 100, 200, 500, 700, 1000}. Với b = 2, hai điểm
lớn nhất còn được đánh giá mất gói (P ≥ 0,1%) vượt tiêu chí 5% khi dùng 10
lượt, nên được chạy thêm 50 lượt độc lập (`run=10..59`). Dữ liệu ở
`raw/E2_diagnostic.csv`. Bảng và hình chính E2 vẫn dùng 10 lượt.

| K | Lý thuyết | ns-3, 10 lượt | CI 95% | Sai số | ns-3, 50 lượt | CI 95% | Sai số |
|---:|---:|---:|:---|---:|---:|:---|---:|
| 500 | 0.638156% | 0.720167% | [0.626113%, 0.814221%] | 12.85% | 0.646167% | [0.610399%, 0.681934%] | 1.26% |
| 700 | 0.173999% | 0.228678% | [0.160501%, 0.296855%] | 31.42% | 0.172402% | [0.156727%, 0.188078%] | 0.92% |

Cả hai nhóm 50 lượt đạt tiêu chí và CI chứa giá trị lý thuyết. Nguyên nhân
lệch ở 10 lượt là biến thiên thống kê: gói mất đi theo từng đợt dài, càng rõ
khi K lớn. Nguồn đến không phụ thuộc K, nên các K khác nhau với cùng `run`
nhận cùng một chuỗi gói đến. Vì vậy việc E2 lệch lên ở cả K = 500, 700 và
1000 không phải ba bằng chứng độc lập về một sai lệch hệ thống.

Các điểm có lý thuyết dưới 0,1% (b = 1 từ K = 50, b = 1,5 từ K = 200, b = 2
tại K = 1000) chỉ báo số liệu. Nhiều điểm trong đó mất 0 gói ở cả 10 lượt.

Tái lập lượt bổ sung, từ gốc repo với venv đang bật và `NS3_DIR` đã trỏ đến
ns-3 đã cấu hình:

```bash
PYTHONPATH=mmpp-queue python - <<'PYTHON'
import csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from analyze import summarize
from run import FIELDS, run_point, sweep_points

points = [point for point in sweep_points('E2') if point['b'] == 2 and point['K'] in (500, 700)]
jobs = [(point, run) for point in points for run in range(10, 60)]

def run_diagnostic(job):
    point, run = job
    return {'name': 'E2_diagnostic', **run_point(point, run)}

# Chạy lần đầu để build trước khi khởi tạo các worker.
rows = [run_diagnostic(jobs[0])]
with ThreadPoolExecutor(max_workers=6) as pool:
    rows.extend(pool.map(run_diagnostic, jobs[1:]))

output = Path('mmpp-queue/results/raw/E2_diagnostic.csv')
with output.open('w', newline='') as stream:
    writer = csv.DictWriter(stream, fieldnames=('name', *FIELDS), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)

print(summarize([output])[['b', 'K', 'n', 'loss_mean', 'loss_ci', 'theory_loss', 'err_loss', 'delay_mean', 'theory_T', 'err_T']].to_string(index=False))
PYTHON
```

## E5 và ngưỡng mất gói 1%

K được chọn từ lời giải Markov. CI trong bảng là khoảng tin cậy 95%
cho trung bình giữa các lượt ns-3. Mọi cột mất gói đều dùng phần trăm.

| b | K | Lý thuyết tại K−1 | Lý thuyết tại K | ns-3, 10 lượt | CI 95% |
|---:|---:|---:|---:|---:|:---|
| 1 | 14 | 1.150093% | 0.911686% | 0.910611% | [0.889917%, 0.931305%] |
| 1.5 | 91 | 1.010719% | 0.983299% | 1.009956% | [0.996465%, 1.023446%] |
| 2 | 433 | 1.000491% | 0.993848% | 1.090767% | [1.003402%, 1.178132%] |

Tại b = 1,5, trung bình 10 lượt vượt 1% và CI cắt qua ngưỡng.
Tại b = 2, cả CI của 10 lượt nằm trên ngưỡng. Trung bình lệch
9.75% so với lý thuyết, vượt tiêu chí 5%.
Mất gói ở K lớn tập trung vào những đợt pha tốc độ cao đủ dài để
lấp đầy hệ thống. Các gói mất trong cùng đợt có tương quan, vì vậy
1.000.000 gói không tương đương với 1.000.000 quan sát độc lập của mất gói.

## Kiểm tra bổ sung bằng các lượt độc lập

Dùng thêm 50 lượt cho mỗi cấu hình b > 1, với `run=10..59`.
Dữ liệu ở `raw/E5_diagnostic.csv`. Bảng và hình chính E5 dùng
10 lượt theo plan.

| b | K | ns-3, 50 lượt | CI 95% | Sai số tương đối |
|---:|---:|---:|:---|---:|
| 1.5 | 91 | 0.996302% | [0.976216%, 1.016388%] | 1.32% |
| 2 | 433 | 1.010809% | [0.964956%, 1.056662%] | 1.71% |

Cả hai CI bổ sung chứa giá trị lý thuyết và đều cắt qua 1%.
Sai số tại b = 2 giảm dưới 5% với nhóm lượt độc lập, phù hợp với
biến thiên thống kê của 10 lượt đầu. Độ chính xác hiện có vẫn chưa
phân biệt được mất gói thấp hơn hay cao hơn 1% tại K = 91 và K = 433.
Đây là hai giá trị K tối thiểu theo lý thuyết.

Để tái lập kiểm tra bổ sung, chạy từ gốc repo với venv đang bật
và `NS3_DIR` đã trỏ đến ns-3 đã cấu hình.

```bash
PYTHONPATH=mmpp-queue python - <<'PYTHON'
import csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from analyze import summarize
from run import FIELDS, run_point, sweep_points

points = [point for point in sweep_points('E5') if point['b'] > 1]
jobs = [(point, run) for point in points for run in range(10, 60)]

def run_diagnostic(job):
    point, run = job
    return {'name': 'E5_diagnostic', **run_point(point, run)}

# Chạy lần đầu để build trước khi khởi tạo các worker.
rows = [run_diagnostic(jobs[0])]
with ThreadPoolExecutor(max_workers=6) as pool:
    rows.extend(pool.map(run_diagnostic, jobs[1:]))

output = Path('mmpp-queue/results/raw/E5_diagnostic.csv')
output.parent.mkdir(parents=True, exist_ok=True)
with output.open('w', newline='') as stream:
    writer = csv.DictWriter(stream, fieldnames=('name', *FIELDS), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)

print(summarize([output])[['b', 'K', 'loss_mean', 'loss_ci', 'err_loss']])
PYTHON
```
