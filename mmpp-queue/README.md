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
