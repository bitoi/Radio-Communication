# Hướng dẫn Toàn tập Đề tài: Digital Filter Design in STM32 Platform

Tài liệu này tổng hợp kết quả kiểm tra toàn bộ cấu trúc, mã nguồn, công cụ và dữ liệu mô phỏng hiện có trong workspace `E:\Project\Thông tin vô tuyến\`, giải thích vai trò của từng file đối với đề tài **"Digital filter design in STM32 platform"**, đồng thời hướng dẫn từng bước thực hành để nạp firmware và kiểm chứng bộ lọc số trên phần cứng **STM32F411CEU6**.

---

## 1. Tổng quan Đề tài & Kiến trúc Hệ thống

### 1.1. Mục tiêu và mô hình thực nghiệm
Đề tài thiết kế một **bộ lọc số thông thấp FIR (Finite Impulse Response)** pha tuyến tính trên **MATLAB**, sau đó triển khai thuật toán lọc lên vi điều khiển **STM32F411CEU6** (bo *Black Pill*, nhân ARM Cortex-M4 tích hợp bộ xử lý dấu phẩy động phần cứng FPU) và thực hiện **kiểm chứng vòng kín phần cứng (HIL — Hardware-in-the-Loop)** qua cổng **USB CDC (Virtual COM Port)**.

Thay vì phải nối mạch phát sóng + ADC vật lý bên ngoài ngay từ đầu, hệ thống sử dụng MATLAB để tạo tín hiệu có nhiễu, lượng tử hóa giả lập ADC 12-bit, gửi từng gói mẫu `adcCode` xuống STM32 để vi điều khiển tự tính tích chập FIR theo thời gian thực bằng FPU, rồi gửi kết quả lọc ngược về MATLAB để đối chiếu sai số với bộ lọc tham chiếu.

### 1.2. Sơ đồ luồng hoạt động tổng thể

```text
+-------------------------------------------------------------------------+
| 1. THIẾT KẾ & MÔ PHỎNG TRÊN PC (TTVT/Matlab/Thongtinvotuyen.m)          |
|  - Tạo tín hiệu hữu ích (250 Hz + 600 Hz) + nhiễu (2000 Hz + nhiễu trắng)|
|  - Giả lập ADC 12-bit (0..4095, Vref = 3.3V, offset 1.65V)              |
|  - Thiết kế FIR thông thấp (bậc 50 / 51 taps, fc = 1000 Hz, fs = 8000 Hz)|
|  - Xuất: 5 đồ thị PNG, chỉ số CSV, fir_coefficients.h,                  |
|          simulation_results.mat                                         |
+------------------------------------+------------------------------------+
                                     |
                   Nhúng fir_coefficients.h & biên dịch (TTVT.elf)
                                     v
+-------------------------------------------------------------------------+
| 2. KIỂM CHỨNG PHẦN CỨNG QUA USB CDC (HIL)                               |
|                                                                         |
|  MATLAB (run_stm32_fir_usb.m)          STM32F411CEU6 (Firmware TTVT)    |
|  - Đọc 8000 mẫu adcCode                - SYSCLK 96 MHz, FPU cứng        |
|  - Chia thành 125 gói (64 mẫu/gói)     - CDC_Receive_FS() nhận byte     |
|  - Gửi khung 'FIR1' + seq + cnt   -->  - FIR_USB_ReceiveBytes()         |
|    + adcCode (uint16 LE)               - FIR_ProcessSample() tính:      |
|                                          y[n] = sum(h[k] * x[n-k])      |
|  - Nhận khung 'OUT1' + seq + cnt  <--  - Nhân 10000, ép kiểu int32 LE   |
|    + output*10000 (int32 LE)           - FIR_USB_Service() gửi trả USB  |
|  - Chia 10000, lưu stm32_usb_results.csv & tính sai số RMS với MATLAB   |
+-------------------------------------------------------------------------+
```

### 1.3. Thông số kỹ thuật & Kết quả mô phỏng hiện tại

Các thông số dưới đây được ghi nhận trực tiếp từ [Thongtinvotuyen.m](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/Thongtinvotuyen.m), [simulation_metrics.csv](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/simulation_output/simulation_metrics.csv) và cấu hình dự án STM32:

| Hạng mục | Giá trị thực tế trong project |
| :--- | :--- |
| **Vi điều khiển (MCU)** | `STM32F411CEU6` (UFQFPN48), nhân Cortex-M4F |
| **Xung nhịp hệ thống (SYSCLK)** | `96 MHz` (từ HSI 16 MHz qua PLL: `PLLM=16, PLLN=192, PLLP=2, PLLQ=4` -> USB `48 MHz`) |
| **Cấu hình FPU biên dịch** | `-mfpu=fpv4-sp-d16 -mfloat-abi=hard` (FPU phần cứng đơn chính xác) |
| **Tần số lấy mẫu (`fs`)** | `8000 Hz` (mô phỏng `1.0 s` -> `8000` mẫu) |
| **Tần số cắt danh định (`fc`)** | `1000 Hz` |
| **Loại bộ lọc** | FIR thông thấp pha tuyến tính, cửa sổ Hamming (`fir1` với `"scale"`) |
| **Bậc / Số hệ số** | Bậc `50` / `51` hệ số (`FIR_NUM_TAPS = 51U`) |
| **Độ trễ nhóm (Group Delay)** | `25` mẫu (`3.125 ms`) |
| **Tín hiệu hữu ích** | `0.65*sin(2*pi*250*t) + 0.30*sin(2*pi*600*t)` |
| **Nhiễu đưa vào** | Tone `0.40*sin(2*pi*2000*t + pi/7)` + nhiễu trắng `0.10*randn` (`rng(7, "twister")`) |
| **Giả lập ADC 12-bit** | Mã `0..4095`, `Vref = 3.3 V`, điểm giữa `1.65 V`, biên độ đỉnh `1.20 V`, `FIR_VOLTS_PER_SIGNAL_UNIT = 0.777941577874f` |
| **Gợn dải thông (`0..800 Hz`)** | `0.3135 dB p-p` |
| **Suy hao dải chắn xấu nhất (`>= 1200 Hz`)** | `29.76 dB` |
| **Suy hao tại tone nhiễu `2000 Hz`** | `60.95 dB` |
| **SNR trước / sau lọc** | `4.54 dB` -> `20.54 dB` (**cải thiện `+16.01 dB`**, suy hao nhiễu `16.00 dB`) |

---

## 2. Giải thích chi tiết toàn bộ File & Thư mục trong Project

### Nhóm 1: Thư mục MATLAB (`TTVT/Matlab/`) — Thiết kế, mô phỏng & kiểm thử HIL

| Đường dẫn file | Vai trò đối với đề tài |
| :--- | :--- |
| [Thongtinvotuyen.m](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/Thongtinvotuyen.m) | **Script thiết kế và mô phỏng trung tâm** (209 dòng, 7 phần):<br>1. Khai báo thông số (`fs=8000`, `fc=1000`, `filterOrder=50`).<br>2. Tạo tín hiệu mong muốn (250 Hz + 600 Hz) cộng nhiễu (2000 Hz + Gaussian).<br>3. Lượng tử hóa thành mã ADC 12-bit (`adcCode` 0..4095) quanh 1.65 V.<br>4. Thiết kế bộ lọc FIR cửa sổ Hamming bằng `fir1`, chạy lọc `filter(b, 1, xAdc)`, tính bản bù trễ nhóm `yAligned` để vẽ đối chiếu.<br>5. Tính các chỉ số đánh giá (gợn dải thông, suy hao dải chắn, suy hao nhiễu 2000 Hz, SNR vào/ra).<br>6. Vẽ và lưu 5 đồ thị `.png` vào `simulation_output/`.<br>7. Xuất bảng hệ số `.csv`, bảng chỉ số `.csv`, file header C `fir_coefficients.h` và file `simulation_results.mat`. |
| [run_stm32_fir_usb.m](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/run_stm32_fir_usb.m) | **Script kiểm chứng phần cứng STM32 qua USB CDC** (91 dòng):<br>- Nạp `adcCode`, `xAdc`, `y`, `t`, `fs` từ `simulation_results.mat`.<br>- Hỏi tên cổng `COM`, mở `serialport` và chia 8000 mẫu thành **125 gói** (`chunkSize = 64` mẫu/gói).<br>- Đóng gói khung gửi: `'FIR1'` (4B) + `sequence` (`uint16` LE) + `count` (`uint8`) + `count` giá trị `adcCode` (`uint16` LE).<br>- Đọc khung phản hồi: `'OUT1'` (4B) + `sequence` (`uint16` LE) + `count` (`uint8`) + `count` giá trị `int32` LE.<br>- Chia kết quả cho `10000`, lưu bảng so sánh vào `simulation_output/stm32_usb_results.csv`, vẽ đồ thị chồng MATLAB vs STM32 (`0..40 ms`) và in **sai số RMS**. |

**Các file kết quả có sẵn trong `TTVT/Matlab/simulation_output/`:**

- [01_tin_hieu_thoi_gian.png](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/simulation_output/01_tin_hieu_thoi_gian.png): Dạng sóng miền thời gian (`0..40 ms`) so sánh tín hiệu hữu ích gốc, tín hiệu ADC bị nhiễu và đầu ra sau lọc FIR (đã bù trễ 25 mẫu).
- [02_dap_ung_tan_so.png](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/simulation_output/02_dap_ung_tan_so.png): Đáp ứng biên độ `|H(f)|` (tuyến tính và dB) cùng đáp ứng pha tuyến tính của bộ lọc FIR Hamming.
- [03_pho_tin_hieu.png](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/simulation_output/03_pho_tin_hieu.png): Phổ biên độ một phía (FFT) trước và sau lọc, cho thấy thành phần nhiễu 2000 Hz bị suy giảm khoảng 61 dB.
- [04_he_so_FIR.png](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/simulation_output/04_he_so_FIR.png): Đáp ứng xung `h[k]` và biểu đồ cột 51 hệ số FIR đối xứng.
- [05_so_sanh_SNR.png](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/simulation_output/05_so_sanh_SNR.png): Biểu đồ cột so sánh trực quan SNR trước lọc (`4.54 dB`) và sau lọc (`20.54 dB`).
- [fir_coefficients.csv](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/simulation_output/fir_coefficients.csv): Bảng 51 hệ số (`Tap`, `Coefficient`) thuận tiện để tra cứu hoặc đưa vào báo cáo.
- [fir_coefficients.h](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/simulation_output/fir_coefficients.h): Header C chứa các hằng số ADC/tần số mẫu và mảng `fir_coefficients[51]`.
- [simulation_metrics.csv](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/simulation_output/simulation_metrics.csv): Bảng lưu 13 chỉ số đánh giá hiệu năng bộ lọc.
- [simulation_results.mat](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/simulation_output/simulation_results.mat): File dữ liệu MATLAB đã lưu sẵn để `run_stm32_fir_usb.m` sử dụng.

---

### Nhóm 2: Project Firmware STM32 chính (`stm32/stm32cubemx/TTVT/`)

Đây là project STM32CubeIDE hoàn chỉnh, đang chứa toàn bộ mã nguồn C thực thi bộ lọc FIR và giao tiếp USB CDC.

#### 2.1. Mã nguồn ứng dụng cốt lõi (phần xử lý đề tài)

| Đường dẫn file | Vai trò chi tiết |
| :--- | :--- |
| [fir_coefficients.h](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Core/Inc/fir_coefficients.h) | Bản sao nhúng trong firmware của file do MATLAB xuất ra (qua kiểm tra mã băm SHA-256, file này **trùng khớp 100%** với bản ở `TTVT/Matlab/simulation_output/fir_coefficients.h`). |
| [fir_usb_protocol.h](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Core/Inc/fir_usb_protocol.h) | Khai báo 2 hàm giao diện giữa lớp USB CDC và vòng lặp chính: `FIR_USB_ReceiveBytes()` và `FIR_USB_Service()`. |
| [fir_usb_protocol.c](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Core/Src/fir_usb_protocol.c) | **Trái tim xử lý của firmware** (176 dòng):<br>- Bộ phân tích khung byte (`FIR_USB_ReceiveBytes`): đồng bộ header `'FIR1'`, đọc `sequence` (2B), kiểm tra `count` (`1..64`), nhận đủ `2 * count` byte mẫu `adcCode`.<br>- Bộ lọc FIR (`FIR_ProcessSample`): quy đổi `adcCode` -> điện áp -> tín hiệu chuẩn hóa (`input`), lưu vào **bộ đệm vòng** `firHistory[51]` (giữ liên tục giữa các gói USB để không bị mất trạng thái tại biên chunk), rồi tính tích chập `output += fir_coefficients[k] * firHistory[historyIndex]`.<br>- Đóng gói phản hồi (`FIR_USB_ProcessFrame`): nhân `output * 10000.0f`, làm tròn thành `int32` little-endian với header `'OUT1'`, đặt cờ `responsePending = 1`.<br>- Truyền trả (`FIR_USB_Service`): gọi `CDC_Transmit_FS()` cho tới khi gửi thành công (`USBD_OK`). |
| [main.c](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Core/Src/main.c) | Khởi tạo HAL (`HAL_Init`), cấu hình xung nhịp `SystemClock_Config()` (HSI 16 MHz -> PLL 96 MHz, USB 48 MHz), khởi tạo GPIO và `MX_USB_DEVICE_Init()`, sau đó chạy vòng lặp vô hạn `while (1)` gọi liên tục `FIR_USB_Service()`. |
| [usbd_cdc_if.c](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/USB_DEVICE/App/usbd_cdc_if.c) & [usbd_cdc_if.h](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/USB_DEVICE/App/usbd_cdc_if.h) | Lớp giao tiếp Virtual COM Port trên USB FS. Hàm `CDC_Receive_FS()` nhận dữ liệu từ endpoint USB OUT và truyền thẳng vào `FIR_USB_ReceiveBytes(Buf, *Len)` trước khi mở lại gói nhận tiếp theo; `CDC_Transmit_FS()` dùng để đẩy dữ liệu ra endpoint USB IN (kích thước buffer `APP_RX_DATA_SIZE = 2048`, `APP_TX_DATA_SIZE = 2048`). |

#### 2.2. File cấu hình CubeMX, khởi động, ngắt, thư viện HAL/USB & kết quả build

| Thành phần | Vai trò |
| :--- | :--- |
| [TTVT.ioc](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/TTVT.ioc) | File cấu hình phần cứng STM32CubeMX 6.18.1: chọn MCU `STM32F411CEUx`, gán `PA11` (`USB_OTG_FS_DM`) và `PA12` (`USB_OTG_FS_DP`), bật `USB_DEVICE CDC`, cấu hình RCC 96 MHz và ngắt `OTG_FS_IRQn`. |
| `.project`, `.cproject`, `.mxproject` | File quản lý dự án Eclipse/STM32CubeIDE (chứa cấu hình compiler GCC, FPU hard-float, cờ tối ưu `-O6`/CubeMX settings). |
| `STM32F411CEUX_FLASH.ld`, `STM32F411CEUX_RAM.ld` | Linker script phân vùng bộ nhớ Flash và RAM của STM32F411CEU6. |
| `Core/Inc/main.h`, `stm32f4xx_hal_conf.h`, `stm32f4xx_it.h` | Header cấu hình HAL và khai báo hàm xử lý ngắt. |
| [stm32f4xx_it.c](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Core/Src/stm32f4xx_it.c) | Các trình phục vụ ngắt Cortex-M4 & ngoại vi, quan trọng nhất là `OTG_FS_IRQHandler()` gọi `HAL_PCD_IRQHandler(&hpcd_USB_OTG_FS)` để xử lý ngắt USB và `SysTick_Handler()`. |
| `stm32f4xx_hal_msp.c`, `system_stm32f4xx.c`, `syscalls.c`, `sysmem.c`, `Core/Startup/startup_stm32f411ceux.s` | Mã khởi tạo phần cứng cấp thấp, khởi động vector ngắt, cấp phát heap/syscalls chuẩn GCC. |
| `Drivers/` & `Middlewares/` | Thư viện chuẩn ST (`STM32F4xx_HAL_Driver`, `CMSIS`) và ngăn xếp USB (`STM32_USB_Device_Library` lớp CDC). |
| `USB_DEVICE/App/usb_device.*`, `usbd_desc.*`, `USB_DEVICE/Target/usbd_conf.*` | File sinh bởi CubeMX định nghĩa USB Descriptor (VID/PID, chuỗi tên thiết bị) và cấu hình phần cứng USB OTG FS. |
| `Debug/` (chứa [TTVT.elf](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Debug/TTVT.elf)) | Thư mục kết quả biên dịch sẵn. Kiểm tra [objects.list](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Debug/objects.list) và dấu thời gian cho thấy `TTVT.elf` (`854,904 bytes`) đã được biên dịch **sau** tất cả các file `.c`/`.h` (`fir_usb_protocol.o`, `main.o`, `usbd_cdc_if.o` đều có mặt), sẵn sàng để nạp ngay xuống vi điều khiển. Kèm theo có `TTVT.map`, `TTVT.list`, [makefile](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Debug/makefile). |

---

### Nhóm 3: Thư mục `stm32/stm32cubemx/DigitalFilter_FIR_F411CEU6/`

- Chỉ chứa duy nhất file [DigitalFilter_FIR_F411CEU6.ioc](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/DigitalFilter_FIR_F411CEU6/DigitalFilter_FIR_F411CEU6.ioc).
- Qua đối chiếu nội dung với `TTVT.ioc`, đây chỉ là **file cấu hình CubeMX nháp/tạo ban đầu** (cấu hình chân và clock tương đương nhưng trỏ gói firmware cũ ở `C:/Users/ADMIN/...` và **chưa sinh mã nguồn**). Khi thực hành, **hãy dùng project `TTVT`**, không dùng thư mục này.

---

### Nhóm 4: Bộ cài công cụ trong `stm32/` và các file `.zip` ở thư mục gốc

| Tên thư mục / file | Vai trò |
| :--- | :--- |
| `stm32/SetupSTM32CubeMX-6.18.1.exe` & `stm32/stm32cubemx/` | Bộ cài và thư mục cài đặt **STM32CubeMX** (kèm kho gói FW `STM32Cube_FW_F4_V1.28.3` và 2 bản nén `stm32cube_fw_f4_v1280.zip`, `stm32cube_fw_f4_v1283.zip`). |
| `stm32/stm32cubeide_2.2.0_29186_20260626_0934-Win-x86_64.exe` & `stm32/STM32CubeIDE_2.2.0/` | Bộ cài và thư mục cài đặt **STM32CubeIDE 2.2.0** (chứa `stm32cubeide.exe`). |
| `stm32/SetupSTM32CubeProgrammer_win64.exe` & `stm32/instalcubeprog/` | Bộ cài và thư mục cài đặt **STM32CubeProgrammer** dùng để nạp file `.elf` xuống chip qua USB DFU hoặc ST-Link. |
| `stm32-001.zip` (~5.26 GB) | Bản nén lưu trữ dự phòng của thư mục `stm32/`. |
| `TTVT-20261108T135703Z-1-002.zip`, `TTVT-20261108T135703Z-1-003.zip` | 2 file nén tải từ Google Drive chứa đúng các file MATLAB và đồ thị đã được giải nén sẵn trong `TTVT/Matlab/`. |

---

## 3. Lộ trình những việc bạn cần thực hiện để thực hành

### Chuẩn bị phần cứng và phần mềm
- **Phần cứng**:
  - 01 bo **STM32F411CEU6 (Black Pill)** có cổng USB-C.
  - 01 cáp **USB-C có dây truyền dữ liệu** (tránh cáp chỉ sạc).
  - *(Tùy chọn)* Mạch nạp **ST-Link V2** và 4 dây cắm nếu muốn nạp/gỡ lỗi qua cổng SWD. Không bắt buộc vì STM32F411CEU6 có sẵn bootloader USB DFU nạp trực tiếp qua cáp USB-C.
- **Phần mềm**:
  - **MATLAB** có cài **Signal Processing Toolbox** (để dùng hàm `fir1`, `freqz`, `hamming`).
  - **STM32CubeProgrammer** (đã có sẵn trong `stm32/instalcubeprog/` hoặc cài lại từ `SetupSTM32CubeProgrammer_win64.exe`).
  - **STM32CubeIDE 2.2.0** (chỉ cần nếu bạn sửa code C hoặc đổi hệ số bộ lọc rồi build lại).

---

### Bước 1: Chạy mô phỏng thiết kế lọc trên MATLAB
1. Mở MATLAB, chuyển thư mục làm việc (`Current Folder`) tới `E:\Project\Thông tin vô tuyến\TTVT\Matlab`.
2. Mở file `Thongtinvotuyen.m` và bấm **Run** (hoặc chạy lệnh `Thongtinvotuyen` tại Command Window).
3. Kiểm tra kết quả:
   - Command Window in ra bảng thông số (`SNR truoc / sau loc : 4.54 / 20.54 dB`, `Muc cai thien SNR : 16.01 dB`, ...).
   - 5 cửa sổ đồ thị hiển thị và tự động lưu vào `TTVT/Matlab/simulation_output/`.
   - Tạo mới/cập nhật `simulation_results.mat` và `fir_coefficients.h`.
4. **Lưu ý quan trọng**: Nếu bạn giữ nguyên thông số mặc định (`fs=8000`, `fc=1000`, `filterOrder=50`), file `fir_coefficients.h` trong firmware đã khớp sẵn 100%, không cần copy lại. Nếu bạn **sửa bất kỳ thông số nào** trong `Thongtinvotuyen.m`, bạn bắt buộc phải copy file `TTVT/Matlab/simulation_output/fir_coefficients.h` ghi đè vào `stm32/stm32cubemx/TTVT/Core/Inc/fir_coefficients.h` rồi thực hiện **Bước 2**.

---

### Bước 2: Biên dịch lại firmware (chỉ làm khi sửa code C hoặc đổi hệ số FIR)

> [!WARNING]
> **Lưu ý về đường dẫn build:**
> 1. File `Debug/makefile` hiện tại còn lưu đường dẫn cũ từ máy trước (`F:\DigitalFilter_STM32\stm32\stm32cubemx\TTVT\STM32F411CEUX_FLASH.ld`).
> 2. Đường dẫn hiện tại `E:\Project\Thông tin vô tuyến\` có **khoảng trắng và tiếng Việt có dấu**, rất dễ làm trình biên dịch GNU `make` của STM32CubeIDE báo lỗi không tìm thấy file hoặc lỗi cú pháp.

Nếu bạn chỉ muốn nạp bản mặc định, hãy **bỏ qua Bước 2** và dùng luôn file [TTVT.elf](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Debug/TTVT.elf) đã biên dịch sẵn.

Nếu bạn cần sửa code và build lại:
1. Copy thư mục `stm32\stm32cubemx\TTVT` sang một đường dẫn ngắn, không dấu, không khoảng trắng (ví dụ: `E:\STM32_TTVT\TTVT`).
2. Mở `stm32\STM32CubeIDE_2.2.0\STM32CubeIDE\stm32cubeide.exe`.
3. Chọn **File -> Open Projects from File System...**, trỏ tới `E:\STM32_TTVT\TTVT` rồi nhấn **Finish**.
4. Chuột phải vào project `TTVT` -> chọn **Clean Project**, sau đó chọn **Build Project** (biểu tượng cây búa).
5. Kiểm tra console báo `0 errors` và sinh file `TTVT.elf` mới trong thư mục `Debug/`.

---

### Bước 3: Nạp firmware `TTVT.elf` vào STM32F411CEU6

Bạn có thể chọn **1 trong 2 cách** sau:

#### Cách A: Nạp trực tiếp qua USB DFU (chỉ cần cáp USB-C, không cần ST-Link)
1. Cắm cáp USB-C từ bo Black Pill vào máy tính.
2. Đưa chip vào chế độ Bootloader DFU theo đúng trình tự:
   - Nhấn và **giữ** nút `BOOT0`.
   - Nhấn rồi thả nút `NRST` (trong khi vẫn giữ `BOOT0`).
   - Đợi ~1 giây rồi **thả** nút `BOOT0`.
3. Mở **STM32CubeProgrammer** (chạy từ `stm32\instalcubeprog\bin\STM32CubeProgrammer.exe` hoặc shortcut ngoài Desktop).
4. Ở góc trên bên phải, chuyển phương thức kết nối từ `ST-LINK` sang **`USB`**. Nhấn nút làm mới (mũi tên xoay vòng) để thấy thiết bị `USB1`, sau đó nhấn **`Connect`**.
5. Chuyển sang tab **Erasing & Programming** (biểu tượng mũi tên tải xuống ở cột trái) -> mục **File path**: chọn file `TTVT.elf`.
6. Tích chọn **Verify programming** (không bắt buộc nhưng nên bật) -> nhấn **`Start Programming`**.
7. Sau khi báo `File download complete`, nhấn **`Disconnect`** ở góc trên phải.
8. Nhấn nút **`NRST`** trên bo Black Pill để vi điều khiển thoát chế độ DFU và chạy chương trình bình thường (`BOOT0` ở mức thấp).

#### Cách B: Nạp qua mạch nạp ST-Link V2 (SWD)
1. Nối 4 chân từ ST-Link V2 sang header SWD trên Black Pill: `SWDIO <-> SWDIO`, `SWCLK <-> SWCLK`, `GND <-> GND`, `3.3V <-> 3.3V` (không cấp nguồn kép nếu vừa cắm USB vừa cắm 3.3V từ ST-Link khi mạch không có diode bảo vệ; khuyến nghị chỉ nối `SWDIO, SWCLK, GND` nếu bo đã cấp nguồn qua USB-C).
2. Dùng **STM32CubeIDE** (nút **Run** / **Debug**) hoặc **STM32CubeProgrammer** (chọn **`ST-LINK`** -> **Connect** -> chọn `TTVT.elf` -> **Start Programming**).

---

### Bước 4: Kiểm tra cổng COM ảo (USB CDC) trên Windows
1. Sau khi nạp xong và nhấn `NRST` (chắc chắn nút `BOOT0` không bị giữ), mở **Device Manager** trên Windows (`Win + X` -> *Device Manager*).
2. Mở rộng mục **Ports (COM & LPT)**.
3. Tìm dòng dạng **`STMicroelectronics Virtual COM Port (COMx)`** hoặc **`USB Serial Device (COMx)`**. Ghi nhớ số cổng `COMx` (ví dụ: `COM5`).

---

### Bước 5: Chạy thực nghiệm đối chiếu trên phần cứng (`run_stm32_fir_usb.m`)
1. **Nhấn nút `NRST` trên bo STM32 một lần** ngay trước khi chạy để đảm bảo bộ đệm lịch sử `firHistory[51]` được xóa sạch về `0` (tránh còn mẫu dư từ lần chạy trước).
2. Trong MATLAB (đang đứng tại `E:\Project\Thông tin vô tuyến\TTVT\Matlab`), mở và chạy file `run_stm32_fir_usb.m`.
3. Khi Command Window hỏi:
   ```text
   Nhap cong COM cua STM32 (vi du COM5):
   ```
   Hãy nhập chính xác tên cổng (ví dụ `COM5`) rồi nhấn **Enter**.
4. Theo dõi quá trình gửi/nhận `8000` mẫu (`125` gói):
   - Script sẽ in tiến độ cho đến `Da xu ly 8000/8000 mau.`.
   - Hiển thị đồ thị **"Doi chieu FIR: MATLAB va STM32"** chồng 3 đường: đầu vào ADC, đường `MATLAB filter` (nét đứt đen) và đường `STM32 FIR` (nét liền xanh). Hai đường lọc phải gần như trùng khít lên nhau.
   - Xuất file kết quả `TTVT/Matlab/simulation_output/stm32_usb_results.csv` (sẽ được tạo sau khi chạy xong).
   - In **Sai so RMS so voi MATLAB**: do STM32 tính bằng `float32` (so với `double` 64-bit của MATLAB) và lượng tử hóa hệ số truyền về với độ phân giải `1/10000 = 1e-4`, sai số RMS kỳ vọng sẽ rất nhỏ (cỡ `10^-5` đến `10^-4`).

---

### Bước 6: Thu thập số liệu báo cáo & Hướng phát triển thêm (nếu muốn mở rộng)
- **Phục vụ báo cáo hiện tại**: Bạn đã có đủ 5 biểu đồ phân tích miền thời gian/tần số/pha/hệ số/SNR, bảng chỉ số `simulation_metrics.csv`, đồ thị đối chiếu phần cứng MATLAB vs STM32 và bảng sai số từng mẫu trong `stm32_usb_results.csv`.
- **Thử nghiệm thêm để phân tích sâu hơn**:
  1. Thử đổi bậc lọc (`filterOrder = 20`, `50`, `100`) hoặc đổi cửa sổ (`hamming`, `hann`, `blackman`, `kaiser`) trong `Thongtinvotuyen.m` để so sánh độ dốc dải chuyển tiếp, suy hao dải chắn và độ trễ nhóm.
  2. Đo thời gian thực thi hoặc thử thay vòng lặp tích chập viết tay trong `FIR_ProcessSample()` bằng hàm tối ưu `arm_fir_f32()` của thư viện **CMSIS-DSP**.
  3. Bổ sung lọc **thời gian thực độc lập với PC** bằng cách bật ngoại vi `ADC1` kích hoạt định kỳ bởi `TIM2`/`TIM3` ở tần số `8000 Hz` (kèm `DMA`) để đọc tín hiệu analog thật từ chân GPIO thay vì nhận `adcCode` qua USB.

---

## 4. Các lỗi thường gặp & Lưu ý kỹ thuật (Troubleshooting)

1. **Windows không nhận cổng COM hoặc báo *Unknown USB Device (Device Descriptor Request Failed)***:
   - Kiểm tra lại cáp USB-C (phải là cáp truyền dữ liệu, không phải cáp sạc 2 lõi).
   - Kiểm tra chắc chắn `BOOT0` không bị kẹt ở mức cao và đã nhấn `NRST` sau khi nạp.
   - **Lưu ý kỹ thuật rất quan trọng trong firmware hiện tại**: File [TTVT.ioc](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/TTVT.ioc) và [main.c](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Core/Src/main.c) đang cấu hình PLL từ dao động nội **HSI 16 MHz** (`RCC_PLLSOURCE_HSI`). Dao động nội HSI có sai số tần số khoảng ±1% theo nhiệt độ/điện áp, trong khi chuẩn USB Full-Speed yêu cầu sai số xung `48 MHz` rất chặt (±0.25%). Trên đa số bo STM32F411 hoạt động được ở nhiệt độ phòng, nhưng nếu bo của bạn bị máy tính từ chối nhận USB CDC, hãy mở `TTVT.ioc` bằng CubeMX/CubeIDE, chuyển **RCC -> High Speed Clock (HSE)** sang **Crystal/Ceramic Resonator** (thạch anh 25 MHz có sẵn trên bo Black Pill), chỉnh PLL: `PLLSource = HSE`, `PLLM = 25`, `PLLN = 192`, `PLLP = 2`, `PLLQ = 4` (vẫn ra `SYSCLK = 96 MHz` và `USB = 48 MHz` nhưng cực kỳ chính xác), sinh lại code và build lại.

2. **Sai số RMS bị lớn bất thường ở ~50 mẫu đầu tiên khi chạy `run_stm32_fir_usb.m` từ lần thứ 2 trở đi**:
   - Nguyên nhân: Trong `fir_usb_protocol.c`, mảng `firHistory[51]` được giữ liên tục giữa các gói USB và **không tự xóa về 0 khi nhận `sequence == 0`**. Do đó lần chạy thứ 2 sẽ bị dính 50 mẫu cuối của lần chạy thứ 1.
   - Cách khắc phục nhanh: Luôn **nhấn nút `NRST` trên bo STM32** trước mỗi lần chạy `run_stm32_fir_usb.m`. (Nếu muốn sửa triệt để trong code C, chỉ cần `memset(firHistory, 0, sizeof(firHistory)); firWriteIndex = 0;` khi `sequence == 0` ở đầu gói đầu tiên).

3. **Lỗi MATLAB báo `Undefined function 'fir1'`**:
   - Do MATLAB chưa cài **Signal Processing Toolbox**. Cần cài thêm toolbox này qua *Add-Ons -> Get Add-Ons* trong MATLAB.

4. **Lỗi `Header phan hoi sai tai goi 1` hoặc `Timeout` trong `run_stm32_fir_usb.m`**:
   - Kiểm tra xem có đang mở nhầm cổng COM khác hoặc có phần mềm Terminal nào khác (PuTTY, TeraTerm, Arduino Serial Monitor) đang chiếm cổng COM đó không.
   - Đảm bảo bo đã được nạp firmware `TTVT.elf` và đang chạy bình thường (không ở chế độ DFU).
