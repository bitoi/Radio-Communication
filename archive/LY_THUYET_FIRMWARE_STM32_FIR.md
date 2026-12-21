# Giải thích Lý thuyết & Cơ chế Hoạt động của Firmware STM32 (`TTVT.elf`)

Tài liệu này đi sâu vào bản chất kỹ thuật của file firmware [TTVT.elf](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Debug/TTVT.elf) dùng để nạp xuống bo **STM32F411CEU6**: bên trong nó chứa gì, nó tính toán toán học ra sao trên từng mẫu tín hiệu, cơ chế giao tiếp USB CDC hoạt động như thế nào, và tại sao kết quả giữa STM32 với MATLAB có sai số nhỏ.

---

## 1. File firmware `TTVT.elf` là gì? Bên trong chứa những gì?

### 1.1. Định dạng ELF (Executable and Linkable Format)
- **`TTVT.elf`** là file thực thi đã biên dịch hoàn chỉnh cho vi điều khiển ARM Cortex-M4 (`STM32F411CEU6`), được tạo bởi trình biên dịch `arm-none-eabi-gcc` theo cấu hình trong [makefile](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Debug/makefile).
- So với file `.bin` (chỉ có dữ liệu nhị phân thô, phải nhập tay địa chỉ Flash `0x08000000` khi nạp) hay `.hex` (chứa byte và địa chỉ dạng văn bản), file **`.elf`** mang theo đầy đủ:
  1. **Mã máy tập lệnh Thumb-2** (đã bật FPU phần cứng với cờ `-mcpu=cortex-m4 -mfpu=fpv4-sp-d16 -mfloat-abi=hard`).
  2. **Bảng vector ngắt** (từ `Core/Startup/startup_stm32f411ceux.s`), giúp CPU biết địa chỉ hàm `Reset_Handler` khi cấp nguồn và `OTG_FS_IRQHandler` khi có sự kiện USB.
  3. **Dữ liệu hằng số trong bộ nhớ Flash**: bao gồm mảng 51 hệ số lọc `fir_coefficients[51]` từ [fir_coefficients.h](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Core/Inc/fir_coefficients.h).
  4. **Bản đồ địa chỉ nạp** do linker script `STM32F411CEUX_FLASH.ld` quy định -> phần mềm **STM32CubeProgrammer** có thể nạp thẳng file `.elf` mà không cần cấu hình địa chỉ thủ công.

### 1.2. Cấu trúc các mô-đun bên trong `TTVT.elf`
File `TTVT.elf` được liên kết từ 32 file đối tượng (`.o`) liệt kê trong [objects.list](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Debug/objects.list), chia thành 2 lớp:
- **Lớp nền tảng (do STM32CubeMX sinh tự động)**:
  - Thư viện HAL STM32F4 (`Drivers/STM32F4xx_HAL_Driver`) và khởi động hệ thống (`system_stm32f4xx.c`, `stm32f4xx_it.c`).
  - Thư viện USB Device CDC (`Middlewares/ST/STM32_USB_Device_Library` và `USB_DEVICE/`) biến bo STM32 thành một **cổng COM ảo (Virtual COM Port)** qua 2 chân `PA11` (`USB_OTG_FS_DM`) và `PA12` (`USB_OTG_FS_DP`).
- **Lớp ứng dụng của đề tài (4 file cốt lõi)**:
  1. [main.c](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Core/Src/main.c): Khởi tạo clock, ngoại vi USB và chạy vòng lặp dịch vụ chính.
  2. [usbd_cdc_if.c](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/USB_DEVICE/App/usbd_cdc_if.c): Cầu nối nhận/gửi gói byte trên USB CDC.
  3. [fir_usb_protocol.c](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Core/Src/fir_usb_protocol.c) & [fir_usb_protocol.h](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Core/Inc/fir_usb_protocol.h): Giải mã khung dữ liệu, thực thi phép tính bộ lọc FIR và đóng gói kết quả trả về.
  4. [fir_coefficients.h](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Core/Inc/fir_coefficients.h): Lưu 51 hệ số FIR và các hằng số quy đổi ADC từ MATLAB xuất sang.

---

## 2. Lý thuyết toán học của bộ lọc số FIR trong firmware

Firmware cài đặt một **bộ lọc FIR (Finite Impulse Response — Đáp ứng xung hữu hạn)** thông thấp, thiết kế theo phương pháp **cửa sổ Hamming** với tần số lấy mẫu $f_s = 8000\text{ Hz}$ và tần số cắt danh định $f_c = 1000\text{ Hz}$.

### 2.1. Phương trình sai phân của bộ lọc
Với bậc lọc $N = 50$ (tương ứng số tap $M = N + 1 = 51$), tại thời điểm lấy mẫu thứ $n$, đầu ra $y[n]$ là tổng chập rời rạc (tổng có trọng số) của mẫu hiện tại $x[n]$ và $50$ mẫu quá khứ gần nhất:

$$y[n] = \sum_{k=0}^{50} h[k] \cdot x[n - k]$$

Trong đó:
- $x[n]$ là tín hiệu đầu vào đã được khử mức DC và chuẩn hóa.
- $h[k]$ là hệ số lọc thứ $k$ (`fir_coefficients[k]`), gồm 51 hằng số `float`.

### 2.2. Vì sao chọn bộ lọc FIR cửa sổ Hamming cho đề tài này?
1. **Ổn định tuyệt đối (BIBO Stable)**: Công thức chỉ dùng các mẫu đầu vào $x[n-k]$, **không có vòng hồi tiếp từ đầu ra** $y[n-k]$ như bộ lọc IIR. Do đó bộ lọc không bao giờ bị tự kích dao động hay tràn số mất ổn định khi tính bằng dấu phẩy động 32-bit.
2. **Pha tuyến tính (Linear Phase)**: Bộ 51 hệ số có tính đối xứng gương qua tâm $k = 25$:
   $$h[k] = h[50 - k]$$
   Ví dụ trong [fir_coefficients.h](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Core/Inc/fir_coefficients.h): `h[0] = h[50] = 0.0007208276f`, `h[24] = h[26] = 0.22444156f`, đỉnh tâm `h[25] = 0.25019942f`. Tính đối xứng giúp mọi tần số trong dải thông (`250 Hz` và `600 Hz`) đều chịu cùng một **độ trễ nhóm không đổi**:
   $$\tau_g = \frac{N}{2} = \frac{50}{2} = 25\text{ mẫu} = \frac{25}{8000} = 3.125\text{ ms}$$
   Nhờ vậy dạng sóng tổng hợp sau khi lọc không bị méo pha.
3. **Khả năng lọc nhiễu từ cửa sổ Hamming**: Thay vì cắt cụt hàm $\text{sinc}$ (gây hiện tượng Gibbs với búp phụ lớn ở dải chắn), việc nhân với cửa sổ Hamming nén búp phụ dải chắn xuống mạnh (đạt suy hao dải chắn xấu nhất `29.76 dB` từ `1200 Hz` trở đi, triệt tiêu tone nhiễu `2000 Hz` tới `60.95 dB` và cải thiện SNR từ `4.54 dB` lên `20.54 dB` trong mô phỏng).

---

## 3. Firmware thực sự tính toán những gì cho mỗi mẫu?

Toàn bộ phép tính diễn ra trong hai hàm `FIR_ProcessSample()` và `FIR_USB_ProcessFrame()` ở [fir_usb_protocol.c](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Core/Src/fir_usb_protocol.c). Với mỗi mẫu mã ADC 12-bit (`uint16_t adcCode`) gửi từ MATLAB xuống, STM32 thực hiện lần lượt **6 bước tính toán** sau:

### Bước 1: Kẹp giới hạn (Clamping) mã ADC 12-bit
```c
if (adcCode > FIR_ADC_MAX_CODE) { // FIR_ADC_MAX_CODE = 4095U
    adcCode = FIR_ADC_MAX_CODE;
}
```
Bảo vệ phép tính nếu dữ liệu nhận được vượt quá dải 12-bit ($0 \dots 4095$).

### Bước 2: Quy đổi mã ADC sang điện áp thực ($0 \dots 3.3\text{ V}$)
```c
voltage = ((float)adcCode * FIR_ADC_VREF_V) / (float)FIR_ADC_MAX_CODE;
```
Tương ứng công thức:
$$V_{\text{adc}} = \frac{\text{adcCode} \times 3.3}{4095}$$

### Bước 3: Khử điện áp dịch mức (DC Offset) và phục hồi biên độ tín hiệu $x[n]$
```c
input = (voltage - FIR_ADC_MID_V) / FIR_VOLTS_PER_SIGNAL_UNIT;
```
Tương ứng công thức:
$$x[n] = \frac{V_{\text{adc}} - 1.65}{0.777941577874}$$

**Tại sao phải có bước này?** Bộ ADC của STM32 chỉ đọc được điện áp dương $0 \dots 3.3\text{ V}$, trong khi tín hiệu vô tuyến/băng gốc dao động quanh $0$ (có cả giá trị âm và dương). Do đó bên MATLAB đã dịch tín hiệu lên quanh điểm giữa $1.65\text{ V}$ với hệ số tỉ lệ $0.777941577874\text{ V/đơn vị}$. Firmware STM32 thực hiện phép biến đổi ngược để đưa $x[n]$ về đúng miền biên độ gốc trước khi lọc.

### Bước 4: Cập nhật vào Bộ đệm vòng (Circular Buffer) `firHistory[51]`
```c
firHistory[firWriteIndex] = input;
for (k = 0U; k < FIR_NUM_TAPS; ++k)
{
    uint32_t historyIndex = (firWriteIndex + FIR_NUM_TAPS - k) % FIR_NUM_TAPS;
    output += fir_coefficients[k] * firHistory[historyIndex];
}
firWriteIndex = (firWriteIndex + 1U) % FIR_NUM_TAPS;
```
- **Cơ chế bộ đệm vòng**: Thay vì phải dịch toàn bộ 50 phần tử trong mảng mỗi khi có 1 mẫu mới (tốn CPU), firmware giữ một mảng tĩnh `firHistory[51]` và chỉ dịch chuyển con trỏ ghi `firWriteIndex` xoay vòng từ `0` đến `50`.
- Khi `k = 0`, `historyIndex` trỏ đúng vào mẫu mới nhất $x[n]$; khi `k = 1`, trỏ lùi lại 1 ô là $x[n-1]$; ... đến `k = 50` là $x[n-50]$.
- **Lưu ý trạng thái liên tục**: Vì `firHistory` và `firWriteIndex` là biến `static`, bộ nhớ lịch sử được **giữ nguyên qua tất cả 125 gói USB** (giống như một chuỗi 8000 mẫu liên tục không bị reset ở biên mỗi gói 64 mẫu). Tuy nhiên, chính vì vậy nếu chạy lại script MATLAB lần thứ 2 mà không bấm nút **`NRST`** trên bo STM32, ~50 mẫu cuối của lần chạy trước sẽ còn sót lại trong `firHistory`.

### Bước 5: Tích chập FIR bằng FPU phần cứng (`float32`)
- Vòng lặp trên thực hiện **51 phép nhân-cộng (MAC)** dấu phẩy động 32-bit cho 1 mẫu.
- Mỗi gói USB chứa tối đa $64$ mẫu -> mỗi gói cần $64 \times 51 = 3264$ phép MAC. Với FPU phần cứng (`fpv4-sp-d16`) chạy ở xung nhịp `96 MHz`, toàn bộ 64 mẫu được tính xong chỉ trong khoảng vài trăm micro-giây.

### Bước 6: Scale $\times 10000$, làm tròn và đóng gói `int32`
```c
float scaledFloat = filtered * FIR_USB_SCALE; // FIR_USB_SCALE = 10000.0f
if (scaledFloat >= 0.0f)
    scaled = (int32_t)(scaledFloat + 0.5f);
else
    scaled = (int32_t)(scaledFloat - 0.5f);
```
- Thay vì đổi số thực sang chuỗi ASCII (chậm và tốn băng thông) hoặc truyền `float` thô, firmware nhân kết quả lọc với $10000$ rồi làm tròn thủ công (cộng/trừ $0.5$ để không phải link thêm thư viện làm tròn), ép thành số nguyên có dấu 32-bit (`int32`) và ghi ra bộ đệm truyền `responseBuffer` theo thứ tự **Little-Endian** (byte thấp trước).
- Bên phía PC, `run_stm32_fir_usb.m` đọc `int32` này và chia lại cho `10000` để lấy giá trị thực.

---

## 4. Cách firmware vận hành trên chip STM32F411CEU6

### 4.1. Quá trình khởi động (`main.c`)
Ngay sau khi bật nguồn hoặc nhấn nút `NRST`, hàm `main()` trong [main.c](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/stm32/stm32cubemx/TTVT/Core/Src/main.c) thực hiện tuần tự:
1. `HAL_Init()`: Khởi tạo Flash prefetch và bộ đếm `SysTick` (`1 ms`).
2. `SystemClock_Config()`: Lấy dao động nội **HSI 16 MHz**, đưa qua bộ nhân chia **PLL** (`PLLM = 16`, `PLLN = 192`, `PLLP = 2`, `PLLQ = 4`) để tạo:
   - Xung CPU & AHB & APB2 (`SYSCLK`): `96 MHz`
   - Xung APB1: `48 MHz`
   - Xung chuyên dụng cho bộ điều khiển USB OTG FS (`PLLQ`): `48 MHz`
3. `MX_GPIO_Init()`: Bật clock Port A (`GPIOA`).
4. `MX_USB_DEVICE_Init()`: Khởi tạo ngoại vi USB Device lớp CDC (Virtual COM Port) trên chân `PA11`/`PA12`.
5. Vào vòng lặp vô tận `while (1)` chỉ làm một việc: liên tục gọi `FIR_USB_Service()`.

### 4.2. Cơ chế Ngắt (ISR) kết hợp Vòng lặp chính

Firmware dùng mô hình **nhận bằng ngắt — tính ngay — gửi ở vòng lặp chính**:

```text
[PC / MATLAB]  -- gói 'FIR1' (USB OUT) -->  [Ngắt OTG_FS_IRQHandler]
                                                      |
                                                      v
                                             [CDC_Receive_FS()]
                                                      |
                                                      v
                                         [FIR_USB_ReceiveBytes()]
                                          - Tìm header 'FIR1'
                                          - Nhận đủ 7 + 2*count byte
                                          - Gọi FIR_USB_ProcessFrame()
                                            -> Tính 51 tap FIR cho từng mẫu
                                            -> Ghi gói 'OUT1' vào responseBuffer
                                            -> Đặt cờ responsePending = 1
                                                      |
                                                      v
[PC / MATLAB]  <-- gói 'OUT1' (USB IN) --  [while(1) -> FIR_USB_Service()]
                                            - Thấy responsePending == 1
                                            - Gọi CDC_Transmit_FS() cho tới khi USBD_OK
                                            - Xóa responsePending = 0
```

**Các chi tiết bảo vệ giao thức trong `fir_usb_protocol.c`:**
- **Tự đồng bộ lại khi lệch khung**: Nếu gặp byte rác không khớp `'F','I','R','1'`, bộ phân tích bỏ qua và tự bắt lại ngay khi thấy ký tự `'F'` mới.
- **Kiểm tra biên an toàn**: Nếu `count == 0` hoặc `count > 64`, parser tự reset về trạng thái chờ header để tránh tràn mảng `requestBuffer[135]`.
- **Chống ghi đè khi đang gửi**: Khi `responsePending != 0`, `FIR_USB_ReceiveBytes()` tạm bỏ qua byte mới cho đến khi `FIR_USB_Service()` đẩy xong gói `'OUT1'` lên PC. Điều này hoạt động ổn định vì phía MATLAB cũng chạy theo cơ chế hỏi-đáp tuần tự (gửi 1 gói -> đọc xong phản hồi rồi mới gửi gói tiếp theo).

---

## 5. Cấu trúc từng byte của giao thức USB CDC (`FIR1` / `OUT1`)

| Thành phần | Khung gửi: PC $\rightarrow$ STM32 (`FIR1`) | Khung trả về: STM32 $\rightarrow$ PC (`OUT1`) |
| :--- | :--- | :--- |
| **Byte 0..3** | Chuỗi ASCII `'FIR1'` (Header nhận dạng) | Chuỗi ASCII `'OUT1'` (Header phản hồi) |
| **Byte 4..5** | `sequence` (`uint16` Little-Endian, từ `0..124`) | `sequence` (`uint16` Little-Endian, khớp gói gửi) |
| **Byte 6** | `count` (`uint8`, số mẫu trong gói: `1..64`) | `count` (`uint8`, khớp số mẫu gói gửi) |
| **Phần dữ liệu** | `count` mẫu `adcCode` (`uint16` LE, `2 * count` byte) | `count` kết quả `round(y[n] * 10000)` (`int32` LE, `4 * count` byte) |
| **Kích thước tối đa** | $7 + 2 \times 64 = \mathbf{135\text{ byte}}$ | $7 + 4 \times 64 = \mathbf{263\text{ byte}}$ |

---

## 6. Nguồn gốc sai số giữa STM32 và MATLAB

Khi chạy đối chiếu bằng [run_stm32_fir_usb.m](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/TTVT/Matlab/run_stm32_fir_usb.m), đầu ra `STM32_Output` và `MATLAB_Output` sẽ gần như trùng khít, chỉ có một **sai số RMS rất nhỏ** (cỡ $10^{-5}$). Nếu giảng viên hỏi nguyên nhân, đó là do **2 yếu tố tất yếu** sau:

1. **Độ chính xác dấu phẩy động khác nhau**:
   - MATLAB tính toán bằng `double` (IEEE 754 — 64-bit, ~15–17 chữ số thập phân).
   - STM32 tính toán bằng `float` (IEEE 754 — 32-bit trên FPU phần cứng, ~7 chữ số thập phân).
2. **Lượng tử hóa khi truyền kết quả qua giao thức**:
   - STM32 nhân kết quả với $10000$ và làm tròn thành `int32` -> độ phân giải bước nhảy là $\Delta = 10^{-4}$.
   - Sai số làm tròn đều trên bước $\Delta$ có giá trị RMS lý thuyết khoảng:
     $$\text{RMSE}_{\text{quant}} \approx \frac{\Delta}{\sqrt{12}} = \frac{10^{-4}}{\sqrt{12}} \approx 2.89 \times 10^{-5}$$

Việc sai số thực nghiệm giữa chip STM32 thật và mô phỏng MATLAB chỉ nằm ở mức $\sim 10^{-5}$ (cụ thể kết quả đo thực tế trên STM32F411CEU6 đạt `RMSE = 2.880e-05`, `Max |err| = 5.009e-05` — nhỏ hơn rất nhiều so với sai số lượng tử hóa ADC 12-bit) là **bằng chứng định lượng khẳng định bộ lọc đã được triển khai chính xác hoàn toàn trên phần cứng STM32F411CEU6**.

---

## 7. Cơ chế liên kết phần cứng & Đường đi tín hiệu giữa 2 bo ESP32 (`CP2102`) và STM32F411

Trong quá trình thực nghiệm thực tế, vì cổng USB DFU trực tiếp trên bo STM32F411 gặp lỗi không ổn định ở tầng USB host, ta sử dụng bo **ESP32 DevKit** như một **mạch cầu USB–UART chuẩn `3.3 V`** (tương đương một module USB-to-TTL rời) kết nối tới ngoại vi `USART1` (`PA9/PA10`) của STM32F411 bằng firmware [TTVT_UART.bin](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/TTVT_UART.bin) (xem sơ đồ ảnh tại [so_do_noi_5_day.png](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/KET_QUA_THUC_NGHIEM_MOI/so_do_noi_5_day.png)).

### 7.1. Tại sao bo ESP32 lại làm mạch cầu USB–UART cho STM32 được?
Trên bo ESP32 DevKit có **2 con chip độc lập** cùng dùng chung cặp đường tín hiệu UART0:
1. **IC cầu USB–UART (`CP2102` — con chip vuông nhỏ gần cổng Micro-USB)**: làm nhiệm vụ chuyển đổi giao thức USB từ máy tính thành tín hiệu nối tiếp UART mức `3.3 V` (`TXD`, `RXD`).
2. **Vi điều khiển `ESP32` (nắp kim loại lớn)**: mặc định nối chân thu-phát `RX0/TX0` của nó với `TXD/RXD` của `CP2102`.

Khi ta nối chân **`EN` xuống `GND` trên bo ESP32**:
- Chân `EN` (Enable / Reset, tác động mức thấp) của chip ESP32 bị kéo chặt về `0 V`.
- Chip ESP32 bị giữ ở trạng thái **tắt hoàn toàn (Hardware Reset)** $\rightarrow$ toàn bộ các chân GPIO của ESP32 (bao gồm `TX0`, `RX0`) chuyển sang trạng thái **trở kháng cao (High-Z / thả nổi)**.
- Nhờ vậy chip ESP32 không phát xung và không xung đột điện áp trên đường dây, nhường hoàn toàn IC **`CP2102`** cho bo **STM32F411** sử dụng như một mạch USB–UART `3.3 V` thuần túy.

### 7.2. Giải thích đường đi tín hiệu & chức năng từng chân trong 5 dây

| Dây | Kết nối vật lý | Bản chất tín hiệu điện & Vai trò |
| :---: | :--- | :--- |
| **1** | **`EN` (ESP32) $\leftrightarrow$ `GND` (ESP32)** | Tín hiệu điều khiển mức logic `0` (`0 V`) liên tục để **khóa chip ESP32** vào trạng thái High-Z. |
| **2** | **`GND` (ESP32) $\leftrightarrow$ `GND` (STM32)** | **Đường tham chiếu `0 V` chung (Common Ground)**. Mọi bit `0` (`0 V`) và bit `1` (`3.3 V`) trên dây UART chỉ được 2 chip hiểu đúng khi có cùng mốc điện thế `0 V` này. |
| **3** | **`VIN` (ESP32) $\leftrightarrow$ `5V` (STM32)** | **Đường nguồn một chiều `5 V`** lấy từ cổng Micro-USB qua diode/mạch cấp nguồn sang chân `5V` của STM32, đi qua IC ổn áp LDO hạ xuống **`3.3 V`** nuôi lõi Cortex-M4F, mạch thạch anh `25 MHz` và LED `PC13`. *(Không cắm cáp USB-C vào STM32 cùng lúc để tránh chập/xung đột 2 nguồn `5 V`)*. |
| **4** | **`TX0` (ESP32) $\leftrightarrow$ `PA9` (STM32)** | **Chiều STM32 $\rightarrow$ PC (Gửi kết quả lọc `'OUT1'`)**. Lưu ý vì sao **nối thẳng `TX0` vào `PA9` (`USART1_TX`) mà không đảo chéo**: chữ `TX0` in trên bo là tên chân phát của *chip ESP32*, nên bên trong mạch in của bo ESP32 lỗ `TX0` đã được nối sẵn tới chân **`RXD` (chân nhận)** của IC `CP2102`. Khi `PA9` của STM32 phát chuỗi bit UART `3.3 V` (`115200 bps`), tín hiệu đi qua lỗ `TX0` vào thẳng **`RXD` của `CP2102`** rồi lên USB về MATLAB. |
| **5** | **`RX0` (ESP32) $\leftrightarrow$ `PA10` (STM32)** | **Chiều PC $\rightarrow$ STM32 (Gửi mẫu ADC `'FIR1'`)**. Chữ `RX0` là tên chân nhận của *chip ESP32*, nên bên trong mạch in lỗ `RX0` nối sẵn tới chân **`TXD` (chân phát)** của IC `CP2102`. Dữ liệu MATLAB ghi xuống `COM4` được `CP2102` chuyển thành chuỗi bit UART `3.3 V` (`115200 bps`) xuất ra lỗ `RX0` và đi thẳng vào chân **`PA10` (`USART1_RX`)** của STM32. |

### 7.3. Sơ đồ khối luồng tín hiệu hai chiều PC $\leftrightarrow$ `CP2102` $\leftrightarrow$ `STM32F411`

```text
+---------------+          USB (COM4)         +----------------------------------+
|   PC / MATLAB | <=========================> |     BO ESP32 (EN nối GND -> TẮT) |
|               |                             |  +----------------------------+  |
| - Gửi 'FIR1'  |                             |  | IC cầu USB-UART CP2102     |  |
| - Nhận 'OUT1' |                             |  |  TXD (3.3V)    RXD (3.3V)  |  |
+---------------+                             |  +-----+--------------+-------+  |
                                              |        | (in mạch)    | (in mạch)|
                                              |   Lỗ [RX0]       Lỗ [TX0]        |
                                              +--------+--------------+----------+
                                                       |              ^
                                            Dây 5      |              |  Dây 4
                                         (PC -> STM32) |              | (STM32 -> PC)
                                         UART 115200   v              |  UART 115200
                                              +--------+--------------+----------+
                                              |   Chân [A10]      Chân [A9]      |
                                              |  (USART1_RX)     (USART1_TX)     |
                                              |                                  |
                                              |   STM32F411CEU6 (HSE 25 MHz)     |
                                              |   - SYSCLK = 96 MHz, FPU cứng    |
                                              |   - Tính FIR 51 taps             |
                                              |   - Nháy LED PC13 theo từng gói  |
                                              +----------------------------------+
                                                Nguồn: VIN (ESP32) -> 5V (STM32)
                                                Mass : GND (ESP32) <-> GND (STM32)
```

### 7.4. Hai chế độ hoạt động dùng chung cặp chân `PA9/PA10` và cải tiến trong `TTVT_UART`
Cặp chân `PA9/PA10` trên STM32F411 đảm nhiệm **cả 2 giai đoạn** mà không cần đổi dây:
1. **Chế độ Nạp Firmware (UART System Bootloader)**: Khi nhấn `BOOT0 + NRST`, ROM bootloader tích hợp sẵn của ST tự lắng nghe `PA9/PA10` ở chuẩn `115200 bps, 8E1` (Even Parity) để nhận lệnh xóa Sector và ghi `TTVT_UART.bin` vào Flash `0x08000000`.
2. **Chế độ Chạy Bộ lọc FIR ([main_uart.c](file:///E:/Project/Th%C3%B4ng%20tin%20v%C3%B4%20tuy%E1%BA%BFn/KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c))**: Sau khi boot vào địa chỉ `0x08000000`, firmware thực hiện:
   - Chuyển nguồn PLL sang **thạch anh ngoài `HSE 25 MHz`** (`PLLM = 25`, `PLLN = 192`, `PLLP = 2` $\rightarrow$ `SYSCLK = 96.000 MHz`, `APB2 = 96.000 MHz`), loại bỏ hoàn toàn sai số tốc độ baud so với dao động nội `HSI 16 MHz`.
   - Khởi tạo lại hoàn toàn `USART1` (`FORCE_RESET` để xóa cấu hình parity `8E1` của bootloader), đặt `BRR = 833U` (`115,246 bps`, sai số `+0.04%`) và phát 2 stop bits (`USART_CR2_STOP_1`) để đảm bảo **0 lỗi bit** trên toàn bộ 125 gói.
   - Tự động xóa bộ đệm lịch sử `firHistory[51]` khi nhận `sequence == 0` (không cần bấm `NRST` trước mỗi lần chạy lại MATLAB) và đảo trạng thái LED `PC13` sau mỗi gói xử lý xong.

