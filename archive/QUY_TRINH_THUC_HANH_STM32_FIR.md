# Quy trình Thực hành Đầy đủ từ Lúc Cắm Mạch đến Kết thúc (STM32F411 FIR)

Tài liệu này ghi lại **toàn bộ quy trình thực tế từ lúc bắt đầu cắm phần cứng đến khi thu được kết quả kiểm chứng hoàn chỉnh** cho đề tài **"Digital filter design in STM32 platform"** trên máy tính mới.

---

## Tổng quan cấu hình phần cứng & phần mềm thực tế

| Thành phần | Chi tiết đã sử dụng thực tế |
| :--- | :--- |
| **Vi điều khiển mục tiêu** | **STM32F411CEU6** (*Black Pill*, Cortex-M4F có FPU phần cứng, thạch anh ngoài `25 MHz`) |
| **Mạch cầu giao tiếp PC** | **Bo ESP32 DevKit** tận dụng chip cầu USB–UART **Silicon Labs CP2102** (`COM4`, tốc độ `115200 bps`) |
| **Phần mềm thiết kế & kiểm chứng** | **MATLAB R2025a** (*Signal Processing Toolbox*) |
| **Công cụ nạp & biên dịch** | **STM32CubeProgrammer v2.23.0** + trình biên dịch **ARM GCC 14.3** (`STM32CubeIDE 2.2.0`) |
| **Firmware đang chạy trên bo** | [TTVT_UART.bin](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/TTVT_UART.bin) (`5,548 bytes`, biên dịch từ [main_uart.c](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c)) |

---

## Giai đoạn 1: Đấu nối phần cứng 5 dây & Cắm cáp

Vì cổng USB DFU trên bo Black Pill không ổn định khi truyền gói lớn qua USB 3.0 xHCI, hệ thống sử dụng bo ESP32 (tắt chip ESP32 bằng chân `EN`, chỉ lấy IC `CP2102`) làm cầu nối USB–UART chuẩn `3.3 V` sang `USART1` (`PA9/PA10`) của STM32F411.

Xem ảnh đánh dấu từng chân trực tiếp trên 2 bo tại: [so_do_noi_5_day.png](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/KET_QUA_THUC_NGHIEM_MOI/so_do_noi_5_day.png).

| Dây | Chân trên **bo ESP32** | Nối tới | Chân trên **bo đích** | Mục đích |
| :---: | :--- | :---: | :--- | :--- |
| **1** | **`EN`** *(hàng dưới, ngoài cùng bên trái)* | $\leftrightarrow$ | **`GND`** *(ngay trên ESP32: hàng trên, thứ 2 từ phải sang)* | Khóa chip ESP32 ở trạng thái Reset để nhường hoàn toàn đường UART |
| **2** | **`GND`** *(hàng dưới, thứ 2 từ phải sang)* | $\leftrightarrow$ | **`GND`** *(trên STM32: chân trên cùng cụm 4 chân ngang bên phải)* | Chung điện thế tham chiếu `0 V` (Common Ground) |
| **3** | **`VIN`** *(hàng dưới, ngoài cùng bên phải)* | $\leftrightarrow$ | **`5V`** *(trên STM32: hàng trên, ngoài cùng bên trái)* | Cấp nguồn `5 V` cho mạch ổn áp `3.3 V` trên bo STM32 |
| **4** | **`TX0`** *(hàng trên, chân thứ 3 từ trái sang)* | $\leftrightarrow$ | **`A9`** (`PA9` trên STM32: hàng dưới, thứ 6 từ trái sang) | Truyền dữ liệu từ `USART1_TX` (STM32) vào `RXD` của `CP2102` |
| **5** | **`RX0`** *(hàng trên, chân thứ 4 từ trái sang)* | $\leftrightarrow$ | **`A10`** (`PA10` trên STM32: hàng dưới, thứ 7 từ trái sang) | Nhận dữ liệu từ `TXD` của `CP2102` vào `USART1_RX` (STM32) |

> [!IMPORTANT]
> **Quy tắc cắm cáp nguồn:** Chỉ cắm **1 sợi cáp Micro-USB vào bo ESP32**. **Không cắm cáp** vào cổng USB-C trên bo STM32 để tránh xung đột nguồn.

---

## Giai đoạn 2: Cài đặt công cụ & Driver trên máy mới

1. **Cài đặt STM32CubeProgrammer**: Chạy [SetupSTM32CubeProgrammer_win64.exe](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/SetupSTM32CubeProgrammer_win64.exe) để máy có công cụ nạp `STM32_Programmer_CLI.exe` và bộ driver ST.
2. **Cài đặt driver USB–UART CP2102**: Tải gói **CP210x Universal Windows Driver** từ Silicon Labs, giải nén và chuột phải `silabser.inf` chọn **Install**.
3. **Kiểm tra nhận cổng COM**: Khi cắm cáp Micro-USB của bo ESP32 vào PC, Windows Device Manager mục **Ports (COM & LPT)** nhận thành công:
   - `Silicon Labs CP210x USB to UART Bridge (COM4)` (`USB\VID_10C4&PID_EA60`).

---

## Giai đoạn 3: Chạy mô phỏng thiết kế bộ lọc trên MATLAB

1. Mở MATLAB tại thư mục `E:\Project\Thông tin vô tuyến\TTVT\Matlab` và chạy [Thongtinvotuyen.m](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/Thongtinvotuyen.m).
2. Script thực hiện:
   - Tạo `8.000` mẫu tín hiệu hữu ích (`250 Hz` + `600 Hz`) trộn nhiễu (`2000 Hz` + nhiễu trắng) ở tần số lấy mẫu `fs = 8000 Hz`.
   - Giả lập lượng tử hóa ADC 12-bit (`adcCode` từ `0..4095`, `Vref = 3.3 V`, offset `1.65 V`).
   - Thiết kế bộ lọc FIR thông thấp pha tuyến tính cửa sổ Hamming (bậc `50` / `51` taps, `fc = 1000 Hz`).
   - Kết quả mô phỏng đạt: SNR tăng từ `4.54 dB` lên `20.54 dB` (**cải thiện `+16.01 dB`**), suy hao tại tone nhiễu `2000 Hz` đạt `60.95 dB`.
   - Xuất sẵn `simulation_results.mat` và [fir_coefficients.h](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/simulation_output/fir_coefficients.h).

---

## Giai đoạn 4: Xử lý sự cố phần cứng & Biên dịch Firmware `TTVT_UART` (`HSE 25 MHz`)

Trong quá trình chạy thực tế trên phần cứng đã gặp và giải quyết triệt để **3 vấn đề kỹ thuật**:

1. **Lỗi nạp USB DFU (`Write failed at address: 0x8000000`)**: Chuyển hẳn sang nạp và giao tiếp qua cầu UART `CP2102` (`PA9/PA10`), loại bỏ hoàn toàn sự phụ thuộc vào USB DFU.
2. **Lỗi lệch bit 7 UART (`0x54 -> 0xD4`) khi chạy tốc độ `115200` baud bằng dao động nội HSI**:
   - Ban đầu `SystemClock_Config()` dùng dao động nội `HSI 16 MHz` nên xung nhịp hệ thống lệch nhẹ vài %, gây sai nhịp bit MSB ở gói thứ 5–18.
   - Đã chỉnh lại [main_uart.c](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c) dùng **thạch anh ngoài `HSE 25 MHz`** (`PLLM = 25`, `PLLN = 192`, `PLLP = 2`, `PLLQ = 4` $\rightarrow$ `SYSCLK = 96.000 MHz`, `APB2 = 96.000 MHz`), đặt `USART1->BRR = 833U` và phát 2 stop bits (`USART_CR2_STOP_1`), đồng thời tự reset `firHistory[51]` khi nhận `sequence == 0` và nháy LED `PC13` theo mỗi gói.
   - Biên dịch bằng `arm-none-eabi-gcc` (bật FPU cứng `-mfpu=fpv4-sp-d16 -mfloat-abi=hard` và cờ `-fno-use-linker-plugin` để tránh lỗi load DLL trên đường dẫn tiếng Việt) ra [TTVT_UART.elf](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/TTVT_UART.elf) và [TTVT_UART.bin](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/TTVT_UART.bin) (`5,548 bytes`).
3. **Lỗi cú pháp MATLAB R2025a trong `run_stm32_fir_usb.m`**:
   - Dòng 48: sửa `char(responseHeader(1:4).')` thành `char(reshape(responseHeader(1:4), 1, []))` (do `serialport.read()` trả về vector hàng `1x7`, dùng `.'` làm đảo thành vector cột `4x1`).
   - Dòng 74–75: sửa `'VariableNames', {"Sample", ...}` thành `["Sample", ...]` để tương thích `table()` trên MATLAB R2025a.

---

## Giai đoạn 5: Đưa STM32 vào Bootloader UART, Nạp & Xác minh Firmware

1. Giữ nguyên 5 dây và cáp Micro-USB đang cắm vào ESP32.
2. Trên bo **STM32F411**, bấm vào chế độ Bootloader UART: nhấn **giữ `BOOT0` $\rightarrow$ bấm thả `NRST` 1 cái $\rightarrow$ đợi 1 giây $\rightarrow$ thả `BOOT0`**.
3. Chạy lệnh nạp, kiểm tra và khởi chạy thẳng vào Flash `0x08000000`:
   ```powershell
   & "E:\Project\Thông tin vô tuyến\stm32\instalcubeprog\bin\STM32_Programmer_CLI.exe" `
     -c port=COM4 br=115200 -e 0 1 `
     -w "E:\Project\Thông tin vô tuyến\KET_QUA_THUC_NGHIEM_MOI\firmware_uart_hse\TTVT_UART.bin" 0x08000000 -v -s 0x08000000
   ```
4. Kết quả thực tế:
   - `File download complete` (`1.032 s`)
   - `Download verified successfully` (`0.634 s`)
   - `Start operation achieved successfully` (LED `PC13` trên bo nháy báo hiệu sẵn sàng).
5. Kiểm tra độ ổn định truyền nhận liên tiếp 125 gói qua `COM4` bằng Python: **125/125 gói đạt `0` lỗi bit**.

---

## Giai đoạn 6: Chạy kiểm chứng phần cứng 8.000 mẫu trên MATLAB & Kết quả cuối cùng

1. Chạy script gửi toàn bộ `8.000` mẫu (`125` gói $\times$ `64` mẫu/gói) xuống `COM4`:
   - Có thể chạy trực tiếp [run_stm32_fir_usb.m](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/run_stm32_fir_usb.m) trong MATLAB và nhập **`COM4`**.
2. Kết quả đo được trực tiếp từ phần cứng **STM32F411CEU6**:
   - **Số mẫu đã xử lý**: `8000 / 8000` mẫu (thời gian hoàn tất: `6.04 s`, đèn xanh `PC13` nháy liên tục trong lúc lọc).
   - **Sai số RMS so với MATLAB (`double`)**: **`2.8802902e-05`** (gần như trùng khít giới hạn lượng tử hóa lý thuyết $10^{-4} / \sqrt{12} \approx 2.887 \times 10^{-5}$).
   - **Sai số cực đại `|STM32 - MATLAB|`**: **`5.008637e-05`**.
3. File kết quả mới thu được (đã gom riêng vào thư mục `KET_QUA_THUC_NGHIEM_MOI/`):
   - Bảng số liệu 8.000 mẫu đối chiếu: [stm32_usb_results.csv](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/KET_QUA_THUC_NGHIEM_MOI/stm32_usb_results.csv)
   - Biểu đồ đối chiếu dạng sóng & sai số tức thời: [06_doi_chieu_MATLAB_STM32.png](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/KET_QUA_THUC_NGHIEM_MOI/06_doi_chieu_MATLAB_STM32.png)

---

## Hướng dẫn chạy lại nhanh khi demo / bảo vệ đồ án

Firmware đã được nạp cố định trong Flash của STM32F411 (`0x08000000`) nên các lần sau **không cần nạp lại**:
1. Giữ nguyên 5 dây như sơ đồ và cắm **cáp Micro-USB vào bo ESP32** -> đèn nguồn đỏ trên cả 2 bo sáng, LED `PC13` nháy 2 cái lúc khởi động.
2. Mở **Device Manager -> Ports (COM & LPT)** xem số cổng của `Silicon Labs CP210x USB to UART Bridge (COMx)` (trên máy hiện tại là `COM4`).
3. Mở MATLAB tại `E:\Project\Thông tin vô tuyến\TTVT\Matlab`, chạy `run_stm32_fir_usb.m`, gõ `COM4` (hoặc `COMx` tương ứng) và nhấn **Enter**. *(Không cần bấm nút `NRST` giữa các lần chạy vì firmware đã tự động xóa sạch bộ đệm `firHistory[51]` mỗi khi nhận gói `sequence == 0`)*.
