# Hướng dẫn Tự Thực hiện Bằng tay Toàn bộ Đề tài: Digital Filter Design in STM32

Tài liệu này là **cẩm nang thao tác từng bước bằng tay** để bạn có thể tự cắm mạch, cài phần mềm/driver, mô phỏng trên MATLAB, nạp firmware lên **STM32F411CEU6**, chạy kiểm chứng thực tế và tháo mạch an toàn — không phụ thuộc vào thao tác hỗ trợ tự động.

---

## Cách sử dụng tài liệu (chọn 1 trong 2 chế độ)

- **Chế độ 1 — Demo nhanh (~3 phút, bo STM32 đã có sẵn firmware)**:
  Bo STM32F411 hiện tại đã được nạp sẵn [TTVT_UART.bin](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/TTVT_UART.bin) trong Flash (`0x08000000`). Trên máy đã cài driver, bạn chỉ cần làm:
  **Bước 2 (cắm 5 dây + xem COM)** $\rightarrow$ **Bước 5 (chạy MATLAB)** $\rightarrow$ **Bước 6 (tháo mạch)**.
- **Chế độ 2 — Tự làm lại từ đầu trên máy mới (~15 phút)**:
  Thực hiện tuần tự từ **Bước 1 $\rightarrow$ Bước 6**.

---

## Chuẩn bị phần cứng & phần mềm

- **Phần cứng**:
  - 01 bo **STM32F411CEU6 (Black Pill)**.
  - 01 bo **ESP32 DevKit** dùng chip **CP2102** (cổng Micro-USB) đóng vai trò cầu USB–UART.
  - 05 sợi dây **jumper cái–cái**.
  - 01 sợi cáp **Micro-USB có truyền dữ liệu**.
- **Phần mềm**:
  - **MATLAB** (đã cài **Signal Processing Toolbox**).
  - Bộ cài **STM32CubeProgrammer**: [SetupSTM32CubeProgrammer_win64.exe](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/SetupSTM32CubeProgrammer_win64.exe).
  - Driver **CP210x Universal Windows Driver** (tải từ Silicon Labs).

---

## Bước 1: Cài đặt phần mềm & Driver (chỉ làm 1 lần trên máy mới)

1. **Cài STM32CubeProgrammer**:
   - Nháy đúp chạy [SetupSTM32CubeProgrammer_win64.exe](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/SetupSTM32CubeProgrammer_win64.exe) -> bấm **Next -> Accept -> Install** theo mặc định.
   - Nếu Windows hỏi cài driver STMicroelectronics thì chọn **Install / Yes**.
2. **Cài driver USB–UART CP2102**:
   - Mở trình duyệt vào trang chính hãng Silicon Labs: https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers?tab=downloads
   - Tải mục **CP210x Universal Windows Driver** (`.zip`), giải nén ra một thư mục.
   - Chuột phải vào file **`silabser.inf`** -> chọn **Install (Cài đặt)** -> bấm **Yes** -> **OK**.

---

## Bước 2: Đấu nối 5 dây phần cứng & Xác định cổng `COMx`

> [!WARNING]
> **Rút cáp khỏi máy tính trước khi cắm dây.** Không cắm cáp vào cổng USB-C của STM32 trong toàn bộ quá trình này.

Xem hình đánh dấu vị trí chân chính xác tại: [so_do_noi_5_day.png](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/KET_QUA_THUC_NGHIEM_MOI/so_do_noi_5_day.png).

| Dây | Chân trên **bo ESP32** | Nối sang | Chân trên **bo đích** | Ghi chú vị trí |
| :---: | :--- | :---: | :--- | :--- |
| **1** | **`EN`** | $\leftrightarrow$ | **`GND`** *(trên chính ESP32)* | Hàng dưới ngoài cùng trái ESP32 $\rightarrow$ hàng trên thứ 2 từ phải sang ESP32 |
| **2** | **`GND`** | $\leftrightarrow$ | **`GND`** *(trên STM32)* | Hàng dưới thứ 2 từ phải sang ESP32 $\rightarrow$ chân trên cùng cụm 4 chân ngang phải STM32 |
| **3** | **`VIN`** | $\leftrightarrow$ | **`5V`** *(trên STM32)* | Hàng dưới ngoài cùng phải ESP32 $\rightarrow$ hàng trên ngoài cùng trái STM32 |
| **4** | **`TX0`** | $\leftrightarrow$ | **`A9`** (`PA9` trên STM32) | Hàng trên thứ 3 từ trái sang ESP32 $\rightarrow$ hàng dưới thứ 6 từ trái sang STM32 |
| **5** | **`RX0`** | $\leftrightarrow$ | **`A10`** (`PA10` trên STM32) | Hàng trên thứ 4 từ trái sang ESP32 $\rightarrow$ hàng dưới thứ 7 từ trái sang STM32 |

**Kiểm tra nguồn và cổng COM:**
1. Cắm **cáp Micro-USB** vào **bo ESP32** -> kiểm tra đèn nguồn đỏ trên **cả 2 bo** đều sáng. *(Nếu đã có firmware trong STM32, LED xanh `PC13` sẽ nháy 2 cái).*
2. Nhấn **`Win + X` -> Device Manager** -> mở mục **Ports (COM & LPT)**.
3. Tìm dòng **`Silicon Labs CP210x USB to UART Bridge (COMx)`** và ghi nhớ tên cổng (ví dụ **`COM4`**).

---

## Bước 3: Chạy mô phỏng thiết kế bộ lọc trên MATLAB

1. Mở **MATLAB**, gõ lệnh chuyển tới thư mục code:
   ```matlab
   cd('E:\Project\Thông tin vô tuyến\TTVT\Matlab')
   ```
2. Mở [Thongtinvotuyen.m](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/Thongtinvotuyen.m) rồi bấm **Run (`F5`)**.
3. Kiểm tra thành công:
   - Command Window hiển thị các thông số FIR (`fs=8000`, `fc=1000`, `51` taps, `SNR truoc / sau loc : 4.54 / 20.54 dB`, cải thiện `16.01 dB`).
   - Hiện 5 cửa sổ đồ thị và cập nhật `simulation_results.mat` cùng `fir_coefficients.h` trong `TTVT/Matlab/simulation_output/`.

---

## Bước 4: Nạp firmware `TTVT_UART` xuống STM32 bằng tay

*(Nếu bo STM32 đã có sẵn firmware chuẩn ở lần nạp trước và bạn không thay đổi gì, có thể bỏ qua Bước 4 và chuyển thẳng sang Bước 5).*

### 4.1. Đưa STM32 vào chế độ Bootloader UART
Trên bo **STM32F411**:
1. Nhấn và **giữ nút `BOOT0`**.
2. Trong khi vẫn giữ `BOOT0`, **nhấn thả nút `NRST` 1 cái**.
3. Đợi khoảng **1 giây** rồi mới **thả nút `BOOT0`**.

### 4.2. Chọn 1 trong 2 cách nạp

#### Cách A: Dùng giao diện STM32CubeProgrammer (dễ thao tác trực quan)
1. Mở **STM32CubeProgrammer**.
2. Ở góc trên bên phải:
   - Đổi ô kết nối sang **`UART`**.
   - `Port`: chọn **`COMx`** (ví dụ `COM4`).
   - `Baudrate`: **`115200`**, `Parity`: **`Even`**, `Data bits`: **`8`**, `Stop bits`: **`1.0`**.
   - Bấm **`Connect`** -> thấy hiện chip **`STM32F411xC/E`** là kết nối thành công.
3. Chọn tab thứ 2 bên cột trái (**Erasing & Programming**, mũi tên tải xuống):
   - Tại **File path**, chọn [TTVT_UART.elf](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/TTVT_UART.elf) *(nếu chọn file `.bin` thì phải điền thêm `Start address` là `0x08000000`)*.
   - Tích chọn **`Verify programming`**.
   - Bấm **`Start Programming`**.
4. Chờ báo **`File download complete`** và **`Download verified successfully`**.
5. Bấm **`Disconnect`** ở góc trên bên phải, sau đó **đóng hẳn cửa sổ STM32CubeProgrammer** (để nhả cổng `COMx` cho MATLAB).
6. Trên bo STM32, bấm thả nút **`NRST` 1 lần** *(không giữ `BOOT0`)* -> thấy LED xanh `PC13` nháy 2 cái là chip đã chạy firmware.

#### Cách B: Dùng 1 dòng lệnh PowerShell (nạp + kiểm tra + tự khởi chạy luôn)
Mở PowerShell và chạy đúng lệnh sau (thay `COM4` bằng `COMx` của máy nếu khác):
```powershell
& "E:\Project\Thông tin vô tuyến\stm32\instalcubeprog\bin\STM32_Programmer_CLI.exe" -c port=COM4 br=115200 -e 0 1 -w "E:\Project\Thông tin vô tuyến\KET_QUA_THUC_NGHIEM_MOI\firmware_uart_hse\TTVT_UART.bin" 0x08000000 -v -s 0x08000000
```
Khi thấy đủ 3 dòng `File download complete`, `Download verified successfully`, `Start operation achieved successfully` và LED `PC13` nháy 2 cái là hoàn tất.

---

## Bước 5: Chạy đối chiếu lọc FIR phần cứng trên MATLAB

1. Chắc chắn **STM32CubeProgrammer đã đóng** (không giữ cổng `COMx`).
2. Trong MATLAB (tại `E:\Project\Thông tin vô tuyến\TTVT\Matlab`), mở file [run_stm32_fir_usb.m](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/run_stm32_fir_usb.m) và bấm **Run (`F5`)**.
3. Tại dòng nhắc trong Command Window:
   ```text
   Nhap cong COM cua STM32 (vi du COM5):
   ```
   Gõ đúng tên cổng **`COM4`** (hoặc `COMx` ở Bước 2) rồi nhấn **Enter**.
4. Quan sát kết quả trong ~6 giây:
   - Đèn LED xanh `PC13` trên bo STM32 nháy liên tục trong lúc xử lý 125 gói (`8000/8000` mẫu).
   - Hiện đồ thị **"Doi chieu FIR: MATLAB va STM32"** (đường `STM32 FIR` màu xanh trùng khít lên đường `MATLAB filter` nét đứt đen).
   - Lưu bảng 8.000 mẫu vào `TTVT/Matlab/simulation_output/stm32_usb_results.csv`.
   - Command Window in **`Sai so RMS so voi MATLAB`** đạt cỡ **`2.88e-05`**.

---

## Bước 6: Tháo bo mạch an toàn sau khi thực hành xong

1. Đóng các cửa sổ giao tiếp `COM` (hoặc chạy xong script MATLAB).
2. **Rút cáp Micro-USB ra khỏi máy tính trước tiên** -> chờ 2–3 giây để **đèn nguồn đỏ trên cả 2 bo tắt hẳn**.
3. Cầm vào đầu nhựa đen rút thẳng nhẹ nhàng theo thứ tự:
   1. Dây nguồn **`VIN` $\leftrightarrow$ `5V`**.
   2. Hai dây tín hiệu **`TX0` $\leftrightarrow$ `A9`** và **`RX0` $\leftrightarrow$ `A10`**.
   3. Dây **`EN` $\leftrightarrow$ `GND`** trên ESP32 *(nhớ tháo dây này để lần sau dùng lại ESP32 không bị tắt chip)*.
   4. Dây mass **`GND` $\leftrightarrow$ `GND`** sau cùng.
4. Cất bo ở nơi khô ráo, tránh đặt mặt chân hàn lên bề mặt kim loại.

---

## Phụ lục A: Nếu bạn muốn tự đổi thông số bộ lọc (`fc`, `filterOrder`) & build lại bằng tay

Nếu đề bài yêu cầu thay đổi tần số cắt `fc` hoặc bậc lọc `filterOrder`, bạn làm thêm 3 bước nhỏ sau trước **Bước 4**:
1. Sửa thông số trong `Thongtinvotuyen.m` và chạy lại (`F5`) để MATLAB sinh file `TTVT/Matlab/simulation_output/fir_coefficients.h` mới.
2. Copy thư mục build mẫu `TTVT_uart_build` (hoặc tạo một thư mục có đường dẫn **ASCII không dấu, không khoảng trắng**, ví dụ `E:\STM32_Build`), chép [main_uart.c](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c) và ghi đè `fir_coefficients.h` mới vào `Core/Inc/fir_coefficients.h`.
3. Biên dịch bằng `arm-none-eabi-gcc` *(nhớ thêm cờ `-fno-use-linker-plugin` ở bước link nếu bộ công cụ nằm trong thư mục có tiếng Việt)* để ra file `TTVT_UART.elf` / `TTVT_UART.bin` mới, sau đó làm tiếp **Bước 4 $\rightarrow$ Bước 5**.

---

## Phụ lục B: Xử lý nhanh các lỗi thường gặp khi tự làm tay

| Tình huống gặp phải | Nguyên nhân & Cách xử lý nhanh |
| :--- | :--- |
| **STM32CubeProgrammer không connect được (`Activating device: KO` / timeout)** | 1) Quên bấm `BOOT0 + NRST`, hoặc bấm nhầm nút `KEY`.<br>2) Cắm nhầm `TX0` với `A10` / `RX0` với `A9` (nhớ đúng: **`TX0 <-> A9`**, **`RX0 <-> A10`**).<br>3) Quên nối dây `EN <-> GND` trên ESP32 khiến ESP32 tranh chấp đường UART. |
| **MATLAB báo `Unable to connect to serialport`** | Cổng `COMx` đang bị **STM32CubeProgrammer** (chưa bấm `Disconnect`) hoặc một chương trình Serial Monitor khác chiếm giữ -> đóng hết các phần mềm đó rồi chạy lại. |
| **Device Manager không hiện cổng `COMx` mới** | Chưa cài driver `silabser.inf` ở Bước 1, hoặc dùng nhầm cáp Micro-USB chỉ sạc (không có dây data). |
| **MATLAB báo `Header phan hoi sai`** | Bo STM32 đang ở chế độ Bootloader (`BOOT0`), chưa bấm `NRST` sau khi nạp -> bấm thả `NRST` 1 cái (không giữ `BOOT0`) thấy LED `PC13` nháy 2 cái rồi chạy lại MATLAB. |
| **MATLAB báo `Undefined function 'fir1'`** | MATLAB chưa cài **Signal Processing Toolbox** -> vào *Home -> Add-Ons -> Get Add-Ons* để cài bổ sung. |
