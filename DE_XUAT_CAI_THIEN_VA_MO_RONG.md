# Năm hướng mở rộng bộ lọc FIR trên STM32F411 và MATLAB

Tài liệu thực hành đi kèm [cẩm nang STM32 FIR](TONG_HOP_BAN_CHAT_VA_THUC_HANH_STM32_FIR.md). Các đoạn lệnh MATLAB dùng R2025a trên Windows. Các bước nạp Flash là hướng dẫn cho lần thử phần cứng sau này.

---

## Mục lục
1. [Mục 1 — Đánh giá hiện trạng đề tài (Bài tập lớn Thông tin vô tuyến)](#muc-1)
2. [Mục 2 — Mở rộng 1: So sánh Đánh đổi Thiết kế (Cửa sổ, Bậc lọc & FIR vs IIR)](#muc-2)
3. [Mục 3 — Mở rộng 2: Đo Hiệu năng Thực thi Thật trên STM32 (`DWT->CYCCNT` & FPU Cứng vs Mềm)](#muc-3)
4. [Mục 4 — Mở rộng 3: Bài test Mô phỏng & Thực nghiệm Tác động Tần số Doppler](#muc-4)
5. [Mục 5 — Mở rộng 4: Lọc Tín hiệu Điều chế Số BPSK & Đo BER qua STM32](#muc-5)
6. [Mục 6 — Mở rộng 5 (Tùy chọn phần cứng): Lọc Analog Thật Thời gian thực (`ADC1 + TIM3 + DMA`)](#muc-6)

---

<a id="muc-1"></a>

## Mục 1 — Đánh giá hiện trạng đề tài (Bài tập lớn Thông tin vô tuyến)

**Mốc đối chiếu hiện tại.** Dự án đã có bản ghi 8.000 mẫu qua STM32F411CEU6 với RMSE 2,88 × 10⁻⁵ so với MATLAB. Mô phỏng FIR Hamming bậc 50 cho SNR tăng 16,01 dB và suy hao 60,95 dB tại 2.000 Hz. Đây là dữ liệu gốc để so sánh khi mở rộng.

Ba câu hỏi nên giải quyết tiếp trong báo cáo
1. Hamming bậc 50 giữ được gì và đánh đổi những gì so với các thiết kế khác?
2. Mỗi khối lọc tiêu tốn bao nhiêu chu kỳ CPU khi đo trên STM32?
3. Dịch tần ảnh hưởng thế nào đến SNR và lọc BPSK thay đổi tỉ lệ lỗi bit ra sao?

| Gói mở rộng | Mục tiêu chính | Có cần thêm linh kiện? | Cần nạp lại STM32? | Giá trị cho báo cáo |
| :--- | :--- | :---: | :---: | :--- |
| **Mở rộng 1** | So sánh cửa sổ / bậc lọc / FIR vs IIR | Không | Không (MATLAB thuần) | Rất cao (chứng minh thiết kế) |
| **Mở rộng 2** | Đo `DWT->CYCCNT` + FPU cứng vs mềm | Không | Có (nạp thêm bộ đếm) | Cao (chứng minh phần cứng) |
| **Mở rộng 3** | Quét tác động dịch tần **Doppler** | Không | Không (dùng `TTVT_UART.bin` sẵn) | Rất cao (gắn chặt Vô tuyến) |
| **Mở rộng 4** | Truyền BPSK qua STM32 & đo **BER** | Không | Không (dùng `TTVT_UART.bin` sẵn) | Vượt trội (tín hiệu số thật) |
| **Mở rộng 5** | Lọc analog thật `ADC1 + TIM3 + DMA` | Có (mạch phân áp + phát sóng) | Có | Tùy giảng viên yêu cầu |

### Bắt đầu từ đâu?

Nếu muốn có kết quả cho báo cáo mà chưa cần sửa firmware, làm **Mục 2 → 4 → 5** trên PC. Khi mô phỏng đạt, lặp lại 4 và 5 qua COM. Để Mục 3 và 6 cho hai bản firmware thử nghiệm riêng. Chỉ thực hiện phần nạp khi đã sẵn sàng thay chương trình trong Flash.

1. Mở MATLAB R2025a. Trong **Command Window**, chạy lần lượt các lệnh dưới đây. Đường dẫn tính từ thư mục thực tế của dự án.
   
   ```matlab
   cd('E:\Project\Thông tin vô tuyến\THUC_HANH_MO_RONG\Matlab')
   which fir1
   which grpdelay
   which compare_filters
   which fir_extension_run
   assert(isfile("simulation_output/simulation_results.mat"))
   S = load("simulation_output/simulation_results.mat");
   assert(S.fs==8000 && S.fc==1000 && numel(S.b)==51 && numel(S.adcCode)==8000)
   assert(abs(S.voltsPerSignalUnit-0.777941577874)<1e-10)
   ```
2. Nếu thiếu `fir1` hoặc `grpdelay`, kiểm tra Signal Processing Toolbox bằng `ver`. Nếu thiếu MAT, chạy [Thongtinvotuyen.m](THUC_HANH_MO_RONG/Matlab/Thongtinvotuyen.m) với thông số gốc rồi chạy lại khối kiểm tra. Script gốc ghi lại kết quả mô phỏng, vì vậy hãy lưu riêng bộ dữ liệu đã tùy chỉnh trước. Nếu hệ số hay thang ADC đã đổi, đối chiếu [header gốc](THUC_HANH_MO_RONG/Matlab/simulation_output/fir_coefficients.h) với firmware trước khi chạy HIL.
3. Chạy **không đối số** để mô phỏng. Các file mới nằm dưới `simulation_output/extensions/`. Tên thư mục `sim` là kết quả mô phỏng và `hil` là lượt thực sự gọi COM. Chạy lại cùng chế độ sẽ cập nhật file của chế độ đó. Đổi tên thư mục kết quả cũ nếu cần giữ nhiều lần đo.
4. Khi cần dùng bo, xem [sơ đồ năm dây](KET_QUA_THUC_NGHIEM_MOI/so_do_noi_5_day.png). Ngắt nguồn khi đổi dây. EN–GND trên DevKit, GND–GND, VIN–5V, TX0–PA9, RX0–PA10. Chỉ cấp nguồn qua Micro-USB của DevKit. Không đồng thời cắm USB-C của Black Pill. Để BOOT0 thấp, reset, đợi LED PC13 nháy hai lần và đóng kết nối CubeProgrammer.
5. Chạy `serialportlist("available")`. Chọn đúng cổng CP2102 bằng cách so sánh danh sách trước và sau khi cắm. Ví dụ dưới dùng `port = "COM4"`, cần thay bằng kết quả trên máy. Với **firmware UART chuẩn**, thử trước một lượt dữ liệu gốc.

   ```matlab
   port = "COM4";
   [y,z] = fir_extension_run(S.adcCode,S.b,port);
   assert(numel(z)==8000 && all(isfinite(z)))
   rmse = sqrt(mean((z-y).^2))
   assert(rmse<1e-4)
   ```

   Kỳ vọng khoảng 2,88 × 10⁻⁵ với bản ghi gốc. [Hàm dùng chung](THUC_HANH_MO_RONG/Matlab/fir_extension_run.m) kiểm tra chữ ký OUT1, sequence và count, mỗi lượt bắt đầu bằng seq = 0. Nếu sai header hoặc timeout, dừng, kiểm tra chế độ firmware, COM, dây và reset bo rồi chạy lại từ gói 0. Nếu nhận đủ nhưng RMSE cao, kiểm tra 51 hệ số, hệ số đổi ADC và phép chia 10.000. Không dùng `yAligned` làm tham chiếu HIL.

**Phạm vi số liệu.** Chỉ những phép thử đã chạy mới được ghi thành kết quả. Ô STM32 bằng NaN trong chế độ mô phỏng nghĩa là chưa đo, không phải sai số bằng 0. Ngưỡng RMSE 10⁻⁴ lấy từ dự án. Các ngưỡng phân tích khác bên dưới là lựa chọn khảo sát.

---

<a id="muc-2"></a>

## Mục 2 — Mở rộng 1: So sánh Đánh đổi Thiết kế (Cửa sổ, Bậc lọc & FIR vs IIR)

### 2.1. Lý thuyết bản chất (Trực giác trước, Công thức sau)

#### A. Đánh đổi giữa các loại Cửa sổ (Windowing Trade-off)
Hãy hình dung việc thiết kế FIR giống như **dùng kéo cắt một dãy sóng $\text{sinc}$ dài vô tận thành đoạn ngắn `51` điểm**:
- Cắt trực tiếp bằng cửa sổ chữ nhật tạo búp chính hẹp nhưng búp phụ lớn. Mức −13 dB trong bảng là đặc tính gần đúng của cửa sổ.
- Hann, Hamming và Blackman giảm trọng số gần hai đầu để hạn chế búp phụ, đổi lại vùng chuyển tiếp thường rộng hơn. Hai đầu Hamming bằng 0,08.

| Loại cửa sổ (`N = 50`) | Mức búp phụ đầu tiên (lý thuyết) | Đặc điểm nổi bật | Khi nào nên chọn? |
| :--- | :---: | :--- | :--- |
| **Rectangular** (`rectwin`) | ~`-13 dB` | Sườn cắt hẹp nhất nhưng rò nhiễu cực lớn | Hiếm khi dùng trực tiếp |
| **Hann** (`hann`) | ~`-31 dB` | Đuôi tắt nhanh dần ở xa dải cắt | Khi cần nhiễu ở rất xa bị triệt mạnh |
| **Hamming** (`hamming`) | ~`-43 dB` | Gợn nhỏ, cân bằng vùng chuyển tiếp và búp phụ | So theo tiêu chí dải chắn toàn phần |
| **Blackman** (`blackman`) | ~`-58 dB` | Dải chắn cực sạch, nhưng vùng chuyển tiếp rộng hơn ~50% | Khi cần suy hao >55 dB mà chấp nhận tăng bậc lọc |

#### B. Quy luật đánh đổi theo Bậc lọc $N$ (`20`, `50`, `100`)
Độ rộng vùng chuyển tiếp $\Delta f$ (từ mép dải thông sang mép dải chắn) tỉ lệ nghịch với số tap:
$$\Delta f \propto \frac{f_s}{N}, \qquad \tau_g = \frac{N}{2\,f_s}, \qquad \text{Chi phí CPU} = N + 1 \text{ phép MAC/mẫu}$$
- **Bậc 20** có 21 MAC/mẫu, trễ 1,25 ms, suy hao 49,86 dB tại 2.000 Hz.
- **Bậc 50** có 51 MAC/mẫu, trễ 3,125 ms, suy hao 60,95 dB tại 2.000 Hz.
- **Bậc 100** có 101 MAC/mẫu, trễ 6,25 ms, suy hao 66,19 dB tại 2.000 Hz.

#### C. Tại sao chọn FIR bậc 50 thay vì IIR Butterworth bậc 6?
Butterworth bậc 6 có 7 hệ số tử và 6 hệ số mẫu ngoài a[0] = 1. Cần đo đáp ứng để so sánh với FIR 51 tap.
- Với tín hiệu nhiều tần số, trễ nhóm IIR thay đổi theo tần số, có thể làm biến dạng sóng tổng. Đo ở 250 Hz và 600 Hz để định lượng.
- Ngoài ra IIR có vòng hồi tiếp $y[n-k]$, rất nhạy với sai số làm tròn `float32` / `int16` khi triển khai nhúng.

### 2.2. Thực hành so sánh bảy thiết kế

1. Mở [compare_filters.m](THUC_HANH_MO_RONG/Matlab/compare_filters.m). Hàm lấy cùng `xAdc` và `desired` cho cả bảy cấu hình. Giữ nguyên file thiết kế và header của bo.
2. Tại thư mục MATLAB vừa chuẩn bị, chạy khối dưới. Mỗi dòng là một thiết kế. Các dòng Hamming50 chỉ cần tính một lần và được dùng lại ở cả ba phép so sánh.

```matlab
T = compare_filters();
disp(T)
T(1:4,["Design","Ripple_dB","StopMin_dB","Tone2000_dB","SNRout_dB"])
T([5 3 6],["Design","FIR_MACs","FIR_delay_ms","StopMin_dB"])
T([3 7],["Design","Delay250_samples","Delay600_samples","Tone2000_dB"])
open('simulation_output/extensions/compare/filter_comparison_metrics.csv')
```

3. **Đổi cửa sổ.** Mở `compare_windows.png` trong cùng thư mục CSV. Xem độ gợn 0–800 Hz (nhỏ hơn tốt hơn), mức suy hao nhỏ nhất từ 1.200 Hz (lớn hơn tốt hơn) và suy hao riêng tại 2.000 Hz. Búp phụ của cửa sổ và độ suy hao toàn bộ bộ lọc là hai đại lượng khác nhau. **Lưu ý:** `StopMin_dB` đo cố định từ `f ≥ 1.200 Hz` khiến `Blackman50` (`21,17 dB`) thấp hơn `Rect50` (`23,32 dB`) do dải chuyển tiếp rộng hơn, dù tại `2.000 Hz` Blackman suy hao tới **`85,63 dB`** (so với `37,48 dB` của `Rect50`).
4. **Đổi bậc.** Trên `compare_orders.png`, đối chiếu Hamming20/50/100. Số lượt nhân cộng mỗi mẫu là 21/51/101. Trễ nhóm tương ứng 1,25/3,125/6,25 ms. Đừng kết luận chỉ từ một tần số vì điểm triệt có thể dịch khi đổi bậc.
5. **Đổi loại.** Xem `compare_fir_vs_iir_groupdelay.png` trong 0–800 Hz. So hai cột trễ ở 250 và 600 Hz. Với IIR, các cột dành riêng cho FIR để NaN. Cùng nhập 1.000 Hz vào `fir1` (`fc` ở **`−6 dB`**) và `butter` (`fc` ở **`−3 dB`**) không bảo đảm hai bộ lọc có cùng độ lợi tại mép hoặc đạt cùng đặc tả.
6. **Tự kiểm tra.** Hamming50 phải cho khoảng 0,314 dB gợn, 29,76 dB suy hao tối thiểu, 60,95 dB tại 2.000 Hz và 25 mẫu trễ. Hàm bỏ 101 mẫu đầu cho mọi thiết kế để lấy cùng khoảng đánh giá. SNR có thể hơi khác script gốc bỏ 51 mẫu. Nếu số liệu khác lớn, kiểm tra MAT và kết quả `which compare_filters -all`.
7. **Đối chiếu lần chạy mẫu.** Với bốn cửa sổ bậc 50, Hamming cho mức suy hao tối thiểu toàn dải chắn cao nhất (29,76 dB). Blackman đạt 85,63 dB riêng tại 2.000 Hz nhưng chỉ 21,17 dB ở điểm yếu nhất của dải chắn.
8. **Viết kết luận.** Chọn trước ràng buộc, ví dụ trễ ≤ 3,2 ms và suy hao tại 2.000 Hz ≥ 50 dB. Lọc các dòng đạt, sau đó so dải chắn và chi phí. Nêu rõ đây là tiêu chí minh họa. Giữ bảng CSV và ba hình làm bằng chứng.

---

<a id="muc-3"></a>

## Mục 3 — Mở rộng 2: Đo Hiệu năng Thực thi Thật trên STM32 (`DWT->CYCCNT` & FPU Cứng vs Mềm)

### 3.1. Lý thuyết phần cứng Cortex-M4 (`DWT->CYCCNT` và Hard-Float vs Soft-Float)

1. **Bộ đếm chu kỳ phần cứng `DWT->CYCCNT` là gì?**
   - Bên trong lõi ARM Cortex-M4 có sẵn một đồng hồ bấm giờ siêu chính xác tên là **Data Watchpoint and Trace (`DWT->CYCCNT`)** tự động tăng lên `1` sau **mỗi 1 xung nhịp CPU**.
   - Với thạch anh `HSE 25 MHz` $\rightarrow$ `SYSCLK = 96 MHz`, mỗi nấc đếm tương ứng đúng:
     $$1\text{ chu kỳ} = \frac{1}{96 \times 10^6} \approx \mathbf{10.42\text{ ns}}$$
   - Nếu đo tổng số chu kỳ $\Delta C$ để lọc xong một gói **`64` mẫu**, ta suy ra ngay 3 thông số phần cứng đắt giá:
     $$t_{\text{mẫu}} = \frac{\Delta C}{64 \times 96 \times 10^6}, \qquad \text{CPU Load} = \frac{t_{\text{mẫu}}}{125\text{ }\mu\text{s}} \times 100\%, \qquad f_{s,\max} = \frac{1}{t_{\text{mẫu}}}$$
2. **Tại sao so sánh FPU Cứng vs FPU Mềm (`-mfloat-abi=hard` vs `-mfloat-abi=soft`)?**
   - **Hard.** Bản gốc có lệnh `VFMA.F32`. Việc sinh lệnh cụ thể còn phụ thuộc lựa chọn tối ưu của trình biên dịch.
   - **Soft.** Dùng phép toán số thực bằng phần mềm. Không dùng `softfp` thay cho `soft` vì `softfp` vẫn có thể sinh lệnh FPU. Đo rồi mới kết luận nhanh hơn bao nhiêu. Xem [GCC ARM Options](https://gcc.gnu.org/onlinedocs/gcc/ARM-Options.html).

### 3.2. Thực hành đo hai bản firmware với cùng một bộ dữ liệu

**Phạm vi đo.** Bắt đầu sau khi dựng tiêu đề trả lời và kết thúc ngay sau vòng xử lý count mẫu. Số chu kỳ bao gồm giải mã ADC, FIR, nhân 10.000, làm tròn và xếp byte kết quả. Không tính chờ UART, gửi phản hồi, reset lịch sử hay dựng header. Đặt tên phép đo là “xử lý một khối 64 mẫu”. Muốn đo riêng FIR, tách sẵn 64 mã ra mảng đầu vào, chỉ đặt bộ đếm quanh vòng gọi `FIR_ProcessSample` và lưu kết quả vào mảng được dùng để đóng gói sau đó.

#### Bước 1. Tạo bản sao ASCII

Mở **PowerShell tại gốc dự án**, giữ nguyên cửa sổ này cho cả ba khối lệnh. Mỗi lần chạy bước 1 tạo thư mục tạm riêng. Không sửa CubeMX, firmware UART gốc hay các hệ số gốc.

```powershell
$ErrorActionPreference = 'Stop'
$root = (Get-Location).Path
$work = Join-Path $env:TEMP ("TTVT_bench_" + [guid]::NewGuid().ToString('N'))
if ($work -match '[^\x00-\x7F]') { throw 'Chon TEMP chi co ky tu ASCII' }
New-Item -ItemType Directory -Path $work | Out-Null
$base = Join-Path $root 'stm32/stm32cubemx/TTVT'
foreach ($item in 'Core','Drivers','STM32F411CEUX_FLASH.ld') {
    Copy-Item -LiteralPath (Join-Path $base $item) -Destination $work -Recurse
}
Copy-Item 'KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c' $work
Copy-Item 'THUC_HANH_MO_RONG/Matlab/simulation_output/fir_coefficients.h' "$work/Core/Inc/fir_coefficients.h" -Force
$gcc = (Get-ChildItem 'stm32/STM32CubeIDE_2.2.0' -Recurse -Filter arm-none-eabi-gcc.exe |
    Select-Object -First 1).FullName
$cli = Join-Path $root 'stm32/instalcubeprog/bin/STM32_Programmer_CLI.exe'
Set-Location -LiteralPath $work
$work
```

#### Bước 2. Chèn phần đo vào bản sao

Chỉ chạy khối sau **một lần** trên bản sao mới. Lệnh bật bộ đếm sau cấu hình clock, mở rộng mảng phản hồi thêm 4 byte, đặt t0 ngay trước vòng lặp và thêm delta dạng uint32 Little-Endian trước khi đảo LED. Không nối thêm byte vào một mảng chỉ có 263 byte.

```powershell
$c=Get-Content -Raw main_uart.c
$c=$c.Replace('responseBuffer[FIR_MAX_RESPONSE_SIZE];','responseBuffer[FIR_MAX_RESPONSE_SIZE + 4U];').Replace('  SystemClock_Config();',@'
  SystemClock_Config();
  CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
  DWT->CYCCNT = 0U;
  DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;
  __DSB();
  __ISB();
'@).Replace('  for (i = 0U; i < count; ++i)',@'
  uint32_t t0 = DWT->CYCCNT;
  for (i = 0U; i < count; ++i)
'@).Replace('  HAL_GPIO_TogglePin(GPIOC, GPIO_PIN_13);',@'
  uint32_t delta = DWT->CYCCNT - t0;
  for (uint32_t shift = 0U; shift < 32U; shift += 8U) {
    responseBuffer[outIndex++] = (uint8_t)(delta >> shift);
  }
  HAL_GPIO_TogglePin(GPIOC, GPIO_PIN_13);
'@)
Set-Content -Encoding ascii -LiteralPath main_uart.c -Value $c
```

Chạy `Select-String -Path main_uart.c -Pattern 'CYCCNT|FIR_MAX_RESPONSE_SIZE \+ 4U|delta >>'`. Phải thấy các vị trí bật, đọc đầu/cuối và ghi kết quả. Nếu file nguồn đã thay đổi làm phép thay chuỗi không khớp, dừng để đối chiếu [main_uart.c](KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c) trước khi build.

#### Bước 3. Biên dịch sạch từng ABI

Dùng cùng mã, dữ liệu, mức tối ưu và linker script. Không liên kết thêm `main.c` của USB CDC hay `stm32f4xx_it.c` vì bản UART đã định nghĩa main và các handler. Lệnh compile và link một lượt cho từng cấu hình, không tái sử dụng object khác ABI.

```powershell
$src = @('main_uart.c','Core/Src/system_stm32f4xx.c','Core/Startup/startup_stm32f411ceux.s')
$hal = 'Drivers/STM32F4xx_HAL_Driver'
foreach ($suffix in '','_cortex','_gpio','_rcc','_rcc_ex','_pwr','_pwr_ex','_flash','_flash_ex') {
    $src += "$hal/Src/stm32f4xx_hal$suffix.c"
}
foreach ($abi in 'hard','soft') {
    $flags = @('-mcpu=cortex-m4','-mthumb',"-mfloat-abi=$abi",'-O2','-DSTM32F411xE',
       '-DUSE_HAL_DRIVER','-ICore/Inc',"-I$hal/Inc",'-IDrivers/CMSIS/Include',
       '-IDrivers/CMSIS/Device/ST/STM32F4xx/Include','-ffunction-sections','-fdata-sections',
       '-fno-use-linker-plugin','--specs=nano.specs','--specs=nosys.specs',
       '-TSTM32F411CEUX_FLASH.ld','-Wl,--gc-sections')
    if ($abi -eq 'hard') { $flags += '-mfpu=fpv4-sp-d16' }
    & $gcc @flags @src -o "bench_$abi.elf"
    if ($LASTEXITCODE -ne 0) { throw "Loi build $abi" }
    & (Join-Path (Split-Path $gcc) 'arm-none-eabi-objcopy.exe') -O binary "bench_$abi.elf" "bench_$abi.bin"
    if ($LASTEXITCODE -ne 0) { throw "Loi objcopy $abi" }
    Get-Item "bench_$abi.bin" | Select-Object Name,Length
}
```

Trong lần kiểm tra với ARM GCC 14.3 của dự án, hai file BIN tạo được có kích thước 5.572 và 7.080 byte theo thứ tự hard, soft. Kích thước có thể đổi theo toolchain. Linker có thể cảnh báo syscall của nosys như `_read` hoặc `_write`. Bản thử này dùng thanh ghi USART, không dùng các lời gọi đó. Nếu có lỗi ABI hay thiếu header, không nạp file cũ. Kiểm tra `$gcc`, thư mục hiện hành và build lại từ bước 1.

#### Bước 4. Nạp có chủ đích từng bản

**Thao tác này xóa sector 0 và 1 rồi ghi Flash.** Chỉ dùng trên đúng Black Pill của dự án khi đã lưu chương trình cần giữ. Đảm bảo có [BIN chuẩn để khôi phục](KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/TTVT_UART.bin). Đóng mọi kết nối COM. Giữ BOOT0, nhấn rồi thả NRST, thả BOOT0. Điền cổng thật và chọn đúng một bản mỗi lượt.

```powershell
$port = 'COM4'
$image = 'bench_hard.bin'
if (!(Test-Path $cli) -or !(Test-Path $image)) { throw 'Kiem tra CLI va BIN' }
& $cli -c "port=$port" br=115200 -e 0 1 -w $image 0x08000000 -v -s 0x08000000
```

Chờ xác minh thành công, BOOT0 thấp, nhấn NRST và đợi LED nháy hai lần. Nếu không kết nối được, kiểm tra lại BOOT0 và cổng. Không tiếp tục đo khi verify lỗi.

#### Bước 5. Đọc 125 số đo trong MATLAB

Bản đo vẫn nhận 135 byte nhưng trả **267 byte** gồm 7 byte tiêu đề, 256 byte FIR và 4 byte chu kỳ. Dùng đối số thứ tư `true` trong hàm chung. Script HIL cũ chỉ đọc 263 byte nên sẽ lệch khung khi sang gói thứ hai.

```matlab
S = load("simulation_output/simulation_results.mat");
port = "COM4"; abi = "hard";  % thay theo ban da nap
[y,z,C] = fir_extension_run(S.adcCode,S.b,port,true);
assert(all(isfinite(C) & C>0) && numel(C)==125)
assert(sqrt(mean((z-y).^2))<1e-4)
folder = fullfile("simulation_output","extensions","bench");
if ~isfolder(folder), mkdir(folder); end
P = table((0:124)',C,C/64,C/64/96,100*C/(64*12000), ...
    'VariableNames',["Sequence","Cycles","CyclesPerSample","usPerSample","Load_pct"]);
writetable(P,fullfile(folder,"bench_"+abi+".csv"))
disp([min(C) median(C) max(C)])
disp([max(P.usPerSample) max(P.Load_pct)])
```

- Nếu C bằng 0, kiểm tra bit TRCENA, CYCCNTENA và hai lần đọc bộ đếm. Nếu timeout ngay gói 0, kiểm tra đã nạp đúng bản có 4 byte phụ chưa. Không dừng debugger giữa hai lần đọc.
- Lặp bước 4 và 5 với `bench_soft.bin` và `abi = "soft"`. Dùng `median(C_hard)` và `median(C_soft)` từ hai cột Cycles để tính hệ số tăng tốc bằng trung vị soft chia trung vị hard. Nên lặp ba lượt và đổi hậu tố tên file cho từng lượt để giữ số đo.
- Ở 96 MHz, khối 64 mẫu có ngân sách 768.000 chu kỳ. So **max(C)** với ngân sách này rồi tính thêm phần còn lại của ứng dụng. 96.000.000 × 64 / median(C) chỉ là thông lượng tính toán ước lượng. Không dùng nó để tuyên bố UART đạt tốc độ đó.

#### Bước 6. Khôi phục

Trong PowerShell khi còn ở `$work`, chạy `Copy-Item (Join-Path $root 'KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/TTVT_UART.bin') .`. Lặp bước 4 với `$image = 'TTVT_UART.bin'`, sau đó chạy bài kiểm tra chuẩn ở Mục 1 **không có** đối số true. Kiểm tra lại 8.000 kết quả và RMSE. Chạy `Set-Location -LiteralPath $root` để về thư mục gốc.

---

<a id="muc-4"></a>

## Mục 4 — Mở rộng 3: Bài test Mô phỏng & Thực nghiệm Tác động Tần số Doppler

### 4.1. Lý thuyết bản chất (Từ trực giác đến công thức)

1. **Trực giác hiệu ứng Doppler**:
   - Giống như tiếng còi xe cứu thương khi lao về phía bạn thì **cao vút lên** (tần số tăng `+f_d`), còn khi chạy ra xa thì **trầm hẳn xuống** (tần số giảm `-f_d`).
   - Trong Thông tin vô tuyến, khi máy phát và máy thu chuyển động tương đối với vận tốc $v$ hợp góc $\theta$ so với tia sóng mang tần số $f_c$, tần số tín hiệu thu được bị dịch một lượng:
     $$f_d = \frac{v}{c}\,f_c\cos\theta \qquad (c \approx 3\times 10^8\text{ m/s})$$
   - **Quy đổi thực tế ở băng `f_c = 2.4 GHz`**:
     - Xe chạy **`100 km/h`** ($27.8\text{ m/s}$) $\rightarrow$ $f_d \approx \mathbf{222\text{ Hz}}$.
     - Tàu cao tốc / UAV **`225 km/h`** ($62.5\text{ m/s}$) $\rightarrow$ $f_d \approx \mathbf{500\text{ Hz}}$.
2. **Phân biệt 2 khái niệm quan trọng trong đề tài**:
   - **Doppler Shift ($f_d$)**: Dịch chuyển toàn bộ phổ sang phải (`+f_d`) hoặc sang trái (`-f_d`) — đây là thứ tác động trực diện lên **vị trí tần số cắt `fc = 1000 Hz`** của bộ lọc FIR cố định.
   - **Doppler spread** mô tả độ rộng phân bố dịch tần của nhiều đường truyền. Thời gian tương quan thường giảm khi độ trải tăng, tùy mô hình và ngưỡng tương quan. Bài quét một độ lệch cố định không đo đại lượng này.

```mermaid
flowchart LR
    subgraph POS["Kịch bản A: Dịch dương (+f_d = +400..+500 Hz)"]
        S600["Tín hiệu hữu ích 600 Hz"] -->|"+400 Hz"| S1000["Bị đẩy lên 1000..1100 Hz<br/>(VƯỢT QUA fc = 1000 Hz)"]
        S1000 --> CUT["FIR làm suy giảm thành phần hữu ích"]
    end

    subgraph NEG["Kịch bản B: Dịch âm (-f_d = -800..-1000 Hz)"]
        I2000["Nhiễu kênh lân cận 2000 Hz"] -->|"-800 Hz"| I1200["Bị kéo tụt về 1200..1000 Hz<br/>(Suy hao thay đổi theo tần số)"]
        I1200 --> LEAK["Mức nhiễu tăng khi tiến về mép cắt"]
    end
```

3. **Lưu ý toán học cực quan trọng khi lập trình đo chỉ số Doppler**:
   - Trong `Thongtinvotuyen.m`, tín hiệu sạch gốc là `desired` (`250 Hz + 600 Hz`). Khi có Doppler $f_d$, tín hiệu sạch thu được trước bộ lọc là:
     $$s_{\text{rx}}(t) = 0.65\sin(2\pi (250 + f_d) t) + 0.30\sin(2\pi (600 + f_d) t)$$
     và nhiễu kênh lân cận bị dịch thành $2000 + f_d\text{ Hz}$ (khi xét `f_d < 0`, thành phần $2000 + f_d$ tụt dần về `1000 Hz`; nếu `f_d` rất âm khiến `250 + f_d < 0`, giữ dấu của tần số trong hàm sin để bảo toàn pha).
   - **Phải đo ĐỒNG THỜI cả 2 chỉ số mới thấy đủ bức tranh** (nếu chỉ đo `SNRout` dễ hiểu nhầm khi `+f_d` lớn):
     1. **Độ bảo toàn công suất tín hiệu hữu ích ($\text{Signal Gain / Pass Loss dB}$)**:
        $$G_{\text{sig}}(\text{dB}) = 10\log_{10}\!\left(\frac{\text{mean}(y_{\text{desired}}^2)}{\text{mean}(s_{\text{rx}}^2)}\right)$$
        Khi `f_d = +400..+500 Hz`, thành phần `600 + f_d` vượt `1000 Hz` bị cắt $\rightarrow$ $G_{\text{sig}}$ tụt âm (mất tín hiệu hữu ích!).
     2. **Tỉ số Tín hiệu / Nhiễu đầu ra ($\text{SNR}_{\text{out}}$)**:
        $$\text{SNR}_{\text{out}}(\text{dB}) = 10\log_{10}\!\left(\frac{\text{mean}(y_{\text{desired}}^2)}{\text{mean}(y_{\text{noise}}^2)}\right)$$
        Khi `f_d = -800..-1000 Hz`, mức lọt nhiễu tăng khi tiến về −1.000 Hz. Xem số đo ở bảng bên dưới.

4. **Ba hướng khảo sát ở máy thu**:
   - **Guard Band (Dải bảo vệ)**: Chọn `fc` rộng hơn băng thông tín hiệu tối thiểu $f_{d,\max}$ (hiện tại `600 Hz` vs `fc = 1000 Hz` đã cho dải bảo vệ dương khoảng `+200 Hz` phẳng và `+400 Hz` tới điểm `-6 dB`).
   - **AFC / PLL** ước lượng độ lệch từ pilot hoặc preamble để bù tần số trước FIR.
   - **LMS / NLMS** có thể hỗ trợ cân bằng kênh khi có tín hiệu tham chiếu thích hợp. Không mặc định thuật toán này tự khôi phục mọi dịch tần.

### 4.2. Thử nghiệm dịch tần trên PC rồi đối chiếu với bo

1. Mở [test_doppler_impact.m](THUC_HANH_MO_RONG/Matlab/test_doppler_impact.m). Dòng `fd` đặt 11 độ lệch từ −1.000 đến +500 Hz. Dùng lại cùng chuỗi nhiễu trắng từ bản ghi gốc bằng cách trừ tín hiệu sạch và tone 2.000 Hz ra khỏi `xIdeal`. Giữ nguyên hệ số V/đơn vị để tương thích firmware.
2. Mỗi lượt dịch cả hai sóng hữu ích và tone nhiễu theo cùng fd, cộng nhiễu, đổi về điện áp và đếm số mẫu ngoài dải trước khi kẹp 0–3,3 V. Lượng tử hóa về 0–4.095. Tại fd = 0, chương trình kiểm tra từng mã ADC trùng bản gốc.
3. Chạy mô phỏng trước.

```matlab
D = test_doppler_impact();
assert(height(D)==11 && all(D.Clipped==0))
D(ismember(D.Doppler_Hz,[-1000 -800 0 400 500]),:)
D(D.SNRout_MATLAB_dB<15,["Doppler_Hz","SNRout_MATLAB_dB"])
```

4. Đọc [CSV mô phỏng](THUC_HANH_MO_RONG/ket_qua_tham_khao/doppler/sim/doppler_impact_metrics.csv), [đồ thị SNR và tổn hao](THUC_HANH_MO_RONG/ket_qua_tham_khao/doppler/sim/07_tac_dong_doppler_SNR.png) và [phổ ba mốc](THUC_HANH_MO_RONG/ket_qua_tham_khao/doppler/sim/08_pho_tin_hieu_co_doppler.png). Bỏ 51 mẫu đầu khi tính công suất, giữ cả 8.000 mẫu cho RMSE. Tổn hao `SignalLoss_dB = −Gsig` nên giá trị dương biểu thị mất công suất. Có thể âm rất nhỏ nếu độ lợi hơi lớn hơn 1.

| fd (Hz) | Tần số cần chú ý | SNR đầu ra MATLAB (dB) | Cách đọc |
|---:|---|---:|---|
| −1.000 | Nhiễu còn 1.000 Hz | 10,56 | Đã lọt tới mép cắt |
| −800 | Nhiễu còn 1.200 Hz | 20,39 | Chưa xuống dưới 15 dB |
| 0 | Mốc gốc | 20,54 | Phải tái lập Chương 2 |
| +400 | Sóng 600 lên 1.000 Hz | 19,95 | Tổn hao hữu ích tổng khoảng 0,59 dB |
| +500 | Sóng 600 lên 1.100 Hz | 19,69 | Tổn hao hữu ích tổng khoảng 0,85 dB |

5. Nếu cần xác định mốc vượt ngưỡng 15 dB, thay đoạn −1.000 đến −800 trong `fd` bằng bước 10 Hz, giữ đủ các mốc 0, +400, −800 để vẽ phổ. Đổi tên thư mục kết quả cũ trước khi chạy lại. Mốc đầu tiên trong bảng thưa chỉ cho một khoảng, chưa xác định ngưỡng chính xác.
6. Sau khi bài chuẩn Mục 1 đạt và **đã khôi phục firmware chuẩn**, chạy trên bo. Kết quả HIL lưu riêng ở `extensions/doppler/hil`.

```matlab
Dhw = test_doppler_impact(port);
assert(all(isfinite(Dhw.RMSE_STM32_vs_MATLAB)))
assert(all(Dhw.RMSE_STM32_vs_MATLAB<1e-4) && all(Dhw.Clipped==0))
disp(max(Dhw.RMSE_STM32_vs_MATLAB))
```

`SNRout_STM32_dB` lấy công suất thành phần sạch do MATLAB lọc chia công suất phần dư giữa đầu ra bo và thành phần sạch này. Phần dư gồm nhiễu và cả sai số triển khai. Nếu chỉ một mốc lỗi, kiểm tra Clipped và việc khởi động lại sequence từ 0 ở mỗi lượt.

**Giới hạn diễn giải.** Đây là phép quét các tone thực sau dịch tần, giả định cùng độ lệch. Giữ nguyên dấu trong đối số sin. Tại −600 Hz, thành phần 600 Hz thành sin(0) nên biến mất ngay từ mô hình đầu vào. Cột tốc độ dùng vận tốc xuyên tâm có dấu ở 2,4 GHz. Không suy rộng kết quả này sang kênh I/Q đa đường hoặc fading. Để tách tác động của máy phát nhiễu độc lập, thử thêm bản sao giữ tone ở 2.000 Hz và chỉ dịch hai sóng hữu ích.

---

<a id="muc-5"></a>

## Mục 5 — Mở rộng 4: Lọc Tín hiệu Điều chế Số BPSK & Đo BER qua STM32

### 5.1. Lý thuyết bản chất (Gắn trực tiếp vào Truyền dẫn số)
Thay vì chỉ lọc sóng sin thử nghiệm, trong hệ thống Thông tin vô tuyến số, bộ lọc FIR nằm ngay trước **bộ lấy mẫu quyết định bit (Symbol Slicer)** của máy thu:
- Trước lọc, tone 2.000 Hz và AWGN có thể đẩy mẫu sang phía sai của ngưỡng 0.
- Sau lọc, bù 25 mẫu rồi đếm lỗi ở cùng tập bit. Mức cải thiện phụ thuộc công suất nhiễu, pha và cách quyết định bit.

```mermaid
flowchart LR
    B["Chuỗi 1.000 bit ngẫu nhiên"] --> M["Điều chế BPSK (±1)<br/>8 mẫu / bit (1000 bps)"]
    M --> CH["Kênh truyền:<br/>+ Nhiễu ACI 2000 Hz<br/>+ Nhiễu AWGN"]
    CH --> ADC["Lượng tử hóa ADC 12-bit<br/>(0..4095)"]
    ADC --> STM["Gửi qua COM4 -> STM32F411 FIR"]
    STM --> DET["Dịch bù trễ nhóm 25 mẫu<br/>-> Tích phân/lấy mẫu giữa bit -> So ngưỡng 0"]
    DET --> BER["So sánh BER_truoc_loc<br/>vs BER_sau_loc_STM32"]
```

### 5.2. Thực hành BPSK băng gốc và đếm lỗi bit

1. Mở [test_bpsk_ber_stm32.m](THUC_HANH_MO_RONG/Matlab/test_bpsk_ber_stm32.m). Dùng hạt giống 7, 1.000 bit, 8 mẫu/bit, tốc độ 1.000 bit/s. Ánh xạ bit 0 thành −1, bit 1 thành +1 rồi nhân A = 0,16 để chừa khoảng cho nhiễu trước ADC. Xung chữ nhật có điểm không đầu tiên ở 1.000 Hz và vẫn có búp phụ ngoài dải.
2. Quét Eb/N0 từ 0 đến 12 dB bước 2. Cộng tone 2.000 Hz biên độ 0,40 pha π/7 và nhiễu Gaussian thực. Với mô hình lấy mẫu này, năng lượng bit rời rạc là 8A². Độ lệch chuẩn AWGN bằng `A*sqrt(8/(2*10^(EbN0_dB/10)))`. Tone được cộng riêng, không tính vào N0. Dùng cùng chuỗi nhiễu chuẩn cho bảy mức để dễ so sánh.
3. Đưa tín hiệu qua cùng ADC và FIR như Mục 4. Với bit MATLAB thứ k, chọn mẫu thứ 5 trong nhóm 8 mẫu, tức `i = (k-1)*8 + 5`. So dấu đầu vào tại i và đầu ra tại i+25. Giá trị ≥ 0 cho bit 1. Chấm cùng các bit 5 đến 996, bỏ bốn bit mỗi đầu để tránh quá độ và thiếu đuôi. Mẫu sau lọc cuối dùng chỉ số 7.990 trong 8.000 phần tử.
4. Chạy thử trên PC và kiểm tra số bit thực sự đem chấm.

```matlab
B = test_bpsk_ber_stm32();
assert(height(B)==7 && all(B.BitsScored==992))
assert(all(B.Clipped==0))
B(:,["EbN0_dB","ErrRaw","ErrMATLAB","BERraw","BERmatlab"])
```

5. Mở [bảng BER](THUC_HANH_MO_RONG/ket_qua_tham_khao/bpsk/sim/bpsk_ber.csv) và [đồ thị bán log](THUC_HANH_MO_RONG/ket_qua_tham_khao/bpsk/sim/09_bpsk_ber.png). Ở 6 dB, lần chạy kiểm tra có 288 lỗi trước lọc và 8 lỗi sau lọc trên 992 bit. Tại 10 và 12 dB quan sát được 0 lỗi sau lọc. CSV ghi đúng 0, hình đặt điểm 0 ở 0,5/992 để nhìn được trên trục log. Không dùng giá trị hiển thị đó làm BER đo được.
6. Chạy HIL với firmware chuẩn. Kết quả ghi ở `extensions/bpsk/hil`.

```matlab
Bhw = test_bpsk_ber_stm32(port);
assert(all(isfinite(Bhw.RMSE)) && all(Bhw.RMSE<1e-4))
Bhw(:,["EbN0_dB","Clipped","ErrMATLAB","ErrSTM32","BERstm32","RMSE"])
```

7. Nếu lệch nhiều bit, kiểm tra chỉ số i+25, chiều vector, ánh xạ dấu và clipping. Nếu chỉ lệch vài bit dù RMSE đạt, xem các mẫu sát 0 vì làm tròn về 0 có thể đổi quyết định. Nếu muốn kiểm tra không nhiễu, tạo bản sao và đổi tên thư mục kết quả, đặt `tone=zeros(size(tx))` và `sigma=0`, kỳ vọng không lỗi ở vùng chấm.
8. Khi báo cáo, ghi cả số lỗi và mẫu số. Với nhiều hạt giống, cộng số lỗi rồi chia tổng số bit chấm. Đây là phép so sánh lấy một mẫu mỗi bit với tone cố định. Không dùng để kết luận FIR luôn tốt hơn bộ thu lọc phối hợp. Một bộ tích phân đủ 8 mẫu lý tưởng có thể tự triệt hai chu kỳ tone 2.000 Hz.

---

<a id="muc-6"></a>

## Mục 6 — Mở rộng 5 (Tùy chọn phần cứng): Lọc Analog Thật Thời gian thực (`ADC1 + TIM3 + DMA`)

Thử khi muốn chuyển từ phát lại mẫu sang lấy mẫu analog thật. Quy trình tối thiểu dùng ADC và DMA, thu xong mới truyền. Đầu ra PWM qua RC là bước tùy chọn sau khi đã kiểm tra kết quả số.

### 6.1. Kiểm tra đường tín hiệu trước khi nối PA0

Phần này là **kế hoạch thử phần cứng**, chưa đo trên bo. Xem [datasheet STM32F411CE](https://www.st.com/resource/en/datasheet/stm32f411ce.pdf) về dải ADC và [RM0383](https://www.st.com/resource/en/reference_manual/rm0383-stm32f411xce-advanced-armbased-32bit-mcus-stmicroelectronics.pdf) về TIM3, ADC và DMA. Chỉ dùng nguồn tín hiệu thấp áp kiểm soát được. Mạch phân cực không tự giới hạn quá áp.

1. Chuẩn bị máy phát sin, máy hiện sóng, hai điện trở 10 kΩ và tụ ghép không phân cực 10 µF. Giữ cách cấp nguồn ở Mục 1. Không nối trực tiếp tín hiệu có bán kỳ âm vào PA0.
2. Khi ngắt nguồn, lắp `3V3 — 10 kΩ — nút đo — 10 kΩ — GND`. Để nút đo rời PA0. Cấp nguồn và đo điện áp tĩnh, kỳ vọng gần một nửa 3V3. Xác minh thiết bị phát và đo có thể chung GND với bo.
3. Chọn **một** cách. Nếu máy phát tạo được offset DC, thử sin 250 Hz, 0,4 Vpp, offset 1,65 V ở tải trở kháng cao và đo trực tiếp đầu ra máy phát, bỏ mạng ghép. Nếu nguồn chỉ có AC, nối qua tụ vào nút phân cực ở bước 2. Kiểm tra điện áp thực ở nút sau tụ, đợi hết quá độ. Thiết lập tải 50 Ω và Hi-Z có thể cho biên độ khác nhau.
4. Xác nhận bằng hiện sóng mức thấp nhất và cao nhất nằm trong dải 0 đến VREF+ thực của ADC, có khoảng dự phòng, kể cả khi bật/tắt tín hiệu. Với 3,3 V danh định và 0,4 Vpp quanh 1,65 V, kỳ vọng 1,45–1,85 V. Nếu vượt dải hoặc không kiểm tra được biên độ, chưa nối chân. Tắt tín hiệu, ngắt nguồn để đấu PA0 rồi cấp nguồn bo trước khi bật tín hiệu. Với nguồn ngoài băng cần tính thêm lọc chống chồng phổ trước ADC.

### 6.2. Tạo dự án thử riêng bằng CubeMX

1. Dùng **New Project → MCU Selector → STM32F411CEUx** và lưu ở đường dẫn ASCII riêng, ví dụ `C:\Temp\TTVT_adc`. Bản USB hiện có chưa bật HAL ADC/TIM và thiếu driver tương ứng. Để CubeMX sinh driver theo cấu hình, tránh chép đè `stm32/stm32cubemx/TTVT`.
2. **RCC và Clock Configuration.** Chọn HSE Crystal 25 MHz, PLLM 25, PLLN 192, PLLP 2, PLLQ 4. Đặt AHB /1, APB1 /2, APB2 /1. Kiểm tra SYSCLK = 96 MHz, PCLK1 = 48 MHz, TIM3 clock = 96 MHz với cấu hình timer mặc định. Nếu GUI báo khác, tính lại trước khi dùng các giá trị bên dưới.
3. **TIM3.** Internal Clock, Prescaler = 119, Counter Period = 99, Master Output Trigger = Update Event. Tần số bằng 96.000.000 / ((119+1) × (99+1)) = 8.000 Hz. Không cần ngắt CPU từng lần timer tràn.
4. **ADC1.** PA0 = IN0, 12-bit, Right alignment, 1 conversion, rank 1 channel 0, Scan và Continuous Conversion tắt. Chọn PCLK2/4 = 24 MHz, sampling time 84 cycles làm điểm khởi đầu. External trigger = Timer 3 Trigger Out, cạnh lên, DMA Continuous Requests bật. Một lần chuyển đổi mỗi xung timer.
5. **DMA Settings.** ADC1 → DMA2 Stream0 Channel0, Peripheral to Memory, Circular, Peripheral Increment tắt, Memory Increment bật, hai độ rộng Half Word. Bật DMA2 Stream0 global interrupt trong NVIC. Kiểm tra hàm IRQ do CubeMX sinh có gọi `HAL_DMA_IRQHandler` cho đúng DMA ADC.
6. **USART1.** Nếu chỉ có CP2102, chọn Asynchronous, PA9/PA10, 115200, 8N1 để đọc dữ liệu sau khi dừng thu.
7. **Sinh code.** Chọn STM32CubeIDE, Generate Code. Chép `fir_coefficients.h` vào Core/Inc của bản mới. Từ [main_uart.c](KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c#L85) chỉ lấy định nghĩa hàm `FIR_ProcessSample`. Không đưa thêm main, handler hay hàm cấu hình clock cũ vào dự án đã sinh.

### 6.3. Thu một bản ghi 512 mẫu và phát hiện bỏ lỡ khối

**Bước A.** Trong main.c, thêm `#include "fir_coefficients.h"` ở USER CODE Includes. Khai báo các biến sau trong USER CODE PV.

```c
static float firHistory[FIR_NUM_TAPS];
static uint32_t firWriteIndex;
static volatile uint16_t adcBuf[128];
static volatile uint32_t produced, consumed, missed, adcErrors;
static uint16_t captureX[512];
static float captureY[512];
static uint32_t captured;
```

**Bước B.** Khai báo `static float FIR_ProcessSample(uint16_t adcCode);` trong USER CODE PFP. Đặt định nghĩa hàm FIR đã chép và các callback sau trong USER CODE 4. Tránh xử lý UART trong ngắt.

```c
void HAL_ADC_ConvHalfCpltCallback(ADC_HandleTypeDef *h) {
    if (h->Instance == ADC1) ++produced;
}
void HAL_ADC_ConvCpltCallback(ADC_HandleTypeDef *h) {
    if (h->Instance == ADC1) ++produced;
}
void HAL_ADC_ErrorCallback(ADC_HandleTypeDef *h) {
    if (h->Instance == ADC1) ++adcErrors;
}
```

**Bước C.** Kiểm tra `MX_DMA_Init()` chạy trước `MX_ADC1_Init()`. Sau khi khởi tạo xong DMA, ADC, USART và TIM3, thêm vào USER CODE 2. Khởi động DMA trước timer.

```c
if (HAL_ADC_Start_DMA(&hadc1, (uint32_t *)adcBuf, 128U) != HAL_OK) Error_Handler();
if (HAL_TIM_Base_Start(&htim3) != HAL_OK) Error_Handler();
```

**Bước D.** Trong thân `while (1)` đặt đoạn dưới. Nếu DMA đã quay sang nửa tiếp theo trước khi CPU xong việc, đánh dấu lỗi và dừng. Không sử dụng bản ghi có lỗi.

```c
uint32_t ready = produced;
if (adcErrors) break;
if (ready == consumed) continue;
if (ready - consumed != 1U) { ++missed; break; }
uint32_t offset = (consumed & 1U) * 64U;
for (uint32_t i = 0; i < 64U; ++i) {
    uint16_t code = adcBuf[offset+i];
    float value = FIR_ProcessSample(code);
    if (captured < 512U) {
        captureX[captured] = code;
        captureY[captured] = value;
        ++captured;
    }
}
if (produced != ready) { ++missed; break; }
consumed = ready;
if (captured == 512U) break;
```

**Bước E.** Sau dấu đóng vòng while, vẫn trong main và trước USER CODE END 3, dừng nguồn kích rồi dừng DMA. PC gửi G sau khi mở cổng để yêu cầu bản ghi. Đây là giao thức thử riêng, không chạy script FIR1/OUT1 với bản này.

```c
HAL_TIM_Base_Stop(&htim3);
HAL_ADC_Stop_DMA(&hadc1);
while (1) {
    uint8_t cmd;
    if (HAL_UART_Receive(&huart1,&cmd,1,HAL_MAX_DELAY)==HAL_OK && cmd=='G') {
        uint32_t status[4] = {captured,consumed,missed,adcErrors};
        HAL_UART_Transmit(&huart1,(uint8_t *)status,sizeof(status),1000U);
        if (captured==512U && consumed==8U && !missed && !adcErrors) {
            HAL_UART_Transmit(&huart1,(uint8_t *)captureX,sizeof(captureX),1000U);
            HAL_UART_Transmit(&huart1,(uint8_t *)captureY,sizeof(captureY),1000U);
        }
    }
}
```

### 6.4. Kiểm tra và lấy dữ liệu ra

1. Build với Cortex-M4, FPU fpv4-sp-d16, hard ABI, đường dẫn ASCII và `-fno-use-linker-plugin` khi link. Bật xuất BIN trong MCU Post build outputs. Nạp bản thử theo bước 4 Mục 3.2, đổi `$image` thành đường dẫn BIN mới, xác nhận dung lượng và chỉ xóa các sector dành cho ứng dụng. Cấu hình tín hiệu ổn định trước khi reset để ghi từ đầu.
2. Sau khi bo đã lấy xong, chạy khối MATLAB dưới với cổng `port` đã chọn. PC đọc 16 byte trạng thái rồi 1.024 byte ADC và 2.048 byte float32. Nếu timeout hãy đóng cổng bằng `clear p` trước khi thử lại.

```matlab
S = load("simulation_output/simulation_results.mat");
p = serialport(port,115200,"Timeout",5);
pause(1); flush(p); write(p,uint8('G'),"uint8")
st = read(p,4,"uint32");
if ~isequal(double(st(:))',[512 8 0 0])
    disp(st); clear p; error("Kiem tra trang thai ADC va DMA")
end
a = double(read(p,512,"uint16")); y = double(read(p,512,"single")); clear p
assert(numel(a)==512 && numel(y)==512)
x = (a(:)*3.3/4095-1.65)/0.777941577874;
ref = filter(S.b,1,x);
disp([min(a(:)) max(a(:)) sqrt(mean((y(:)-ref).^2))])
plot((0:511)/8,[x ref y(:)]); xlabel('ms'); legend('ADC','MATLAB','STM32')
save('simulation_output/adc_capture_01.mat','a','x','y','ref','st')
```

3. Trạng thái kỳ vọng là `captured = 512`, `consumed = 8`, `missed = 0` và `adcErrors = 0`. Nếu không nhận gì, kiểm tra USART và việc produced có đứng ở 0 do thiếu TRGO, DMA hoặc NVIC không. Nếu có lỗi ADC, xem `hadc1.ErrorCode` bằng debugger. Nếu missed tăng, kiểm tra tải và breakpoint.
4. Chạy từng tone 250, 600 và 2.000 Hz, reset mỗi lượt, đổi tên file lưu để không ghi đè. Mức tĩnh gần 1,65 V cho ADC xấp xỉ 2.048. Sin 250 Hz phải có khoảng 32 mẫu/chu kỳ. So trực tiếp y với ref cùng chỉ số. Khi đo suy hao, bỏ quá độ đầu, trừ trung bình và dùng cùng khoảng cho cả hai tín hiệu. Nhiễu phần cứng có thể giới hạn mức suy hao quan sát được.
5. Để thử chạy lâu, thay điều kiện dừng 512 mẫu ở bước D bằng `if (consumed >= 7500U) break;`, tương ứng khoảng 60 s. Mảng vẫn giữ 512 mẫu đầu. Đổi điều kiện gửi và kiểm tra MATLAB từ 8 sang 7.500 khối. Theo dõi thời gian lớn nhất mỗi khối dưới 8 ms, kiểm tra nhịp callback bằng GPIO/hiện sóng và kiểm tra lỗi ADC/DMA. Cần lưu ý cờ ngắt DMA có thể gộp sự kiện nếu ngắt bị chặn lâu. Đo 512 mẫu chưa đủ chứng minh chạy liên tục.
6. **Giới hạn truyền.** Một khung OUT1 263 byte ở 8N2 mất khoảng 25,1 ms, trong khi 64 mẫu mới tới mỗi 8 ms. Không gửi chặn OUT1 trong ngắt hoặc kỳ vọng MATLAB cũ tự đọc luồng ADC. Muốn xem liên tục phải thiết kế lại tốc độ và giao thức hoặc giảm dữ liệu. Sau thử nghiệm, khôi phục BIN chuẩn và kiểm tra lại Mục 1.

## Phiếu đối chiếu trước khi đưa vào báo cáo

| Hạng mục | Đã xác minh trên máy tính | Đã đo trên bo (`THUC_HANH_MO_RONG/Matlab/simulation_output/extensions/`) |
|---|---|---|
| So sánh thiết kế *(giữ — Phương án 1)* | 7 dòng CSV và 3 hình MATLAB | Không bắt buộc |
| Monte Carlo *(giữ — Phương án 1)* | 300 lượt sim (`monte_carlo/sim.csv`) | **Đã đo:** 15 lượt HIL (`monte_carlo/hil.csv`, đạt RMSE < 10⁻⁴) |
| Đo chu kỳ DWT *(giữ — Phương án 1)* | Biên dịch hard và soft | **Đã đo:** 125 khối mỗi bản (`bench/summary.csv`: hard `9,74 µs/mẫu`, soft `59,55 µs/mẫu`, nhanh gấp `6,12×`) |
| Dịch tần Doppler *(không đưa vào báo cáo chính)* | 11 mốc sim, 2 hình và CSV | **Đã đo:** 11 lượt HIL (`doppler/hil/`) |
| BPSK *(không đưa vào báo cáo chính)* | 7 mức Eb/N0, 1 hình và CSV | **Đã đo:** 7 lượt HIL (`bpsk/hil/`) |
| ADC thực (`ADC1 + TIM3 + DMA`) | Quy trình cấu hình và mã tham khảo | **Chưa đo trên bo** (để ở mục Hướng phát triển) |

Ghi lại ngày đo, phiên bản firmware, cấu hình clock, nguồn tín hiệu và đường dẫn kết quả. Không thay kết quả phần cứng chưa đo bằng số dự báo từ mô phỏng.
