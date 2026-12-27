# CSKTM • Tính hiệu năng hàng đợi MMPP-2/M/1/k

**Câu hỏi của project** — Khi giữ nguyên mức tải trung bình, tốc độ phục vụ và dung lượng hệ thống, nguồn ON/OFF làm thay đổi **xác suất mất gói** $p_B$, **thời gian chờ trung bình** $T_q$ và **độ trễ trung bình trong hệ thống** $T$ như thế nào so với nguồn Poisson?

**Quy trình tính tay và triển khai trong theory.py**

| Bước | Việc cần làm | Kết quả |
|---|---|---|
| 1 | Khai báo nguồn và hệ thống phục vụ | $\alpha,\beta,\lambda_0,\lambda_1,\mu,k$ |
| 2 | Giải cân bằng cho riêng nguồn | $P_{\mathrm{OFF}},P_{\mathrm{ON}}$ |
| 3 | Tính tốc độ đến trung bình dài hạn | $\bar\lambda$ |
| 4 | Tính mức tải và đặt nguồn Poisson đối chứng | $\rho,\lambda_{\mathrm{Poisson}}$ |
| 5 | Vẽ sơ đồ chuyển trạng thái của cả nguồn và hàng đợi | $2(k+1)$ trạng thái và ma trận $\mathbf Q$ |
| 6 | Giải hệ phương trình cân bằng và chuẩn hóa | Vector xác suất dừng $\boldsymbol\pi$, các xác suất $p_i$ |
| 7 | Tính chỉ số hiệu năng và kiểm tra kết quả | Mất gói, thông lượng, mức bận, số gói, thời gian chờ và độ trễ |

> **Hai lần lập phương trình cân bằng có mục đích khác nhau.** Bước 2 cho biết nguồn bật bao lâu. Bước 6 cho biết khi nguồn bật hoặc tắt, hệ thống có bao nhiêu gói. Chỉ biết tỷ lệ thời gian ON chưa đủ để tính mất gói.

## 1. Khai báo sáu tham số đầu vào

| Ký hiệu | Ý nghĩa | Đơn vị |
|---|---|---|
| $\alpha$ | Tốc độ chuyển từ OFF sang ON | $\mathrm{s}^{-1}$ |
| $\beta$ | Tốc độ chuyển từ ON sang OFF | $\mathrm{s}^{-1}$ |
| $\lambda_0$ | Tốc độ phát sinh gói khi nguồn ở trạng thái 0 | gói/s |
| $\lambda_1$ | Tốc độ phát sinh gói khi nguồn ở trạng thái 1 | gói/s |
| $\mu$ (mu) | Tốc độ phục vụ trung bình của server khi bận | gói/s |
| $k$ | Số gói tối đa trong **toàn hệ thống**, kể cả gói đang được phục vụ | gói |

**Giả thiết của project.** Nguồn chuyển trạng thái độc lập với hàng đợi. Ở mỗi trạng thái, gói đến theo Poisson với tốc độ tương ứng. Với ON/OFF, chọn $\lambda_0=0$ và $\lambda_1>0$. Trong MMPP-2 tổng quát, cả hai tốc độ có thể dương. Giả sử $\alpha,\beta,\mu>0$ và $k$ là số nguyên dương.

Có một server ($c=1$), phục vụ theo thứ tự đến (FIFO). Thời gian phục vụ các gói độc lập, cùng phân phối mũ tham số $\mu$ và độc lập với nguồn. Server làm việc khi có gói. Hàng đợi có $Q=k-1$ chỗ chờ. Gói đến lúc đầy bị loại ngay. Khi nguồn tắt, server tiếp tục xử lý gói đã nhận.

*Đối chiếu slide* — Chapter 3, slide 7, 9–10 và 36. Slide dùng $Q$ cho số chỗ chờ. Tài liệu này dùng chữ đậm $\mathbf Q$ cho ma trận tốc độ chuyển trạng thái ở bước 5.

## 2. Tính tỷ lệ thời gian ON và OFF của riêng nguồn

$\alpha$ và $\beta$ là tốc độ chuyển trạng thái. Thời gian ở mỗi trạng thái có phân phối mũ. Ký hiệu $E$ chỉ kỳ vọng, tức giá trị trung bình.

$$
E[T_{\mathrm{OFF}}]=\frac1\alpha,\qquad
E[T_{\mathrm{ON}}]=\frac1\beta.
$$

Ở trạng thái dừng, số lần bật trung bình mỗi giây bằng số lần tắt trung bình mỗi giây. Nguồn luôn ở một trong hai trạng thái nên tổng xác suất bằng 1.

$$
P_{\mathrm{OFF}}\alpha=P_{\mathrm{ON}}\beta,
\qquad P_{\mathrm{OFF}}+P_{\mathrm{ON}}=1.
$$

Thế $P_{\mathrm{OFF}}=1-P_{\mathrm{ON}}$ vào phương trình đầu, ta được

$$
\boxed{P_{\mathrm{ON}}=\frac{\alpha}{\alpha+\beta}},
\qquad
\boxed{P_{\mathrm{OFF}}=\frac{\beta}{\alpha+\beta}}.
$$

**Kiểm tra trực giác.** Giữ $\beta$ cố định và tăng $\alpha$ thì thời gian OFF trung bình ngắn lại, nên tỷ lệ ON tăng. Nếu cùng giảm cả hai tốc độ đi 10 lần, tỷ lệ ON giữ nguyên nhưng mỗi đợt ON và OFF kéo dài trung bình gấp 10 lần.

*Đối chiếu slide* — Chapter 2, slide 27 về phân phối mũ. Chapter 3, slide 35 về cân bằng luồng xác suất. Việc áp dụng cho nguồn hai trạng thái là phần mở rộng.

## 3. Tính tốc độ đến trung bình $\bar\lambda$

Nhân tốc độ ở mỗi trạng thái với tỷ lệ thời gian nguồn ở trạng thái đó, rồi cộng lại.

$$
\bar\lambda=P_{\mathrm{OFF}}\lambda_0+P_{\mathrm{ON}}\lambda_1
=\frac{\beta\lambda_0+\alpha\lambda_1}{\alpha+\beta}.
$$

Với nguồn ON/OFF của project, $\lambda_0=0$ nên

$$
\boxed{\bar\lambda=P_{\mathrm{ON}}\lambda_1
=\frac{\alpha\lambda_1}{\alpha+\beta}}.
$$

$\bar\lambda$ đếm mọi gói đến, kể cả gói sau đó bị từ chối. Khi vẽ sơ đồ ở bước 5, vẫn phải dùng từng $\lambda_j$ theo trạng thái nguồn. Thay cả hai bằng $\bar\lambda$ sẽ làm mất đặc tính ON/OFF cần nghiên cứu.

## 4. Tính mức tải $\rho$ và thiết lập cùng tải

Theo Chapter 3, slide 10, công thức (3.3), với $c=1$ ta có

$$
\boxed{\rho=\frac{\bar\lambda}{c\mu}=\frac{\bar\lambda}{\mu}}.
$$

$\rho$ đọc là *rho*, không có đơn vị. Đây là tỷ lệ giữa lượng công việc đến và khả năng phục vụ. Chữ $p$ trong $p_i,p_B$ dùng cho xác suất. Với $k$ hữu hạn, có thể khảo sát $\rho\geq1$ vì số gói trong hệ thống luôn bị chặn ở $k$.

**So sánh công bằng.** Giữ cùng $\mu,k$, phân phối thời gian phục vụ và FIFO. Chọn $\lambda_{\mathrm{Poisson}}=\bar\lambda$. Nếu đã ấn định $\rho$ mục tiêu, với $\lambda_0=0$ hãy tính ngược

$$
\lambda_1=\frac{\rho\mu}{P_{\mathrm{ON}}}
=\frac{\rho\mu(\alpha+\beta)}{\alpha}.
$$

Hai nguồn cùng tải có thể có xác suất mất gói và thông lượng khác nhau. Đó là các kết quả cần đo.

## 5. Xây dựng sơ đồ chuyển trạng thái

**M/M/1/k** trong slide 37 là quá trình sinh–tử một chiều. Trạng thái $i$ cho biết số gói trong hệ thống. **MMPP-2/M/1/k** mở rộng thành chuỗi Markov thời gian liên tục (CTMC) với trạng thái $(i,j)$. Ngoài số gói, cần biết nguồn đang ở chế độ nào để xác định tốc độ đến tiếp theo.

- $i=0,1,\ldots,k$ là số gói đang chờ và đang được phục vụ.
- $j=0$ là OFF, $j=1$ là ON.
- Tổng số trạng thái là $2(k+1)$. Chuyển ON/OFF giữ nguyên $i$.

| Sự kiện | Từ | Đến | Tốc độ | Điều kiện |
|---|---|---|---|---|
| Bật nguồn | $(i,0)$ | $(i,1)$ | $\alpha$ | Mọi $i$ |
| Tắt nguồn | $(i,1)$ | $(i,0)$ | $\beta$ | Mọi $i$ |
| Nhận gói | $(i,j)$ | $(i+1,j)$ | $\lambda_j$ | $i<k$ |
| Phục vụ xong | $(i,j)$ | $(i-1,j)$ | $\mu$ | $i>0$ |

### Sơ đồ minh họa với $k=2$ và $\lambda_0=0$

~~~mermaid
flowchart LR
    A["(0,0) OFF"] -->|"α"| D["(0,1) ON"]
    D -->|"β"| A
    B["(1,0) OFF"] -->|"α"| E["(1,1) ON"]
    E -->|"β"| B
    C["(2,0) OFF"] -->|"α"| F["(2,1) ON"]
    F -->|"β"| C
    C -->|"μ"| B
    B -->|"μ"| A
    D -->|"λ₁"| E
    E -->|"μ"| D
    E -->|"λ₁"| F
    F -->|"μ"| E
    style C fill:#fef3c7,color:#78350f
    style F fill:#fecaca,color:#7f1d1d
~~~

Khi đầy, gói mới đến bị mất và trạng thái vẫn là $(k,j)$. Vì vậy không thêm mũi tên nhận gói ở mức $k$. Ta sẽ tính các gói bị loại ở bước 7. Khi trống, server không thể hoàn thành phục vụ nên không có mũi tên $\mu$ đi ra từ mức 0.

### Chuyển sơ đồ thành ma trận $\mathbf Q$

Sắp xếp các trạng thái theo thứ tự $(0,0),(0,1),(1,0),(1,1),\ldots,(k,0),(k,1)$. Nếu đánh số từ 0 trong Python, vị trí của $(i,j)$ là $2i+j$.

1. Tạo ma trận vuông có $2(k+1)$ hàng và từng ấy cột.
2. Với hai trạng thái khác nhau $a,b$, ghi tốc độ từ $a$ đến $b$ vào ô $Q_{ab}$. Ô không có chuyển trạng thái giữ bằng 0.
3. Đặt $Q_{aa}=-\sum_{b\ne a}Q_{ab}$. Mỗi hàng phải cộng lại bằng 0.

*Đối chiếu* — Chapter 3, slide 34–37 cho phương pháp dựng trạng thái và cân bằng. Ma trận cho MMPP-2 được trình bày trong Zukerman, mục 12.5.

## 6. Giải hệ phương trình tìm $\boldsymbol\pi$

Gọi $p_{i,j}$ là tỷ lệ thời gian dài hạn mà hệ thống có đúng $i$ gói **đồng thời** nguồn ở trạng thái $j$. Gom các xác suất theo đúng thứ tự bước 5 thành vector hàng

$$
\boldsymbol\pi=(p_{0,0},p_{0,1},p_{1,0},p_{1,1},\ldots,p_{k,0},p_{k,1}).
$$

### Viết tay từ sơ đồ

Tại từng trạng thái, lấy xác suất trạng thái nhân tổng tốc độ đi ra và cho bằng tổng các luồng xác suất đi vào. Ví dụ với $\lambda_0=0$,

$$
\underbrace{\alpha p_{0,0}}_{\text{bật nguồn}}
=\underbrace{\mu p_{1,0}}_{\text{xử lý xong gói cuối}}
+\underbrace{\beta p_{0,1}}_{\text{tắt nguồn}}.
$$

Tại trạng thái đầy và ON, phương trình là

$$
(\beta+\mu)p_{k,1}=\lambda_1p_{k-1,1}+\alpha p_{k,0}.
$$

Vế trái chỉ gồm tắt nguồn và hoàn thành phục vụ. Gói bị từ chối không đưa hệ thống ra khỏi trạng thái này.

### Giải đồng thời bằng ma trận

$$
\boxed{\boldsymbol\pi\mathbf Q=\mathbf 0},\qquad
\boxed{\sum_{i=0}^{k}(p_{i,0}+p_{i,1})=1}.
$$

Để dùng bộ giải dạng $Ax=b$, lấy $A=\mathbf Q^\mathsf{T}$ (ma trận chuyển vị), $x=\boldsymbol\pi^\mathsf{T}$ và $b$ ban đầu toàn số 0. Thay một hàng của $A$ bằng các số 1 và phần tử tương ứng của $b$ bằng 1. Đây là cách thay một phương trình cân bằng phụ thuộc bằng điều kiện chuẩn hóa.

**Từ xác suất kết hợp về ký hiệu slide.** Cộng hai trạng thái nguồn ứng với cùng số gói.

$$
\boxed{p_i=p_{i,0}+p_{i,1}}.
$$

$p_0$ là xác suất hệ thống trống, $p_k$ là xác suất hệ thống đầy tại một thời điểm ngẫu nhiên. Phân biệt $p_0$ với $P_{\mathrm{OFF}}$. Hệ thống có thể còn gói khi nguồn đã tắt.

## 7. Tính các chỉ số hiệu năng

**Ba kết quả chính để so sánh hai nguồn** là $p_B$, $T_q$ và $T$. Bảng dưới liệt kê thêm các đại lượng để giải thích và kiểm tra kết quả. Tất cả đều xét ở trạng thái dừng.

| Đại lượng | Công thức | Cách đọc và đơn vị |
|---|---|---|
| Xác suất trống $p_0$ | $p_{0,0}+p_{0,1}$ | Tỷ lệ thời gian server rảnh |
| Xác suất đầy $p_k$ | $p_{k,0}+p_{k,1}$ | Tỷ lệ thời gian hệ thống đầy |
| Tốc độ mất gói $\lambda_{\mathrm{loss}}$ | $\lambda_0p_{k,0}+\lambda_1p_{k,1}$ | Số gói bị loại trung bình mỗi giây |
| **Xác suất mất gói $p_B$** | $\lambda_{\mathrm{loss}}/\bar\lambda$ | Tỷ lệ gói bị loại trên tổng số gói đến |
| Thông lượng $\lambda_{\mathrm{eff}}$ | $\bar\lambda(1-p_B)$ | Số gói được nhận và hoàn thành trung bình mỗi giây |
| Số gói đang phục vụ trung bình $N_s$ | $1-p_0$ | Với một server, giá trị này cũng là tỷ lệ thời gian bận |
| Số gói trung bình trong hệ thống $N$ | $\sum_{i=0}^k i\,p_i$ | Gói đang chờ và đang phục vụ |
| Số gói chờ trung bình $N_q$ | $\sum_{i=1}^k(i-1)p_i=N-N_s$ | Gói đang chờ |
| Thời gian phục vụ trung bình $T_s$ | $1/\mu$ | Giây mỗi gói được phục vụ |
| **Thời gian chờ trung bình $T_q$** | $N_q/\lambda_{\mathrm{eff}}$ | Giây từ khi được nhận đến lúc bắt đầu phục vụ |
| **Độ trễ trung bình $T$** | $N/\lambda_{\mathrm{eff}}=T_q+T_s$ | Giây từ khi được nhận đến khi xử lý xong |

### Vì sao $p_B$ có thể khác $p_k$?

$p_k$ trả lời câu hỏi “Nếu nhìn vào một thời điểm ngẫu nhiên thì hệ thống đầy bao lâu trong tổng thời gian?”. $p_B$ trả lời câu hỏi “Trong tất cả gói đã đến, bao nhiêu phần bị loại?”. Khi nguồn OFF hoàn toàn, khoảng thời gian đầy ở trạng thái $(k,0)$ vẫn đóng góp vào $p_k$ nhưng không phát sinh gói mất.

$$
\boxed{p_B=\frac{\lambda_0p_{k,0}+\lambda_1p_{k,1}}{\bar\lambda}}
\quad\xrightarrow{\lambda_0=0}\quad
\boxed{p_B=\frac{p_{k,1}}{P_{\mathrm{ON}}}}.
$$

Chỉ dùng trực tiếp $p_B=p_k$ của slide 39 cho mô hình đối chứng Poisson. Công thức MMPP-2 ở trên theo Zukerman, mục 12.5, phương trình (441).

### Vì sao chia cho $\lambda_{\mathrm{eff}}$ khi tính độ trễ?

Little’s Law đòi hỏi đếm cùng một nhóm gói ở cả hai vế. Gói bị chặn không gia nhập hệ thống, nên $N$ và $N_q$ tương ứng với tốc độ gói **được nhận**. Khi tính $T_q$, vẫn tính cả các gói được phục vụ ngay với thời gian chờ bằng 0.

*Đối chiếu slide* — Chapter 3, slide 9 và 15 cho các quan hệ cộng. Slide 39, công thức (3.55)–(3.56) cho $N,N_q$. Slide 41, công thức (3.62)–(3.63) áp dụng Little’s Law cho lưu lượng được nhận. Với MMPP-2, dùng $\bar\lambda(1-p_B)$ thay cho $\lambda(1-p_k)$.

## 8. Kiểm tra bằng bài tính tay $k=2$

Dùng lại bộ số đã học để kiểm tra kết quả khi viết **theory.py**. Chọn $\alpha=\beta=1\,\mathrm{s}^{-1}$, $\lambda_0=0$, $\lambda_1=\mu=1$ gói/s và $k=2$. Khi đó $P_{\mathrm{ON}}=P_{\mathrm{OFF}}=0.5$, $\bar\lambda=0.5$ gói/s và $\rho=0.5$.

Theo thứ tự trạng thái của bước 5, ma trận tốc độ là

$$
\mathbf Q=
\begin{pmatrix}
-1&1&0&0&0&0\\
1&-2&0&1&0&0\\
1&0&-2&1&0&0\\
0&1&1&-3&0&1\\
0&0&1&0&-2&1\\
0&0&0&1&1&-2
\end{pmatrix}.
$$

Ví dụ, hàng thứ tư tương ứng $(1,1)$. Ba sự kiện có thể xảy ra là xử lý xong về $(0,1)$, tắt nguồn sang $(1,0)$, hoặc nhận thêm gói lên $(2,1)$. Mỗi tốc độ bằng 1 nên phần tử đường chéo bằng $-3$.

Giải hệ ở bước 6 cho kết quả sau.

| $i$ | $p_{i,0}$ OFF | $p_{i,1}$ ON | $p_i$ |
|---:|---:|---:|---:|
| 0 | 0.35 | 0.25 | 0.60 |
| 1 | 0.10 | 0.15 | 0.25 |
| 2 | 0.05 | 0.10 | 0.15 |
| **Tổng** | **0.50** | **0.50** | **1.00** |

| Chỉ số | Phép tính | Kết quả |
|---|---|---:|
| Tỷ lệ thời gian đầy | $0.05+0.10$ | 15% |
| **Tỷ lệ mất gói** | $0.10/0.50$ | **20%** |
| Tốc độ mất gói | $1\times0.10$ | 0.10 gói/s |
| Thông lượng | $0.5(1-0.2)$ | 0.40 gói/s |
| Tỷ lệ server bận | $1-0.60$ | 40% |
| $N$ | $1(0.25)+2(0.15)$ | 0.55 gói |
| $N_q$ | $0.55-0.40$ | 0.15 gói |
| $T_s$ | $1/1$ | 1 s |
| **$T_q$** | $0.15/0.40$ | **0.375 s** |
| **$T$** | $0.55/0.40$ | **1.375 s** |

**Cách đọc kết quả.** Hệ thống đầy trong 15% thời gian, nhưng 20% gói đến bị loại. Mức tải đầu vào là 50%, còn server thực sự bận 40% thời gian. Mỗi gói được nhận chờ trung bình 0.375 giây rồi được phục vụ trung bình 1 giây.

### Các đẳng thức nên kiểm tra khi lập trình

- Mỗi hàng của $\mathbf Q$ có tổng bằng 0. Vector nghiệm thỏa $\boldsymbol\pi\mathbf Q\approx\mathbf 0$.
- Các xác suất không âm và tổng bằng 1 trong phạm vi sai số làm tròn.
- $\sum_i p_{i,0}=P_{\mathrm{OFF}}$ và $\sum_i p_{i,1}=P_{\mathrm{ON}}$.
- $\bar\lambda=\lambda_{\mathrm{loss}}+\lambda_{\mathrm{eff}}$ và $\lambda_{\mathrm{eff}}=\mu(1-p_0)$.
- $N=N_q+N_s$ và $T=T_q+1/\mu$.
- Nếu đặt $\lambda_0=\lambda_1=\lambda>0$ trong mô hình tổng quát, nguồn trở thành Poisson thuần nhất. Kết quả phải khớp M/M/1/k với cùng $\lambda,\mu,k$.

## Tài liệu đối chiếu

1. **02-System modeling-Random processes.pdf**, Chapter 2, slide 27 và 40–45. Phân phối mũ và quá trình Poisson.
2. **03-Queueing Theory.pdf**, Chapter 3, slide 7–15, 19 và 34–41. Ký hiệu, Little’s Law, cân bằng trạng thái và M/M/1/k.
3. Moshe Zukerman, [Queueing Theory and Stochastic Teletraffic Models](https://www.ee.cityu.edu.hk/~zukerman/classnotes.pdf#page=209), mục 2.3 và 12.5, phương trình (439)–(441). Giáo trình dùng $\delta_0,\delta_1$ cho $\alpha,\beta$, dùng $\pi_{ij}$ cho $p_{i,j}$ và dùng $N$ trong tên mô hình cho sức chứa $k$. Trong tài liệu này, $N$ giữ nghĩa số gói trung bình theo slide.

