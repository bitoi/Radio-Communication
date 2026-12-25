# Cẩm nang Toàn tập: Bản chất & Thực hành Thiết kế Bộ lọc số FIR trên STM32F411 + MATLAB

Tài liệu này thay thế và hợp nhất toàn bộ các hướng dẫn rời rạc trước đây (đã được lưu gọn vào `archive/`), giúp bạn hiểu **tận gốc bản chất vấn đề** — từ trực giác toán học, sơ đồ điện 2 bo mạch, dòng code C trên chip, truy vết từng con số thực tế, cho tới **quy trình thực hành từng bước trên MATLAB & STM32**.

---

## Mục lục
1. [Chương 1 — Bức tranh toàn cảnh: Project này thực sự đang làm gì?](#chương-1--bức-tranh-toàn-cảnh-project-này-thực-sự-đang-làm-gì)
2. [Chương 2 — Bản chất Bộ lọc số FIR: Từ Trực giác đến Công thức](#chương-2--bản-chất-bộ-lọc-số-fir-từ-trực-giác-đến-công-thức)
3. [Chương 3 — Bản chất Phần cứng STM32F411 & Cầu nối 2 bo (ESP32 CP2102 ↔ STM32)](#chương-3--bản-chất-phần-cứng-stm32f411--cầu-nối-2-bo-esp32-cp2102--stm32)
4. [Chương 4 — Bản chất Code Firmware C (`main_uart.c`) & Năng lực Thời gian thực](#chương-4--bản-chất-code-firmware-c-main_uartc--năng-lực-thời-gian-thực)
5. [Chương 5 — Truy vết Dòng đời Mẫu tín hiệu bằng SỐ THẬT](#chương-5--truy-vết-dòng-đời-mẫu-tín-hiệu-bằng-số-thật)
6. [Chương 6 — Bản đồ Project & Hướng dẫn Thực hành Từng bước trên MATLAB](#chương-6--bản-đồ-project--hướng-dẫn-thực-hành-từng-bước-trên-matlab)
7. [Chương 7 — Bộ 12 Câu hỏi Vấn đáp / Bảo vệ Đồ án (Q&A)](#chương-7--bộ-12-câu-hỏi-vấn-đáp--bảo-vệ-đồ-án-qa)

---

## Chương 1 — Bức tranh toàn cảnh: Project này thực sự đang làm gì?

### 1.1. Bài toán thực tế cần giải quyết
Hãy tưởng tượng bạn đang thu một tín hiệu hữu ích ở dải tần thấp (ví dụ tiếng nói hoặc tín hiệu băng gốc trong *Thông tin vô tuyến* gồm 2 thành phần **250 Hz** và **600 Hz**). Trên đường truyền vô tuyến, tín hiệu này bị lẫn 2 loại nhiễu:
- **Nhiễu tần số cao dạng sin (Tone nhiễu)**: một sóng giao thoa **2000 Hz** rất mạnh làm méo hẳn dạng sóng.
- **Nhiễu trắng (White Noise)**: tiếng rào rào ngẫu nhiên rải đều khắp mọi tần số.

Nhiệm vụ của đề tài **"Digital filter design in STM32 platform"** là:
1. **Thiết kế** một bộ lọc thông thấp trên **MATLAB** cho phép tần số $\le 1000\text{ Hz}$ đi qua (giữ `250 Hz` và `600 Hz`) và chặn đứng tần số cao (triệt tiêu nhiễu `2000 Hz`).
2. **Đưa bộ lọc đó lên vi điều khiển thật STM32F411CEU6** (nhân ARM Cortex-M4 có bộ xử lý dấu phẩy động phần cứng FPU) để chính con chip thực thi phép lọc, rồi kiểm chứng xem **STM32 lọc có chính xác giống hệt MATLAB hay không**.

> [!TIP]
> **Tại sao dùng lọc số (DSP) trên STM32 thay vì hàn mạch lọc tụ – trở (RC / Op-amp)?**
> Mạch lọc tương tự (Analog) bị phụ thuộc sai số linh kiện (tụ, trở lệch 5–10% theo nhiệt độ), muốn đổi tần số cắt phải tháo linh kiện hàn lại, và gần như không thể làm pha tuyến tính hoàn hảo. Với lọc số FIR trên STM32, toàn bộ đặc tính bộ lọc chỉ là **một mảng 51 con số (`fir_coefficients`)** lưu trong Flash: chính xác tuyệt đối, miễn nhiễm nhiệt độ, và muốn đổi bộ lọc chỉ việc thay mảng số.

### 1.2. Bản chất mô hình HIL (Hardware-in-the-Loop) của project
Nếu bạn thắc mắc: *"Tại sao mình không nối micro hay máy phát sóng vào chân ADC của STM32, mà lại để MATLAB gửi số xuống STM32 rồi STM32 gửi ngược lại MATLAB?"* — câu trả lời nằm ở **kiểm thử vòng kín phần cứng (HIL)**:

- **Ví dụ dễ hiểu**: Giống như thử nghiệm hộp điều khiển (ECU) của ô tô trong phòng thí nghiệm — thay vì phải lái xe thật ra đường cao tốc, máy tính giả lập tín hiệu cảm biến gửi vào hộp ECU thật, đọc phản hồi từ ECU rồi so sánh với mô hình lý thuyết.
- **Lợi ích cực lớn của HIL trong đề tài này**:
  - Khi tạo tín hiệu trong MATLAB, ta **biết chính xác 100% tín hiệu sạch `desired` trước khi bị trộn nhiễu** $\rightarrow$ tính được chính xác **SNR trước lọc (`4.54 dB`)**, **SNR sau lọc (`20.54 dB`)** và **sai số RMS giữa phần cứng STM32 với công thức lý thuyết (`2.880e-05`)**. Nếu dùng máy phát sóng ngoài, bạn không có sẵn tín hiệu sạch tham chiếu đồng bộ từng mẫu để đo sai số chính xác tới $10^{-5}$ như vậy.
  - Phép tính bên trong STM32 vẫn là **tính toán thật 100% bằng phần cứng Cortex-M4F** trên đúng mã số ADC 12-bit (`0..4095`), qua truyền thông vật lý thật (`UART 115200 bps`).

### 1.3. Kiến trúc tổng thể duy nhất đang chạy hiện nay

```mermaid
flowchart LR
    M1["MATLAB: Thongtinvotuyen.m<br/>(Thiết kế FIR 51 taps,<br/>tạo 8.000 mẫu adcCode)"] -->|"Xuất simulation_results.mat<br/>(chạy kiểm thử HIL)"| M2["MATLAB: run_stm32_fir_usb.m<br/>(Đóng gói 125 khung 'FIR1')"]
    M1 -.->|"Xuất fir_coefficients.h<br/>(biên dịch & nạp Flash 1 lần)"| STM
    M2 -->|"USB COM4<br/>(115200 bps)"| CP["ESP32 DevKit (EN nối GND -> TẮT)<br/>Chỉ dùng IC cầu CP2102<br/>USB <-> UART 3.3V"]
    CP -->|"Dây 5: RX0 -> PA10<br/>(USART1_RX)"| STM["STM32F411CEU6 (HSE 25 MHz -> 96 MHz)<br/>Firmware TTVT_UART (FPU cứng)<br/>Tính tích chập FIR 51 taps + nháy PC13"]
    STM -->|"Dây 4: PA9 -> TX0<br/>(USART1_TX khung 'OUT1')"| CP
    CP -->|"USB COM4<br/>(int32 x 10000)"| M2
    M2 --> OUT["Kết quả kiểm chứng:<br/>stm32_usb_results.csv<br/>RMSE = 2.880e-05"]
```

#### Bản chất 2 pha vận hành & Ví dụ "đi thi" để hiểu ngay 5 khối
Hệ thống thực chất vận hành theo **2 pha tách biệt**:
1. **Pha thiết kế & nạp tĩnh (Offline — chỉ làm 1 lần khi đổi bộ lọc)**: MATLAB tạo 51 hệ số lọc trong `fir_coefficients.h` $\rightarrow$ biên dịch cùng `main_uart.c` thành `TTVT_UART.bin` $\rightarrow$ nạp cố định vào bộ nhớ Flash của STM32.
2. **Pha kiểm thử vòng kín HIL (Runtime — mỗi lần bấm Run)**: MATLAB (`run_stm32_fir_usb.m`) đẩy 8.000 mẫu đầu vào qua cầu USB–UART xuống STM32, STM32 tính FIR thật bằng phần cứng rồi trả về để MATLAB đối chiếu.

Để dễ hình dung, bạn có thể ánh xạ cả 5 khối vào đúng **một kỳ thi**:
- **Khối 1 (`Thongtinvotuyen.m`)** = **Thầy giáo ra đề thi + viết sẵn đáp án mẫu** *(chạy thuần trên PC, chưa cần cắm STM32)*.
- **Khối 2 (`run_stm32_fir_usb.m`)** = **Giám thị** cầm đề đưa cho STM32 làm, thu bài về rồi chấm điểm *(lúc này mới cắm cáp USB vào bo mạch)*.
- **Khối 3 (`ESP32 DevKit / CP2102`)** = **Người phiên dịch kiêm đưa thư** đứng giữa Máy tính và STM32.
- **Khối 4 (`STM32F411CEU6`)** = **Thí sinh thật ngồi trong phòng thi** tự tính toán bài lọc bằng phần cứng.
- **Khối 5 (`OUT`)** = **Bảng điểm tổng kết** chứng minh thí sinh làm bài đúng.

#### Giải thích trực quan từng khối (Khối 1 $\rightarrow$ Khối 5)

**Khối 1 (`M1`): `Thongtinvotuyen.m` — Thầy giáo ra đề + đáp án chuẩn**
Khi bấm **Run** [Thongtinvotuyen.m](TTVT/Matlab/Thongtinvotuyen.m), script làm đúng 4 việc (hoàn toàn trên máy tính):
1. **Tự chế ra tín hiệu bị nhiễu (tạo "Đề thi")**: tạo 1 giây tín hiệu gồm **8.000 điểm** (`fs = 8000 Hz`), gồm sóng sạch `250 Hz + 600 Hz` trộn thêm nhiễu `2000 Hz` và nhiễu trắng.
2. **Đổi 8.000 điểm sóng thành mã số ADC (`0..4095`)**: vì ADC 12-bit trên STM32 không đọc số thực âm/dương mà chỉ đọc số nguyên `0..4095`, MATLAB dịch tín hiệu lên quanh `1.65 V` rồi lượng tử hóa thành mảng số nguyên `adcCode` (ví dụ mẫu đầu là `2128`, mẫu thứ 100 là `2617`...).
3. **Thiết kế bộ lọc & tự giải mẫu (tạo "Công thức" + "Đáp án chuẩn")**: gọi `fir1(...)` tính ra **51 hệ số lọc `b`**; áp 51 số đó lên tín hiệu bẩn để lọc ra **8.000 số kết quả sạch `y`** (golden reference) và vẽ 5 biểu đồ (`01` đến `05`).
4. **Lưu ra ổ cứng 2 file để bàn giao**:
   - `fir_coefficients.h`: chứa 51 hệ số `float` + các hằng số quy đổi ADC dưới dạng code C $\rightarrow$ dùng để biên dịch và nạp vào Flash của STM32.
   - `simulation_results.mat`: chứa `adcCode`, `xAdc`, `y`, `t`, `fs` $\rightarrow$ cất sẵn để Khối 2 nạp vào dùng.

**Khối 2 (`M2`): `run_stm32_fir_usb.m` — Giám thị điều phối & chấm điểm**
Khối 2 **không thiết kế bộ lọc, không tạo sóng, cũng không tự tính lọc**. Khi bấm **Run** [run_stm32_fir_usb.m](TTVT/Matlab/run_stm32_fir_usb.m), nó làm đúng 4 việc:
1. **Mở hộp `simulation_results.mat`** của Khối 1 để lấy 8.000 số đề bài (`adcCode`) và 8.000 số đáp án chuẩn (`y`).
2. **Mở cổng giao tiếp (`COMx`, `115200 bps`)** nối xuống bo mạch.
3. **Cắt 8.000 mẫu thành 125 lượt hỏi–đáp đồng bộ (`64 mẫu/gói`)**: gửi từng phong bì **`'FIR1'`** dài `135 byte` rồi **dừng chờ** nhận đủ phong bì **`'OUT1'`** dài `263 byte` mới gửi gói kế tiếp. Cơ chế khóa bước này đảm bảo STM32 không bao giờ bị tràn bộ đệm UART dù không cần DMA hay bắt tay phần cứng RTS/CTS.
4. **Chấm điểm & xuất kết quả**: chia lại kết quả nguyên cho `10000.0` để thu `ySTM32`, đối chiếu từng mẫu với `yMATLAB`, tính **`RMSE = 2.880e-05`**, lưu `stm32_usb_results.csv` và vẽ biểu đồ chồng sóng.

**Khối 3 (`CP`): Bo ESP32 DevKit / IC `CP2102` — Phiên dịch & đưa thư**
Không chạy bất kỳ dòng code nào trên chip ESP32; khối này làm 3 việc vật lý:
1. **Khóa ngủ chip ESP32 (`EN <-> GND`)**: giữ chân Reset ở mức `0 V` để chip ESP32 tắt hẳn (chân `TX0/RX0` thả nổi High-Z), không phát log khởi động làm nhiễu đường dây.
2. **Dịch 2 chiều USB $\leftrightarrow$ UART `3.3 V`** qua IC `CP2102`:
   - Chiều xuống (PC $\rightarrow$ STM32): `COM4` $\rightarrow$ `CP2102 TXD` $\rightarrow$ lỗ `RX0` $\rightarrow$ **Dây 5** $\rightarrow$ `PA10` (`USART1_RX`).
   - Chiều lên (STM32 $\rightarrow$ PC): `PA9` (`USART1_TX`) $\rightarrow$ **Dây 4** $\rightarrow$ lỗ `TX0` $\rightarrow$ `CP2102 RXD` $\rightarrow$ `COM4`.
3. **Cấp nguồn cho STM32**: ngoài 2 dây dữ liệu, dây `VIN <-> 5V` đưa nguồn `5 V` từ cổng Micro-USB sang nuôi STM32 và dây `GND <-> GND` tạo mốc điện áp `0 V` chung.

**Khối 4 (`STM`): `STM32F411CEU6` (`TTVT_UART`) — Thí sinh làm bài thật**
Chạy code trong [main_uart.c](KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c) (đã nạp sẵn 51 hệ số từ `fir_coefficients.h`). Mỗi khi nhận đủ 1 gói `'FIR1'`, chip thực hiện 5 bước:
1. **Giữ nhịp chuẩn (`HSE 25 MHz -> 96 MHz`)**: PLL `PLLM=25, PLLN=192, PLLP=2` nuôi `USART1` với `BRR = 833` (`115,246 bps`, sai số chỉ `+0.04%`) + phát 2 stop bit (`8N2`), triệt tiêu hoàn toàn lỗi trôi nhịp bit 7 của `HSI`.
2. **Bóc gói & reset trạng thái khi `seq == 0`**: kiểm tra chữ ký `'FIR1'`, `count` (`1..64`); nếu là gói đầu tiên `seq == 0` thì xóa sạch bộ đệm vòng `firHistory[51]` về `0` để khớp trạng thái ban đầu với MATLAB.
3. **Đổi ngược `adcCode -> V -> x[n]`**: khử offset `1.65 V` và chia `0.777941577874` để đưa về biên độ gốc quanh `0`.
4. **Tính tích chập FIR 51 taps trên FPU cứng (`fpv4-sp-d16`)**: cập nhật `firHistory[51]` và tính $\sum_{k=0}^{50} h[k]\,x[n-k]$ bằng số thực `float32` phần cứng (đo thực tế bằng `DWT->CYCCNT` đạt trung vị **`9,74 µs/mẫu`** — `934,6` chu kỳ/mẫu, tải đỉnh **`7,79%`** ngân sách `125 µs` cho toàn bộ bước quy đổi ADC + FIR + làm tròn + đóng gói).
5. **Đóng gói `'OUT1'` + nháy LED `PC13`**: nhân kết quả với `10000`, làm tròn thành `int32` Little-Endian (gói `263 byte`), đảo trạng thái đèn xanh `PC13` để báo trực quan chip đang xử lý, rồi đẩy ra chân `PA9`.

**Khối 5 (`OUT`): Bảng điểm & Bằng chứng kiểm chứng**
1. **File [stm32_usb_results.csv](KET_QUA_THUC_NGHIEM_MOI/stm32_usb_results.csv)**: 8.000 dòng × 6 cột (`Sample`, `ADC_Code`, `Input_xAdc`, `STM32_Output`, `MATLAB_Output`, `Difference`) đặt cạnh nhau để đối chiếu từng mẫu một.
2. **Biểu đồ đối chiếu `06_doi_chieu_MATLAB_STM32.png`**: đường sóng STM32 trùng khít lên đường MATLAB.
3. **Chỉ số chốt hạ `RMSE = 2.880e-05`**: khớp sát sàn sai số làm tròn lý thuyết khi scale `×10000` ($\frac{0.0001}{\sqrt{12}} \approx 2.887 \times 10^{-5}$), khẳng định thuật toán trên chip đúng tuyệt đối.

#### Bảng phân biệt nhanh Khối 1 vs Khối 2

| Câu hỏi | Khối 1 (`Thongtinvotuyen.m`) | Khối 2 (`run_stm32_fir_usb.m`) |
| :--- | :--- | :--- |
| **Vai trò chính** | Thiết kế bộ lọc + tạo tín hiệu mẫu + tính đáp án chuẩn | Gửi tín hiệu thật xuống STM32, nhận kết quả về đối chiếu |
| **Cần cắm STM32?** | **Không** (chạy thuần mô phỏng trên PC) | **Bắt buộc** (phải cắm cáp qua cổng `COMx`) |
| **Đầu vào** | Tham số bạn chọn (`fs=8000`, `fc=1000`, bậc `50`) | `simulation_results.mat` + dữ liệu trả về từ STM32 |
| **Đầu ra** | `fir_coefficients.h` (cho STM32) + `simulation_results.mat` (cho Khối 2) + 5 hình mô phỏng | `stm32_usb_results.csv` + hình đối chiếu MATLAB vs STM32 + chỉ số `RMSE` |

#### Bảng tổng kết trọn bộ 5 khối

| Khối | Tên trong sơ đồ | Ví dụ đi thi | Việc cốt lõi nhất |
| :--- | :--- | :--- | :--- |
| **Khối 1** | `Thongtinvotuyen.m` | **Thầy giáo ra đề** | Thiết kế 51 hệ số lọc, tạo 8.000 mẫu nhiễu (`adcCode`) và tính đáp án mẫu (`y`). |
| **Khối 2** | `run_stm32_fir_usb.m` | **Giám thị** | Chia 8.000 mẫu thành 125 gói `'FIR1'` gửi xuống, nhận 125 gói `'OUT1'` rồi chấm điểm. |
| **Khối 3** | `ESP32 / CP2102` | **Phiên dịch & Đưa thư** | Tắt chip ESP32 (`EN-GND`), dùng IC `CP2102` đổi USB $\leftrightarrow$ UART 3.3V và cấp nguồn 5V. |
| **Khối 4** | `STM32F411CEU6` | **Thí sinh làm bài** | Nhận `'FIR1'`, tự tính tích chập FIR 51 taps bằng FPU cứng, nháy `PC13`, trả `'OUT1'`. |
| **Khối 5** | `OUT` (`csv` + `RMSE`) | **Bảng điểm tổng kết** | Lưu bảng 8.000 mẫu đối chiếu, vẽ đồ thị trùng khít và xác nhận `RMSE = 2.880e-05`. |

#### Góc nhìn định lượng về lưu lượng & thời gian chạy (~6 giây)

| Thông số | Cách tính | Giá trị |
| :--- | :--- | :--- |
| Lưu lượng chiều đi (`FIR1`) | $125\text{ gói} \times 135\text{ byte}$ | `16.875 byte` |
| Lưu lượng chiều về (`OUT1`) | $125\text{ gói} \times 263\text{ byte}$ | `32.875 byte` |
| Tổng lưu lượng 2 chiều | `16.875 + 32.875` | **`49.750 byte` (~48,6 KB)** |
| Thời gian truyền UART thuần | ~10–11 bit/byte ở `115200 bps` | **~4,5 – 4,7 giây** |
| Thời gian tính FIR trên STM32 | $8000\text{ mẫu} \times 9.74\text{ }\mu\text{s}$ (đo DWT thật) | **~0,078 giây** (~1,3% tổng thời gian) |
| Độ trễ hỏi–đáp USB–COM | Windows/MATLAB qua 125 lượt gửi–chờ | **~1,3 – 1,5 giây** |

$\rightarrow$ Điểm nghẽn thời gian nằm hoàn toàn ở **đường truyền UART `115200 bps` và độ trễ hỏi–đáp USB–COM**, còn STM32 tính FIR nhanh gấp hơn 100 lần tốc độ truyền.

> [!NOTE]
> **Hai điểm tinh tế cần lưu ý khi bảo vệ đồ án:**
> 1. **Đường đi của `fir_coefficients.h`**: File này **không** được `run_stm32_fir_usb.m` (`M2`) đọc; nó được `#include` trực tiếp trong `main_uart.c` và nạp tĩnh vào khối **`STM`** lúc biên dịch firmware. (`M2` chỉ đọc `simulation_results.mat`).
> 2. **Tên file vẫn giữ chữ `usb`**: `run_stm32_fir_usb.m` và `stm32_usb_results.csv` giữ nguyên tên từ phiên bản USB CDC ban đầu, còn ở kiến trúc hiện tại phía STM32 giao tiếp bằng **UART vật lý (`USART1`)** đi qua cầu `CP2102`.

---

## Chương 2 — Bản chất Bộ lọc số FIR: Từ Trực giác đến Công thức

### 2.1. Trực giác trước: Bộ lọc FIR thực chất chỉ là "Trung bình trượt có trọng số"
Hãy quên tích phân hay biến đổi Z đi một phút. Hãy hình dung:
- Bạn đang nhìn một dãy **51 khung ảnh liên tiếp** qua một ô cửa sổ trượt từ quá khứ tới hiện tại: $x[n], x[n-1], \dots, x[n-50]$.
- Mỗi ô bạn nhân với một trọng số $h[k]$ rồi cộng lại:

$$y[n] = \sum_{k=0}^{50} h[k] \cdot x[n - k] = h[0]\,x[n] + h[1]\,x[n-1] + \dots + h[50]\,x[n-50]$$

**Tại sao chỉ nhân và cộng như vậy lại giữ được sóng `250 Hz` / `600 Hz` mà xóa sạch nhiễu `2000 Hz`?**
Hãy xét chu kỳ lấy mẫu của chúng ta là $f_s = 8000\text{ Hz}$ (tức mỗi giây lấy $8000$ điểm, mỗi điểm cách nhau $0.125\text{ ms}$):
1. **Với sóng chậm `250 Hz`**: Một chu kỳ sóng dài $\frac{8000}{250} = 32\text{ mẫu}$. Ở vùng trọng tâm của bộ lọc (khoảng ~10 hệ số lớn nhất ở giữa quanh `h[25]`), sóng `250 Hz` thay đổi rất từ từ (gần như cùng chiều dương hoặc cùng chiều âm). Khi nhân với các hệ số dương ở giữa (`0.157, 0.224, 0.250, 0.224, 0.157`) rồi cộng lại, **nó giữ nguyên độ lớn** (vì tổng trọng số bằng `1`).
2. **Với sóng nhiễu nhanh `2000 Hz`**: Một chu kỳ sóng chỉ dài $\frac{8000}{2000} = 4\text{ mẫu}$! Tức là cứ **2 mẫu dương (`+`) lại lập tức đến 2 mẫu âm (`-`)**, đảo dấu liên tục trên suốt chiều dài 51 ô cửa sổ! Khi nhân với dãy trọng số êm đều `h[k]` rồi cộng dồn lại, **phần dương và phần âm tự triệt tiêu lẫn nhau gần về `0`**!
3. **Với nhiễu trắng ngẫu nhiên**: Giá trị nhảy lung tung `+ / -` không quy luật giữa các mẫu $\rightarrow$ phép cộng trung bình có trọng số 51 điểm cũng triệt tiêu phần lớn năng lượng nhiễu (suy giảm nhiễu toàn bản ghi `NoiseAttenuation_dB = 16.00 dB` [`16.0033`], SNR tăng từ `4.54 dB` lên `20.54 dB`, tức `SNRImprovement_dB = 16.01 dB` [`16.0069`] — hai chỉ số khác nhau, không phải lỗi làm tròn).

### 2.2. Giải mã từng lựa chọn thiết kế trong `Thongtinvotuyen.m`
Trong [Thongtinvotuyen.m](TTVT/Matlab/Thongtinvotuyen.m) dòng 42, cả bộ lọc được thiết kế bằng đúng 1 lệnh:
```matlab
b = fir1(filterOrder, fc/(fs/2), "low", hamming(numTaps), "scale");
```
Mỗi tham số đều mang một ý nghĩa toán học rõ ràng:

| Tham số | Giá trị trong project | Bản chất & Ý nghĩa |
| :--- | :--- | :--- |
| `filterOrder` | `50` (`numTaps = 51`) | Số mẫu quá khứ tham gia tính 1 điểm ra. Bậc càng cao thì sườn cắt càng dốc và chặn nhiễu càng mạnh, nhưng độ trễ và số phép tính càng tăng. |
| `fc / (fs/2)` | `1000 / 4000 = 0.25` | Theo định lý Nyquist, tần số tối đa biểu diễn được khi lấy mẫu `8000 Hz` là `fs/2 = 4000 Hz`. MATLAB chuẩn hóa tần số cắt `1000 Hz` thành tỉ lệ `0.25` so với Nyquist. |
| `"low"` | Thông thấp | Cho $0 \dots 1000\text{ Hz}$ qua, chặn $> 1000\text{ Hz}$. |
| `hamming(51)` | Cửa sổ Hamming | Bộ lọc lý tưởng (gạch vuông trên phổ tần) ứng với hàm $\text{sinc}$ kéo dài vô hạn. Nếu **cắt ngang đột ngột** (cửa sổ chữ nhật), phổ tần sẽ bị "sóng dội" (hiện tượng Gibbs) làm dải chắn chỉ suy hao ~`21 dB`. Nhân với **cửa sổ hình chuông Hamming** làm hai đầu mảng `h[k]` tắt êm về `0.00072`, nén búp phụ dải chắn sâu hẳn xuống (`29.76 dB` từ `1200 Hz` và **`60.95 dB`** tại `2000 Hz`). |
| `"scale"` | Chuẩn hóa tổng `= 1` | Nhân toàn bộ mảng `b` sao cho $\sum_{k=0}^{50} h[k] = 1.0000$. Nhờ vậy tín hiệu DC/tần số thấp đi qua giữ nguyên biên độ (`0 dB`), không bị phóng đại hay thu nhỏ. |

### 2.3. Tính đối xứng, Pha tuyến tính & Độ trễ nhóm (`25 mẫu = 3.125 ms`)
Nhìn vào [fir_coefficients.csv](TTVT/Matlab/simulation_output/ket_qua_goc/fir_coefficients.csv), bạn sẽ thấy mảng 51 số **đối xứng gương hoàn hảo** qua tâm `k = 25`:
- `h[0] = h[50] = 0.0007208276`
- `h[24] = h[26] = 0.2244415570`
- Đỉnh tâm `h[25] = 0.2501994237`

**Tại sao đối xứng lại quý giá như vậy?**
- Khi trọng số tập trung đối xứng quanh tâm `k = 25`, đầu ra $y[n]$ thực chất phản ánh hình ảnh của đầu vào tại thời điểm cách hiện tại đúng $N/2 = 25\text{ mẫu}$!
- Quan trọng hơn: **mọi tần số** (cả sóng `250 Hz` lẫn sóng `600 Hz`) đều bị trễ đúng bằng nhau là:
  $$\tau_g = \frac{N}{2} = \frac{50}{2} = 25\text{ mẫu} = \frac{25}{8000} = 3.125\text{ ms}$$
- Vì trễ đều như nhau nên thành phần `250 Hz` và `600 Hz` **không bị lệch pha tương đối** $\rightarrow$ hình dạng sóng tổng hợp sau khi lọc không bị méo (đây gọi là **Pha tuyến tính** — ưu điểm vàng của FIR so với bộ lọc IIR).
- Trong hình 1 bên dưới, MATLAB phải tạo biến `yAligned` (dịch trái `y` đi 25 mẫu) mới chồng khít lên đường `desired` được, còn đầu ra thật từ STM32 vẫn có độ trễ tự nhiên `3.125 ms` này.

### 2.4. FIR vs IIR (Tóm gọn để nắm bản chất)

| Tiêu chí | Bộ lọc FIR (project đang dùng) | Bộ lọc IIR (ví dụ Butterworth, Chebyshev) |
| :--- | :--- | :--- |
| **Công thức** | Chỉ dùng đầu vào $x[n-k]$ | Dùng cả đầu vào $x$ và hồi tiếp đầu ra $y[n-k]$ |
| **Độ ổn định** | **Ổn định tuyệt đối (BIBO)** — không bao giờ tự kích dao động | Có thể mất ổn định / dao động nếu sai số lượng tử hóa cực |
| **Đáp ứng pha** | **Pha tuyến tính tuyệt đối** (nếu hệ số đối xứng) | Pha phi tuyến (làm méo dạng xung) |
| **Chi phí tính toán** | Cần nhiều hệ số hơn (ở đây `51` taps) | Cần ít hệ số hơn cho cùng độ dốc |

### 2.5. Cách đọc 5 biểu đồ mô phỏng thật của project

| Biểu đồ thật trong `TTVT/Matlab/simulation_output/ket_qua_goc/` | Nhìn vào hình này cần thấy điều gì? |
| :--- | :--- |
| ![Dạng sóng thời gian](TTVT/Matlab/simulation_output/ket_qua_goc/01_tin_hieu_thoi_gian.png) | **Hình 1 (`01_tin_hieu_thoi_gian.png`)**: Đường xám (`xAdc`) răng cưa dày đặc vì dính nhiễu `2000 Hz` + nhiễu trắng. Đường xanh (`Sau FIR`, đã bù trễ 25 mẫu) trơn tru và bám sát đường nét đứt đen (`desired` — tín hiệu sạch gốc). |
| ![Đáp ứng tần số](TTVT/Matlab/simulation_output/ket_qua_goc/02_dap_ung_tan_so.png) | **Hình 2 (`02_dap_ung_tan_so.png`)**: Đồ thị trên (`|H(f)|`) gần bằng `1` ở `0..800 Hz` rồi rơi nhanh quanh `fc = 1000 Hz`. Đồ thị giữa (dB) cho thấy từ `1200 Hz` trở đi suy hao dưới `-29.76 dB` (gợn dải thông chỉ `0.314 dB p-p`). Đồ thị dưới là đường thẳng tắp $\rightarrow$ **pha tuyến tính**. |
| ![Phổ tín hiệu](TTVT/Matlab/simulation_output/ket_qua_goc/03_pho_tin_hieu.png) | **Hình 3 (`03_pho_tin_hieu.png`)**: Đường xám (trước lọc) có 3 đỉnh nhọn ở `250 Hz`, `600 Hz` và đỉnh nhiễu cực cao ở **`2000 Hz`**. Sau lọc (đường xanh), 2 đỉnh `250 Hz` & `600 Hz` giữ nguyên, còn đỉnh `2000 Hz` bị dìm xuống hơn **`60.95 dB`**, nền nhiễu trắng dải cao cũng tụt sâu. |
| ![Hệ số FIR](TTVT/Matlab/simulation_output/ket_qua_goc/04_he_so_FIR.png) | **Hình 4 (`04_he_so_FIR.png`)**: Hình ảnh trực quan của 51 hệ số `h[0]..h[50]`: dạng hàm $\text{sinc}$ nhân cửa sổ Hamming, đối xứng qua `k = 25` (`h[25] = 0.2502`). Đây chính là 51 con số được xuất sang `fir_coefficients.h`. |
| ![So sánh SNR](TTVT/Matlab/simulation_output/ket_qua_goc/05_so_sanh_SNR.png) | **Hình 5 (`05_so_sanh_SNR.png`)**: Tỉ số Tín hiệu/Nhiễu tăng vọt từ **`4.54 dB`** lên **`20.54 dB`** (**cải thiện `+16.01 dB`**, tương đương công suất nhiễu giảm ~40 lần). |

---

## Chương 3 — Bản chất Phần cứng STM32F411 & Cầu nối 2 bo (`ESP32 CP2102` ↔ `STM32`)

### 3.1. Tại sao phải dùng bo ESP32 làm cầu nối thay cho cổng USB-C trên STM32?
Trong quá trình thực nghiệm trên phần cứng thật:
- Cổng USB-C của bo Black Pill `STM32F411CEU6` nối vào cổng USB 3.0 xHCI gặp lỗi ở tầng USB DFU (`Device Descriptor Request Failed` / `Write failed at 0x8000000`).
- Trong khi đó, bo **ESP32 DevKit** có sẵn một con chip vuông nhỏ cạnh cổng Micro-USB tên là **Silicon Labs CP2102** (`USB\VID_10C4&PID_EA60`). Con chip này chuyên dịch dữ liệu từ cổng USB máy tính sang tín hiệu nối tiếp UART `3.3 V` cực kỳ ổn định.

**Ẩn dụ để hiểu ngay dây `EN` $\leftrightarrow$ `GND`:**
Trên bo ESP32 có **2 "người"** dùng chung 1 đường dây nói chuyện với `CP2102`: một là chính **chip ESP32** (nắp sắt to), hai là dây nối ra lỗ cắm `TX0/RX0`. Nếu để chip ESP32 thức, nó sẽ liên tục phát log khởi động lên đường dây và tranh chấp tín hiệu với STM32.
- Khi ta nối chân **`EN` xuống `GND` trên bo ESP32**, chân Reset (tác động mức thấp `0 V`) của chip ESP32 bị giữ chặt $\rightarrow$ **chip ESP32 bị khóa ngủ hoàn toàn**, toàn bộ chân của nó (gồm `TX0`, `RX0`) chuyển sang trạng thái **trở kháng cao (High-Z — thả nổi như không có mặt)**.
- Lúc này, bo ESP32 biến thành một **mạch chuyển USB–UART `3.3 V` thuần túy** để STM32 nói chuyện trực tiếp với máy tính qua cổng **`COM4`**.

### 3.2. Giải thích đường đi tín hiệu của 5 dây — Tại sao nối thẳng `TX0` ↔ `PA9` và `RX0` ↔ `PA10`?

Nhiều người mới rất dễ bối rối ở chỗ: *bình thường UART phải nối chéo `TX -> RX`, sao ở đây lại nối **`TX0` vào `PA9` (`TX`)** và **`RX0` vào `PA10` (`RX`)**?*

Bí mật nằm ở **chữ in trên bo ESP32 là đặt tên theo chip ESP32, không phải theo chip CP2102**:
- Lỗ in chữ **`TX0`** là đường phát của *chip ESP32* $\rightarrow$ bên trong mạch in của bo ESP32, nó nối thẳng vào chân **NHẬN (`RXD`)** của chip `CP2102`! Vì vậy khi nối `PA9` (`USART1_TX` — chân **PHÁT** của STM32) vào lỗ **`TX0`**, thực chất ta đang nối **`TX (STM32) -> RXD (CP2102)`** (đúng chuẩn chéo `TX -> RX`!).
- Tương tự, lỗ in chữ **`RX0`** nối bên trong mạch in vào chân **PHÁT (`TXD`)** của chip `CP2102`. Nối `RX0` vào `PA10` (`USART1_RX` — chân **NHẬN** của STM32) chính là nối **`TXD (CP2102) -> RX (STM32)`**!

```mermaid
flowchart LR
    subgraph PC["Máy tính / MATLAB (COM4)"]
        APP["run_stm32_fir_usb.m"]
    end

    subgraph ESP["Bo ESP32 DevKit (EN nối GND -> chip ESP32 TẮT / High-Z)"]
        CP_TX["IC CP2102: chân TXD (3.3V)"]
        CP_RX["IC CP2102: chân RXD (3.3V)"]
        PIN_RX0["Lỗ RX0 trên bo"]
        PIN_TX0["Lỗ TX0 trên bo"]
        CP_TX -.->|"Nối sẵn trong PCB"| PIN_RX0
        PIN_TX0 -.->|"Nối sẵn trong PCB"| CP_RX
    end

    subgraph STM["Bo STM32F411CEU6 (HSE 25 MHz -> 96 MHz)"]
        PA10["Chân A10 (USART1_RX)"]
        PA9["Chân A9 (USART1_TX)"]
        CORE["Cortex-M4F + FPU: Tính FIR 51 taps"]
        PA10 --> CORE --> PA9
    end

    APP -->|"USB: gói 'FIR1' (mẫu ADC)"| CP_TX
    PIN_RX0 -->|"Dây 5 (Xanh dương)"| PA10
    PA9 -->|"Dây 4 (Xanh lá)"| PIN_TX0
    CP_RX -->|"USB: gói 'OUT1' (kết quả lọc)"| APP
```

**Ảnh đấu nối thực tế 5 dây trên đúng 2 bo của bạn:**

![Sơ đồ nối 5 dây ESP32 sang STM32F411](KET_QUA_THUC_NGHIEM_MOI/so_do_noi_5_day.png)

> [!IMPORTANT]
> **Nhớ quy tắc nguồn:** Dây 3 (`VIN` $\leftrightarrow$ `5V`) đưa nguồn `5 V` từ cổng Micro-USB của ESP32 sang IC ổn áp `3.3 V` nuôi toàn bộ bo STM32. **Tuyệt đối không cắm thêm cáp USB-C vào STM32 cùng lúc** để tránh xung đột nguồn `5 V`.

### 3.3. Một cặp dây `PA9/PA10` dùng cho cả 2 chế độ
- **Chế độ Nạp Firmware (`BOOT0 = 1` lúc nhấn `NRST`)**: Bộ nạp ROM có sẵn trong chip STM32 lắng nghe `PA9/PA10` ở chuẩn `115200 bps, 8E1 (Even Parity)` để nhận lệnh từ `STM32CubeProgrammer` ghi file `TTVT_UART.bin` vào Flash `0x08000000`.
- **Chế độ Chạy Bộ lọc FIR (`BOOT0 = 0`)**: Chip chạy code trong Flash, tự reset ngoại vi `USART1` về `115200 bps, 8N2 (không Parity, 2 bit dừng)` để nhận `'FIR1'` và trả `'OUT1'` cho MATLAB.

### 3.4. Bài học thực tế cực đắt giá: `HSI 16 MHz` vs `HSE 25 MHz`
Khi thử nghiệm trực tiếp ở tốc độ `115200 bps`, bản firmware đầu tiên dùng dao động RC nội **HSI (`16 MHz`)** đã làm MATLAB báo lỗi ngay tại gói 4–18 (`'T' 0x54` biến thành `0xD4`, `'U' 0x55` biến thành `0xD5`, `'@' 0x40` biến thành `0xC0`):

- Nhìn dạng nhị phân bạn sẽ thấy ngay bản chất:
  - `'T' = 0x54 = 0101 0100`
  - Lỗi thành `0xD4 = 1101 0100` $\rightarrow$ **duy nhất bit thứ 7 (MSB, bit cuối ngay trước Stop bit `1`) bị lật từ `0` thành `1`!**
- **Tại sao?** `Start + bit 0..6` là **8 bit**. Tại `115200 bps`, điểm lấy mẫu chuẩn của **bit 7** nằm ở **`8.5 T_bit`**, còn biên sang bit Stop nằm ở **`9.0 T_bit`**. Nếu xung nhịp STM32 chỉ lệch `+3%`, điểm lấy mẫu mới tới `8.755 T_bit` (vẫn nằm trong bit 7); để vượt hẳn sang Stop bit cần tổng sai lệch tốc độ tương đối **`> +5.88%`** ($9.0/8.5 - 1$) — có thể xảy ra khi cộng gộp sai số dao động RC nội `HSI` (trôi theo nhiệt độ/điện áp) với dung sai clock/oversampling phía `CP2102` và méo sườn xung.
- **Cách xử lý triệt để**: Dùng **thạch anh ngoài `HSE 25 MHz`** (linh kiện kim loại hình chữ nhật nhỏ ghi `25.000` trên bo Black Pill) cấu hình PLL `PLLM=25, PLLN=192, PLLP=2` $\rightarrow$ `SYSCLK = 96.000 MHz`, `USART1->BRR = 833` (tốc độ thực `115,246 bps`, sai số chỉ **`+0.04%`**) + phát **2 bit dừng (`USART_CR2_STOP_1`)**. Kết quả: chạy thông **125/125 gói đạt `0` lỗi bit**.

### 3.5. Bản chất chuẩn truyền thông UART (Nối tiếp, Không đồng bộ & Khung bit `8N1` / `8N2`)
**UART** (*Universal Asynchronous Receiver–Transmitter*) truyền dữ liệu theo kiểu:
- **Nối tiếp (Serial)**: Thay vì 8 dây song song cho 1 byte, 8 bit xếp hàng dọc chạy nối đuôi trên **1 sợi dây** (`0 V` = bit `0`, `3.3 V` = bit `1`), cần 1 dây **Phát (`TX`)**, 1 dây **Nhận (`RX`)** và 1 dây **Mass chung (`GND`)**.
- **Không đồng bộ (Asynchronous)**: Không có dây Clock đi kèm; hai bên tự hẹn trước tốc độ **Baud rate = `115200 bps`**, tức mỗi bit giữ trên dây đúng:
  $$T_{\text{bit}} = \frac{1}{115200} \approx 8.68\text{ }\mu\text{s}$$

Khi rảnh, dây UART luôn giữ mức cao **`1` (`3.3 V`)**. Mỗi byte đi qua (ví dụ `'F' = 0x46`) được đóng vào một khung bit nhỏ:

```text
Mức nghỉ (1) | Start(0) | b0 b1 b2 b3 b4 b5 b6 b7 (8 bit dữ liệu) | Stop(1) [Stop(1)] |
             |<--8.68µs->|<----------- 8 x 8.68 µs -------------->|<-- kết thúc ----->|
```

- **Start bit (`0`)**: Kéo xuống `0 V` báo bắt đầu 1 byte mới.
- **8 Data bits (`8`)**: Gửi từ bit thấp nhất (`b0`) đến bit cao nhất (`b7`).
- **Parity (`N` = None)**: Không gắn bit kiểm tra chẵn/lẻ khi chạy lọc FIR.
- **Stop bit (`1` hoặc `2`)**: Kéo lên `3.3 V` kết thúc byte. Chiều **PC $\rightarrow$ STM32** dùng **`8N1`** (10 bit/byte), còn chiều **STM32 $\rightarrow$ PC** cố tình cấu hình **`8N2`** (11 bit/byte, `USART_CR2_STOP_1`) để thêm $8.68\text{ }\mu\text{s}$ khoảng nghỉ giữa các byte giúp `CP2102` nhận chắc chắn hơn.

| Chế độ | Cách kích hoạt | Cấu hình UART | Ai đang nói chuyện với STM32? |
| :--- | :--- | :--- | :--- |
| **1. Nạp firmware** | Giữ `BOOT0`, bấm thả `NRST` | `115200 bps, 8E1` (Even Parity) | `STM32CubeProgrammer` nói với **Bootloader ROM** có sẵn trong chip để ghi `.bin` vào Flash. |
| **2. Chạy lọc FIR** | Để `BOOT0 = 0`, bấm `NRST` | `115200 bps, 8N2` (No Parity, 2 Stop) | `MATLAB (run_stm32_fir_usb.m)` nói với **firmware `main_uart.c`** để gửi `'FIR1'` và nhận `'OUT1'`. |

*(Vì thế, nạp xong phải **đóng `STM32CubeProgrammer`** để nhả cổng `COMx` và bấm **`NRST`** để chuyển từ Bootloader `8E1` sang chế độ chạy FIR `8N2`.)*

---

## Chương 4 — Bản chất Code Firmware C (`main_uart.c`) & Năng lực Thời gian thực

Toàn bộ firmware chạy thực tế nằm gọn trong [main_uart.c](KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c) (`5,548 bytes` khi biên dịch ra `.bin`), sử dụng đúng 51 hệ số từ [fir_coefficients.h](TTVT/Matlab/simulation_output/ket_qua_goc/fir_coefficients.h).

### 4.1. Tại sao phải quy đổi ADC 12-bit (`0..4095`) & khử offset `1.65 V`?
Hãy tưởng tượng bộ **ADC của STM32 giống như một chiếc thước chỉ đo được từ `0 V` đến `3.3 V`** (không đo được điện áp âm!), và đổi điện áp đó thành các nấc số nguyên từ `0` đến `4095` ($2^{12} - 1$).
Trong khi đó, tín hiệu vô tuyến/âm thanh dao động quanh `0` (có cả nửa âm và nửa dương, từ `-1.5430` đến `+1.4580`, bất đối xứng do thành phần nhiễu). Do đó:
1. **Phía MATLAB** phải dịch cả tín hiệu lên quanh điểm giữa **`1.65 V`** (`3.3 / 2`) với hệ số nén `voltsPerSignalUnit = 0.777941577874 V/đơn vị`, rồi làm tròn thành `adcCode` (`0..4095`).
2. **Phía STM32** (trong hàm `FIR_ProcessSample`) làm phép biến đổi ngược để trả về đúng biên độ thật $x[n]$ trước khi đưa vào bộ lọc:
   ```c
   voltage = ((float)adcCode * 3.3f) / 4095.0f;
   input   = (voltage - 1.65f) / 0.777941577874f;
   ```

### 4.2. Bộ đệm vòng (Circular Buffer) `firHistory[51]` — Ẩn dụ "Bàn xoay 51 ghế"
Để tính tổng 51 mẫu gần nhất, nếu dùng mảng thường bạn sẽ phải đẩy 50 phần tử dịch lùi 1 ô mỗi khi có mẫu mới (rất tốn công CPU). Thay vào đó, firmware dùng **bàn xoay 51 chỗ `firHistory[51]`** và con trỏ `firWriteIndex`:
```c
firHistory[firWriteIndex] = input;
for (k = 0U; k < FIR_NUM_TAPS; ++k)
{
    uint32_t historyIndex = (firWriteIndex + FIR_NUM_TAPS - k) % FIR_NUM_TAPS;
    output += fir_coefficients[k] * firHistory[historyIndex];
}
firWriteIndex = (firWriteIndex + 1U) % FIR_NUM_TAPS;
```
- Con trỏ `firWriteIndex` luôn ghi đè vào chỗ cũ nhất rồi tiến thêm 1 nấc xoay vòng (`% 51`).
- Vòng lặp lùi ngược `k = 0..50`: `k = 0` lấy mẫu mới nhất $x[n]$, `k = 1` lấy mẫu trước đó $x[n-1]$, ..., `k = 50` lấy $x[n-50]$.
- **Giữ liên tục giữa các gói nhưng reset khi bắt đầu lượt mới**: Vì 8.000 mẫu được gửi thành 125 gói (64 mẫu/gói), `firHistory` được giữ nguyên giữa gói 0, 1, 2... để không bị đứt quãng bộ nhớ lọc tại biên gói. Đồng thời, hễ nhận gói đầu tiên `sequence == 0`, firmware tự động xóa sạch `firHistory` về `0` nên chạy lại nhiều lần luôn khớp hệt MATLAB mà không cần bấm nút `NRST`.

### 4.3. Chứng minh năng lực thời gian thực của STM32F411 (FPU cứng)
- Với tần số lấy mẫu $f_s = 8000\text{ Hz}$, khoảng thời gian tối đa cho phép để lọc xong **1 mẫu** là:
  $$T_s = \frac{1}{8000} = 125\text{ }\mu\text{s} = 12.000\text{ chu kỳ xung nhịp (ở 96 MHz)}$$
- Firmware được biên dịch với cờ **`-mcpu=cortex-m4 -mfpu=fpv4-sp-d16 -mfloat-abi=hard`**, kích hoạt **FPU phần cứng** (tính phép nhân-cộng `float32` `VFMA.F32` chỉ trong ~1–3 chu kỳ máy thay vì hàng trăm chu kỳ mô phỏng phần mềm).
- Mỗi mẫu chỉ cần **51 phép nhân-cộng FIR** + quy đổi ADC, phép chia dư `% 51` lặp 51 lần/mẫu, làm tròn và đóng gói byte. Số đo thực tế bằng bộ đếm chu kỳ phần cứng **`DWT->CYCCNT`** (`THUC_HANH_MO_RONG/Matlab/simulation_output/extensions/bench/summary.csv`, `96 MHz`):
  - **Hard-float (`-mfloat-abi=hard`)**: trung vị `59.816` chu kỳ/khối 64 mẫu (`934,6` chu kỳ/mẫu = **`9,74 µs/mẫu`**), cực đại `59.824` chu kỳ/khối (tải đỉnh **`7,79%`** quỹ `125 µs/mẫu`).
  - **Soft-float (`-mfloat-abi=soft`)**: trung vị `365.903` chu kỳ/khối (**`59,55 µs/mẫu`**), cực đại `369.560` chu kỳ/khối (tải đỉnh **`48,12%`**) — FPU cứng nhanh gấp **`6,12×`**.
- Vùng đo bao gồm cả quy đổi ADC, `% 51`, làm tròn và xếp byte (nếu thay `% 51` bằng dịch con trỏ hoặc `arm_fir_f32` của CMSIS-DSP sẽ còn nhanh hơn). Riêng trên `bench_soft.csv`, khối 0 chỉ tốn `321.995` chu kỳ (thấp hơn ~12% so với `~365.900` ở trạng thái ổn định) vì `sequence == 0` xóa `firHistory` về `0` nên các phép nhân-cộng với `0` trong thư viện soft-float chạy nhanh hơn ở 50 mẫu đầu — do đó dùng **trung vị** là hợp lý. STM32 dư sức chạy lọc thời gian thực!

### 4.4. Giao thức nhị phân `'FIR1'`/`'OUT1'` & Scale `×10000`

```mermaid
sequenceDiagram
    participant M as MATLAB (PC - COM4)
    participant S as STM32F411 (USART1 115200)
    Note over M,S: Lặp 125 gói (chunk = 1..125, mỗi gói 64 mẫu)
    M->>S: Gửi khung 'FIR1' + seq(2B LE) + count(1B) + 64 x adcCode(uint16 LE) [135 B]
    Note right of S: Nếu seq==0 -> xóa firHistory[51]<br/>Lọc 64 mẫu bằng FPU -> nhân 10000 -> int32<br/>Đảo LED PC13
    S-->>M: Trả khung 'OUT1' + seq(2B LE) + count(1B) + 64 x output(int32 LE) [263 B]
    Note left of M: Kiểm tra header 'OUT1', seq, count<br/>Chia lại cho 10000.0
```

- **Tại sao nhân `10000` rồi ép `int32` thay vì gửi chữ số ASCII như `"-0.2834\n"`?**
  Gửi ASCII vừa dài gấp 2–3 lần (tốn thời gian truyền UART), vừa bắt STM32 phải kéo thêm hàm `snprintf` nặng nề cho số thực. Nhân `10000` và làm tròn `±0.5f` sang `int32` (4 byte cố định) giữ được **4 chữ số thập phân** (độ phân giải $10^{-4}$, nhỏ hơn nhiều so với bước lượng tử ADC 12-bit) mà cực kỳ nhanh và gọn.

### 4.5. Giải thích chi tiết code thanh ghi UART trong `main_uart.c`
Thay vì gọi hàm HAL nặng nề, [main_uart.c](KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c) thao tác **trực tiếp các thanh ghi phần cứng của `USART1`** (`CR1`, `CR2`, `CR3`, `BRR`, `SR`, `DR` — bộ điều khiển, chia baud, trạng thái và dữ liệu) theo đúng **4 chặng**:

#### Chặng 1 — Bật và cấu hình `USART1` ([main_uart.c:283-306](KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c#L283-L306))
```c
__HAL_RCC_GPIOA_CLK_ENABLE();         // Cấp xung nhịp cho cổng GPIOA
__HAL_RCC_USART1_CLK_ENABLE();        // Cấp xung nhịp cho bộ USART1
__HAL_RCC_USART1_FORCE_RESET();       // Ép reset sạch USART1 (xóa cấu hình 8E1 cũ của Bootloader)
__HAL_RCC_USART1_RELEASE_RESET();     // Thả reset

/* Giao 2 chân PA9 (TX) và PA10 (RX) cho chức năng thay thế AF7 = USART1 */
GPIO_InitStruct.Pin = GPIO_PIN_9 | GPIO_PIN_10;
GPIO_InitStruct.Mode = GPIO_MODE_AF_PP;
GPIO_InitStruct.Pull = GPIO_PULLUP;   // Kéo lên 3.3V để lúc nghỉ dây luôn ở mức '1'
GPIO_InitStruct.Alternate = GPIO_AF7_USART1;
HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);

USART1->CR1 = 0U;                     // Tắt tạm USART1 trước khi chỉnh thông số
USART1->CR2 = USART_CR2_STOP_1;       // Chọn 2 bit dừng (8N2) để CP2102 nhận chắc hơn
USART1->CR3 = 0U;                     // Không dùng bắt tay phần cứng RTS/CTS hay DMA
USART1->BRR = 833U;                   // Chia tốc độ baud: 96,000,000 / 833 = 115,246 bps
USART1->CR1 = USART_CR1_UE | USART_CR1_TE | USART_CR1_RE; // Bật UART + Phát (TE) + Nhận (RE)
```

#### Chặng 2 — Vòng lặp nhận từng byte trong `main()` ([main_uart.c:58-76](KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c#L58-L76))
```c
while (1)
{
  uint32_t sr = USART1->SR;           // Đọc thanh ghi trạng thái ("bảng đèn báo")

  /* Xử lý cờ lỗi: ORE (tràn), FE (lỗi khung), NE (nhiễu), PE (sai parity) */
  if (sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE | USART_SR_PE))
  {
    uint8_t dummy = (uint8_t)(USART1->DR & 0xFFU); // Đọc SR rồi đọc DR để xóa cờ lỗi
    if (sr & USART_SR_RXNE) { FIR_FeedByte(dummy); }
    continue;
  }

  /* Cờ RXNE = 1 (Receive Not Empty): "Ngăn kéo nhận DR đã có 1 byte mới!" */
  if (sr & USART_SR_RXNE)
  {
    uint8_t byte = (uint8_t)(USART1->DR & 0xFFU);  // Lấy 1 byte ra khỏi DR
    FIR_FeedByte(byte);                            // Đưa vào bộ lắp ráp khung 'FIR1'
  }
}
```
- `USART1->SR` giống **bảng đèn trạng thái** (`RXNE = 1` báo có dữ liệu mới); `USART1->DR` giống **ngăn kéo chứa 1 byte** (đọc để nhận, ghi để phát).

#### Chặng 3 — Lắp ráp byte thành khung `'FIR1'` trong `FIR_FeedByte()` ([main_uart.c:161-204](KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c#L161-L204))
Hoạt động như người gác cổng 3 bước:
1. **Dò chữ ký 4 byte đầu (`requestIndex < 4`)**: phải nhận đúng `'F'` $\rightarrow$ `'I'` $\rightarrow$ `'R'` $\rightarrow$ `'1'`. Gặp byte rác thì bỏ qua, riêng nếu đang chờ `'I'` mà lại nhận `'F'` (ví dụ `'F','F','I','R','1'`) thì giữ `requestIndex = 1` để không bỏ lỡ gói mới.
2. **Đọc Header tại byte thứ 7 (`requestIndex == 7`)**: lấy `count = requestBuffer[6]` (hợp lệ trong `1..64`), tính tổng độ dài gói `requestLength = 7 + 2 * count` (với `count = 64` $\rightarrow$ **`135 byte`**).
3. **Đủ gói (`requestIndex == requestLength`)**: gọi `FIR_ProcessAndReplyFrame()` lọc 64 mẫu và gửi trả `'OUT1'`, sau đó `FIR_ResetParser()` đưa `requestIndex = 0` để chờ gói tiếp theo.

#### Chặng 4 — Đẩy 263 byte phản hồi ra `PA9` trong `UART1_SendBuffer()` ([main_uart.c:206-218](KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c#L206-L218))
```c
static void UART1_SendBuffer(const uint8_t *buf, uint32_t len)
{
  for (uint32_t i = 0U; i < len; ++i)
  {
    while ((USART1->SR & USART_SR_TXE) == 0U) {} // Đợi ngăn phát (DR) trống (TXE = 1)
    USART1->DR = buf[i];                         // Nạp byte tiếp theo vào DR
  }
  while ((USART1->SR & USART_SR_TC) == 0U) {}    // Đợi bit Stop byte cuối phát xong hẳn (TC = 1)
}
```
- **`TXE`** (*Transmit Data Register Empty*): ngăn chứa `DR` trống, sẵn sàng nạp byte kế tiếp.
- **`TC`** (*Transmission Complete*): toàn bộ bit (kể cả Stop bit cuối cùng) đã ra khỏi chân `PA9`.

### 4.6. Hướng dẫn đọc 1 khung byte HEX thực tế (Little-Endian & Mã bù 2)
Lấy đúng **4 mẫu đầu tiên của Gói 1 (`seq = 0`, `count = 64`)** từ file thực nghiệm [stm32_usb_results.csv](KET_QUA_THUC_NGHIEM_MOI/stm32_usb_results.csv#L2-L5):

| Mẫu `n` | `ADC_Code` (MATLAB gửi xuống) | `STM32_Output` (STM32 trả về) | Giá trị nguyên `× 10000` (`int32`) |
| :---: | :---: | :---: | :---: |
| `0` | `2128` | `0.0001` | `+1` |
| `1` | `2716` | `0.0005` | `+5` |
| `2` | `2317` | `0.0001` | `+1` |
| `3` | `2397` | `-0.0005` | `-5` |

> **Quy tắc Little-Endian (LE)**: Cả PC và ARM Cortex-M4 đều lưu **byte thấp đứng trước, byte cao đứng sau**.

#### 1. Khung chiều ĐI: MATLAB $\rightarrow$ STM32 (`'FIR1'`, dài `7 + 64 × 2 = 135 byte`)
```text
[46 49 52 31] [00 00] [40]  [50 08] [9C 0A] [0D 09] [5D 09] ... (còn 60 mẫu nữa)
 └── 'FIR1' ─┘ └seq┘  └64┘   └n=0─┘  └n=1─┘  └n=2─┘  └n=3─┘
```
- **Byte 0..3 (`46 49 52 31`)**: mã ASCII `'F'`, `'I'`, `'R'`, `'1'`.
- **Byte 4..5 (`00 00`)**: `seq` (`uint16` LE) = `0x0000` = **`0`** (gói cuối `seq = 124` là `7C 00`).
- **Byte 6 (`40`)**: `count` (`uint8`) = `0x40` = **`64` mẫu**.
- **Byte 7..14 (4 mẫu `adcCode` `uint16` LE)**:
  - Mẫu 0 (`50 08`) $\rightarrow$ `0x0850` = **`2128`**
  - Mẫu 1 (`9C 0A`) $\rightarrow$ `0x0A9C` = **`2716`**
  - Mẫu 2 (`0D 09`) $\rightarrow$ `0x090D` = **`2317`**
  - Mẫu 3 (`5D 09`) $\rightarrow$ `0x095D` = **`2397`**

Đoạn code ghép 2 byte LE trong [main_uart.c:136-137](KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c#L136-L137):
```c
uint16_t adcCode = (uint16_t)requestBuffer[sampleIndex]
                 | ((uint16_t)requestBuffer[sampleIndex + 1U] << 8);
```

#### 2. Khung chiều VỀ: STM32 $\rightarrow$ MATLAB (`'OUT1'`, dài `7 + 64 × 4 = 263 byte`)
```text
[4F 55 54 31] [00 00] [40]  [01 00 00 00] [05 00 00 00] [01 00 00 00] [FB FF FF FF] ...
 └── 'OUT1' ─┘ └seq┘  └64┘   └─── n=0 ───┘ └─── n=1 ───┘ └─── n=2 ───┘ └─── n=3 ───┘
```
- **Byte 0..6 (`4F 55 54 31  00 00  40`)**: `'OUT1'`, `seq = 0`, `count = 64` (MATLAB kiểm tra khớp đúng mới đọc payload).
- **Byte 7..22 (4 kết quả `int32` có dấu, Little-Endian)**:
  - Mẫu 0 (`01 00 00 00`) $\rightarrow$ `0x00000001` = **`+1`** $\xrightarrow{\div 10000}$ **`+0.0001`**
  - Mẫu 1 (`05 00 00 00`) $\rightarrow$ `0x00000005` = **`+5`** $\xrightarrow{\div 10000}$ **`+0.0005`**
  - Mẫu 2 (`01 00 00 00`) $\rightarrow$ `0x00000001` = **`+1`** $\xrightarrow{\div 10000}$ **`+0.0001`**
  - Mẫu 3 (`FB FF FF FF`) $\rightarrow$ `0xFFFFFFFB` (**mã bù 2** của số âm):
    $$-(0\text{x}100000000 - 0\text{xFFFFFFFB}) = -(0\text{x}100 - 0\text{xFB}) = -(256 - 251) = \mathbf{-5} \xrightarrow{\div 10000} \mathbf{-0.0005}$$

Đoạn code tách `int32` thành 4 byte LE trong [main_uart.c:151-154](KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c#L151-L154):
```c
responseBuffer[outIndex++] = (uint8_t)((uint32_t)scaled & 0xFFU);         // Byte 0 (thấp nhất)
responseBuffer[outIndex++] = (uint8_t)(((uint32_t)scaled >> 8) & 0xFFU);  // Byte 1
responseBuffer[outIndex++] = (uint8_t)(((uint32_t)scaled >> 16) & 0xFFU); // Byte 2
responseBuffer[outIndex++] = (uint8_t)(((uint32_t)scaled >> 24) & 0xFFU); // Byte 3 (cao nhất)
```

> [!WARNING]
> **Hạn chế của firmware C hiện tại & Hướng cải tiến** *(không ảnh hưởng 8.000 mẫu sạch đã xác thực — 0 lỗi khung, `RMSE = 2.880e-05` — nhưng nên nêu ở mục Hạn chế & Cải tiến trong báo cáo)*:
> - Trong `main_uart.c`: khi gặp cờ lỗi UART `ORE | FE | NE | PE`, code vẫn truyền byte `dummy` vào `FIR_FeedByte()` thay vì bỏ byte và gọi `FIR_ResetParser()`. Giao thức chưa có CRC/checksum, chưa có inter-byte timeout (nếu rớt byte giữa gói `requestIndex` có thể bị kẹt) và `UART1_SendBuffer()` chờ blocking không timeout.
> - Trong `main_uart_dwt.c`: dùng chung header `'OUT1'` với firmware thường và không gắn cờ nhận dạng hard/soft (cần tự kiểm soát file nạp khi đo); vùng đo `DWT->CYCCNT` chưa tắt ngắt `SysTick` (`HAL_IncTick` mỗi `1 ms`).

---

## Chương 5 — Truy vết Dòng đời Mẫu tín hiệu bằng SỐ THẬT

Để không còn cảm giác mơ hồ, ta hãy truy vết **số thật 100%** lấy trực tiếp từ file kết quả thực nghiệm [stm32_usb_results.csv](KET_QUA_THUC_NGHIEM_MOI/stm32_usb_results.csv) và [fir_coefficients.csv](TTVT/Matlab/simulation_output/ket_qua_goc/fir_coefficients.csv).

### 5.1. Truy vết Mẫu khởi đầu `n = 0` (`t = 0 ms`, gói `seq = 0`)
1. **MATLAB lấy mẫu từ `simulation_results.mat`**:
   - Giá trị mã ADC tại `n = 0` là **`adcCode = 2128`**.
   - Đổi sang 2 byte Little-Endian (byte thấp trước): $2128 = 0\text{x}0850 \rightarrow$ **`50 08`**.
   - MATLAB đặt vào byte 7..8 của khung `FIR1` (`46 49 52 31  00 00  40  50 08 ...`) và đẩy xuống `COM4`.
2. **STM32 giải mã & quy đổi ngược**:
   - Đọc `adcCode = 2128`.
   - Điện áp giả lập: $V = \frac{2128 \times 3.3}{4095} = \mathbf{1.714872\text{ V}}$.
   - Khử offset `1.65 V`: $x[0] = \frac{1.714872 - 1.65}{0.777941577874} = \mathbf{0.083389}$.
3. **STM32 tính FIR**:
   - Vì `seq == 0`, mảng `firHistory[51]` vừa được xóa về `0` $\rightarrow$ chỉ có `firHistory[0] = 0.083389`, 50 ô quá khứ còn lại bằng `0`.
   - $y[0] = h[0]\cdot x[0] = 0.0007208276 \times 0.083389 = \mathbf{0.00006011}$.
4. **Đóng gói gửi về & so sánh trên MATLAB**:
   - Scale $\times 10000$: $0.00006011 \times 10000 = 0.6011 \xrightarrow{\text{làm tròn}} \mathbf{1}$ (`int32` Little-Endian: **`01 00 00 00`**).
   - MATLAB nhận được `1 / 10000 =` **`0.0001`**, đối chiếu với `MATLAB_Output = 0.00006011` $\rightarrow$ chênh lệch **`3.989e-05`**.

### 5.2. Truy vết Mẫu trạng thái ổn định `n = 100` (`t = 12.5 ms`, gói `seq = 1`, đủ 51 tap)
1. **MATLAB gửi xuống**: `adcCode = 2617` ($0\text{x}0\text{A}39 \rightarrow$ LE **`39 0A`**).
2. **STM32 quy đổi**: $V = \frac{2617 \times 3.3}{4095} = \mathbf{2.108938\text{ V}} \rightarrow x[100] = \frac{2.108938 - 1.65}{0.777941577874} = \mathbf{0.589939}$.
3. **STM32 tính tích chập đủ 51 tap**: FPU nhân và cộng $x[100]$ cùng 50 mẫu $x[99]\dots x[50]$ đang nằm sẵn trong `firHistory[51]` (được giữ liên tục từ gói `seq = 0` sang gói `seq = 1`), ra kết quả $y[100] \approx \mathbf{0.283397}$.
4. **Scale & gửi về**: $0.283397 \times 10000 = 2833.97 \xrightarrow{\text{làm tròn}} \mathbf{2834}$ ($0\text{x}00000\text{B}12 \rightarrow$ LE **`12 0B 00 00`**).
5. **MATLAB đối chiếu**: `STM32_Output = 0.2834` vs `MATLAB_Output = 0.28339721` $\rightarrow$ sai số chỉ **`2.788e-06`**!

### 5.3. Kết quả toàn bộ 8.000 mẫu & Giải thích con số `RMSE = 2.880e-05`

![Đối chiếu MATLAB và STM32F411](KET_QUA_THUC_NGHIEM_MOI/06_doi_chieu_MATLAB_STM32.png)

> [!TIP]
> Khi chèn hình `06_doi_chieu_MATLAB_STM32.png` vào báo cáo, nên dùng bản **`KET_QUA_THUC_NGHIEM_MOI/06_doi_chieu_MATLAB_STM32.png`** (~190 KB, gồm 2 subplot kèm đồ thị sai số) thay vì bản cũ trong `TTVT/Matlab/simulation_output/ket_qua_goc/` (~141 KB, chỉ 1 subplot).

Trên toàn bộ **8.000 mẫu** (`6.04 giây` chạy thực tế):
- **Sai số RMS đo được**: **`2.8802902e-05`**
- **Sai số cực đại `|STM32 - MATLAB|`**: **`5.008637e-05`**

**Vì sao sai số lại đúng bằng những con số này?**
1. Khi làm tròn kết quả về bội số của bước nhảy $\Delta = 10^{-4}$ (`×10000`), sai số làm tròn lớn nhất của một phép làm tròn đúng bằng nửa bước nhảy: $\frac{\Delta}{2} = \mathbf{5 \times 10^{-5}}$ — khớp đúng với `Max |err| = 5.009e-05` (phần `0.009e-05` nhỏ xíu còn lại là chênh lệch giữa `float` 32-bit của STM32 và `double` 64-bit của MATLAB).
2. Sai số làm tròn phân bố đều trong đoạn $[-\Delta/2, +\Delta/2]$ theo xác suất thống kê có giá trị RMS lý thuyết là:
   $$\text{RMSE}_{\text{lý thuyết}} = \frac{\Delta}{\sqrt{12}} = \frac{10^{-4}}{\sqrt{12}} \approx \mathbf{2.88675 \times 10^{-5}}$$
   Con số thực tế **`2.880e-05`** trùng khớp gần như tuyệt đối với lý thuyết! Điều này chứng tỏ **bộ lọc FIR trên chip STM32F411 không sai một bit nào về thuật toán**.

---

## Chương 6 — Bản đồ Project & Hướng dẫn Thực hành Từng bước trên MATLAB

### 6.1. Bản đồ gọn của workspace (nhìn là biết dùng file nào)

| Thư mục / File | Vai trò thực sự |
| :--- | :--- |
| [TONG_HOP_BAN_CHAT_VA_THUC_HANH_STM32_FIR.md](TONG_HOP_BAN_CHAT_VA_THUC_HANH_STM32_FIR.md) | **Tài liệu chính duy nhất** bạn đang đọc. |
| [AGENTS.md](AGENTS.md) | Bản tóm tắt kỹ thuật ngắn cho công cụ AI hỗ trợ code. |
| `archive/` | Lưu 4 file `.md` viết trước đây để tham khảo nếu cần, tránh làm rối thư mục gốc. |
| [TTVT/Matlab/Thongtinvotuyen.m](TTVT/Matlab/Thongtinvotuyen.m) | Script MATLAB thiết kế bộ lọc, mô phỏng, vẽ 5 biểu đồ & xuất `fir_coefficients.h`. |
| [TTVT/Matlab/run_stm32_fir_usb.m](TTVT/Matlab/run_stm32_fir_usb.m) | Script MATLAB gửi 8.000 mẫu xuống STM32 qua `COMx` và tính sai số RMS (đã sửa lỗi tương thích R2025a). |
| `KET_QUA_THUC_NGHIEM_MOI/` | Chứa toàn bộ **kết quả mới chạy thành công trên phần cứng**: `06_doi_chieu_MATLAB_STM32.png`, `stm32_usb_results.csv`, `so_do_noi_5_day.png`, và firmware `firmware_uart_hse/{main_uart.c, fir_coefficients.h, TTVT_UART.bin, TTVT_UART.elf}`. |
| `stm32/` | Chứa bộ cài `SetupSTM32CubeProgrammer_win64.exe`, `STM32CubeIDE_2.2.0/`, và project CubeMX USB CDC gốc `stm32cubemx/TTVT/`. |

### 6.2. Cài đặt 1 lần trên máy mới & Đấu nối 5 dây
1. **Cài STM32CubeProgrammer**: Chạy [SetupSTM32CubeProgrammer_win64.exe](stm32/SetupSTM32CubeProgrammer_win64.exe) theo mặc định.
2. **Cài driver `CP210x`**: Tải *CP210x Universal Windows Driver* tại https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers?tab=downloads $\rightarrow$ giải nén $\rightarrow$ chuột phải `silabser.inf` chọn **Install**.
3. **Nối 5 dây** (rút cáp trước khi nối, tham chiếu [so_do_noi_5_day.png](KET_QUA_THUC_NGHIEM_MOI/so_do_noi_5_day.png)):
   - Dây 1: `EN` (ESP32) $\leftrightarrow$ `GND` (ESP32)
   - Dây 2: `GND` (ESP32) $\leftrightarrow$ `GND` (STM32)
   - Dây 3: `VIN` (ESP32) $\leftrightarrow$ `5V` (STM32)
   - Dây 4: `TX0` (ESP32) $\leftrightarrow$ `A9` (STM32)
   - Dây 5: `RX0` (ESP32) $\leftrightarrow$ `A10` (STM32)
4. **Cắm cáp Micro-USB vào bo ESP32** (không cắm cáp vào STM32) $\rightarrow$ mở **Device Manager -> Ports (COM & LPT)** ghi nhớ số cổng của `Silicon Labs CP210x USB to UART Bridge (COMx)` (ví dụ **`COM4`**).

---

### 6.3. Hướng dẫn thực hành CHI TIẾT TỪNG BƯỚC TRÊN MATLAB

> [!NOTE]
> Bo STM32 của bạn hiện **đã được nạp sẵn firmware chuẩn `TTVT_UART.bin`** trong Flash. Nếu bạn chỉ muốn **thực hành chạy lại toàn bộ trên MATLAB**, bạn làm thẳng **Bước M1 $\rightarrow$ M2 $\rightarrow$ M3 $\rightarrow$ M5 $\rightarrow$ M6** (bỏ qua Bước M4 nạp lại). Chỉ làm **Bước M4** khi nạp lên một bo trắng mới hoặc khi bạn tự sửa hệ số lọc.

#### Bước M1: Mở đúng thư mục làm việc trong MATLAB
1. Mở phần mềm **MATLAB**.
2. Quan sát thanh địa chỉ nằm ngay phía trên cửa sổ (hoặc nhìn khung **Current Folder** ở cột bên trái).
3. Trong cửa sổ **Command Window** (khung gõ lệnh có dấu `>>`), dán dòng lệnh sau và nhấn **Enter**:
   ```matlab
   cd('E:\Project\Thông tin vô tuyến\TTVT\Matlab')
   ```
4. Kiểm tra cột **Files / Current Folder** bên trái phải thấy 2 file: `Thongtinvotuyen.m` và `run_stm32_fir_usb.m`, cùng thư mục con `simulation_output`.

#### Bước M2: Kiểm tra xem MATLAB đã đủ bộ công cụ xử lý tín hiệu chưa
1. Gõ vào **Command Window** và nhấn **Enter**:
   ```matlab
   which fir1
   ```
2. **Nếu hiện ra đường dẫn file** (dạng `...\toolbox\signal\signal\fir1.m`): Đã sẵn sàng, đi tiếp Bước M3.
3. **Nếu báo `'fir1' not found`**: Trên thanh công cụ phía trên, chọn tab **HOME** $\rightarrow$ **Add-Ons** $\rightarrow$ **Get Add-Ons**, gõ tìm **`Signal Processing Toolbox`** và bấm **Install**.

#### Bước M3: Mở, đọc hiểu nhanh và chạy mô phỏng `Thongtinvotuyen.m`
1. Nháy đúp vào file `Thongtinvotuyen.m` ở cột bên trái để mở trong khung **Editor** ở giữa.
2. Nắm nhanh 5 cụm lệnh chính trong file này:
   - **Dòng 10–15**: Khai báo `fs = 8000`, `fc = 1000`, `filterOrder = 50`, `duration = 1.0`, `interferenceHz = 2000`.
   - **Dòng 20–24**: Tạo tín hiệu sạch `desired` (`250 Hz + 600 Hz`) cộng nhiễu `2000 Hz` và nhiễu trắng thành `xIdeal`.
   - **Dòng 28–38**: Mô phỏng ADC 12-bit, dịch mức quanh `1.65 V`, lượng tử hóa thành mảng `adcCode` (`1x8000` số nguyên `0..4095`).
   - **Dòng 42–49**: Thiết kế 51 hệ số `b = fir1(...)`, lọc `y = filter(b, 1, xAdc)`, tính bản bù trễ 25 mẫu `yAligned` để vẽ đối chiếu.
   - **Dòng 147–189**: Lưu 5 ảnh PNG, `fir_coefficients.h`, `fir_coefficients.csv`, `simulation_metrics.csv`, và `simulation_results.mat`.
3. Bấm nút tam giác xanh **Run** trên tab **EDITOR** (hoặc nhấn phím **`F5`**).
4. **Kiểm tra 3 nơi để xác nhận Bước M3 thành công**:
   - **Command Window**: In bảng `=== KET QUA MO PHONG FIR ===` với `SNR truoc / sau loc : 4.54 / 20.54 dB`, `Muc cai thien SNR : 16.01 dB`.
   - **Màn hình**: Bật lên 5 cửa sổ đồ thị (`Figure 1` đến `Figure 5`).
   - **Khung Workspace** (bên trái phía dưới): Xuất hiện các biến như `adcCode (1x8000)`, `b (1x51)`, `xAdc`, `y`, `snrInDb`, `snrOutDb`.

#### Bước M4: Nạp firmware xuống STM32 *(chỉ làm khi bo mới chưa nạp hoặc vừa sửa hệ số lọc)*
1. Đưa STM32 vào Bootloader UART: nhấn **giữ `BOOT0` $\rightarrow$ bấm thả `NRST` 1 cái $\rightarrow$ đợi 1 giây $\rightarrow$ thả `BOOT0`**.
2. **Cách dễ nhất (1 dòng PowerShell)**: Mở PowerShell và chạy lệnh (đổi `COM4` thành cổng `COMx` của bạn nếu khác):
   ```powershell
   & "E:\Project\Thông tin vô tuyến\stm32\instalcubeprog\bin\STM32_Programmer_CLI.exe" -c port=COM4 br=115200 -e 0 1 -w "E:\Project\Thông tin vô tuyến\KET_QUA_THUC_NGHIEM_MOI\firmware_uart_hse\TTVT_UART.bin" 0x08000000 -v -s 0x08000000
   ```
   *(Hoặc dùng giao diện **STM32CubeProgrammer** chọn `UART` $\rightarrow$ `COMx`, `115200`, `Even` $\rightarrow$ `Connect` $\rightarrow$ nạp `TTVT_UART.elf` $\rightarrow$ **`Disconnect` và đóng hẳn phần mềm** $\rightarrow$ bấm `NRST` 1 lần trên bo).*
3. Dấu hiệu thành công: Đèn xanh `PC13` trên bo STM32 **nháy 2 cái** lúc khởi động.

#### Bước M5: Chạy lọc thật trên STM32 từ MATLAB (`run_stm32_fir_usb.m`)
1. Chắc chắn không có phần mềm nào khác (STM32CubeProgrammer, PuTTY...) đang mở cổng `COMx`.
2. Trong MATLAB (vẫn đứng ở `TTVT\Matlab`), nháy đúp mở file **`run_stm32_fir_usb.m`**.
3. Bấm nút **Run** (hoặc nhấn **`F5`**).
4. Nhìn xuống **Command Window**, bạn sẽ thấy dòng nhắc:
   ```text
   Nhap cong COM cua STM32 (vi du COM5):
   ```
   Click chuột vào ngay sau dấu hai chấm đó, gõ **`COM4`** (hoặc cổng `COMx` ở bước xem Device Manager) rồi nhấn **Enter**.
5. **Quan sát trong ~6 giây**:
   - Đèn xanh `PC13` trên bo Black Pill nháy liên tục khi nhận từng gói.
   - Command Window in tiến độ: `Da xu ly 1280/8000 mau.` $\rightarrow$ ... $\rightarrow$ `Da xu ly 8000/8000 mau.`.
   - Cuối cùng in dòng: `Sai so RMS so voi MATLAB: 2.8802902e-05`.
   - Một cửa sổ đồ thị **"MATLAB va STM32 qua USB"** bật lên cho thấy đường xanh (`STM32 FIR`) trùng khít lên đường đen (`MATLAB filter`).

#### Bước M6: 5 lệnh kiểm chứng số liệu trực tiếp trong Command Window MATLAB
Sau khi Bước M5 chạy xong, bạn có thể gõ từng lệnh dưới đây vào Command Window để tự tay "sờ tận tay" từng con số vừa thu được từ chip STM32:
```matlab
% 1. Đọc bảng 8000 mẫu kết quả STM32 vừa trả về và xem 5 dòng đầu
T = readtable("simulation_output/stm32_usb_results.csv");
head(T, 5)

% 2. Kiểm tra đúng sai số RMS và sai số lớn nhất toàn tập 8000 mẫu
rms(T.Difference)
max(abs(T.Difference))

% 3. Nạp lại b và fs từ file .mat (vì run_stm32_fir_usb.m gọi clear; clc;)
load("simulation_output/simulation_results.mat", "b", "fs");

% 4. Kiểm tra tổng 51 hệ số FIR phải đúng bằng 1.0000
sum(b)

% 5. Kiểm tra độ suy hao của bộ lọc đúng tại tần số nhiễu 2000 Hz
20*log10(abs(freqz(b, 1, [250 600 1000 2000], fs)))
```
*(Lệnh 4 sẽ in ra 4 số dB ứng với 250 Hz, 600 Hz, 1000 Hz và 2000 Hz: tại `250 Hz` và `600 Hz` gần `0 dB` — đi qua nguyên vẹn; tại `1000 Hz` là `-6 dB` — điểm cắt; tại `2000 Hz` là `-60.95 dB` — bị triệt tiêu hơn 1000 lần về biên độ!)*

### 6.4. Quy trình tháo bo mạch an toàn sau khi thực hành xong
1. Đóng hết các cửa sổ đang dùng cổng `COM`.
2. **Rút cáp Micro-USB khỏi máy tính trước** $\rightarrow$ chờ 2–3 giây cho đèn đỏ trên **cả 2 bo tắt hẳn**.
3. Cầm phần đầu nhựa đen rút thẳng dây theo thứ tự: `VIN–5V` $\rightarrow$ `TX0–A9` & `RX0–A10` $\rightarrow$ `EN–GND` (để sau này ESP32 chạy lại bình thường) $\rightarrow$ `GND–GND` cuối cùng.

### 6.5. Bảng xử lý nhanh 5 lỗi hay gặp

| Lỗi gặp phải | Nguyên nhân & Cách xử lý |
| :--- | :--- |
| **Unable to connect to serialport (`COM4`)** | Cổng `COM4` đang bị STM32CubeProgrammer (chưa bấm `Disconnect`) hoặc cửa sổ serial trước đó giữ $\rightarrow$ đóng hết các phần mềm đó hoặc chạy `clear` trong MATLAB. |
| **Header phan hoi sai tai goi 1** | Bo STM32 đang kẹt ở Bootloader (`BOOT0`), chưa bấm `NRST` sau khi nạp $\rightarrow$ bấm thả `NRST` 1 lần (không giữ `BOOT0`) thấy LED `PC13` nháy 2 cái rồi chạy lại. |
| **Activating device: KO** khi nạp bằng CubeProgrammer | Quên bấm `BOOT0 + NRST`, quên nối `EN <-> GND` trên ESP32, hoặc cắm nhầm `TX0` với `A10` / `RX0` với `A9`. |
| **Device Manager không hiện `COMx`** | Chưa cài driver `silabser.inf` hoặc cáp Micro-USB chỉ sạc không có dây data. |
| **Undefined function 'fir1'** | Thiếu *Signal Processing Toolbox* (xem Bước M2). |

---

## Chương 7 — Bộ 12 Câu hỏi Vấn đáp / Bảo vệ Đồ án (Q&A)

1. **Đề tài của em thiết kế loại bộ lọc nào, thông số ra sao?**
   - *Trả lời*: Em thiết kế bộ lọc số thông thấp **FIR pha tuyến tính** dùng **cửa sổ Hamming**, bậc `50` (`51` hệ số/taps), tần số lấy mẫu `fs = 8000 Hz`, tần số cắt danh định `fc = 1000 Hz`, thực thi trên vi điều khiển **STM32F411CEU6** (Cortex-M4F, `96 MHz`).

2. **Tại sao em chọn FIR thay vì bộ lọc IIR?**
   - *Trả lời*: Vì FIR không có hồi tiếp đầu ra nên **ổn định tuyệt đối (BIBO)** với sai số dấu phẩy động 32-bit, và nhờ 51 hệ số đối xứng gương nên có **pha tuyến tính tuyệt đối** (độ trễ nhóm không đổi `25 mẫu = 3.125 ms`), giúp bảo toàn hình dạng sóng đa tần `250 Hz + 600 Hz` không bị méo pha.

3. **Tại sao dùng cửa sổ Hamming mà không cắt thẳng hàm $\text{sinc}$ (cửa sổ chữ nhật)?**
   - *Trả lời*: Cắt thẳng gây hiện tượng Gibbs làm búp phụ dải chắn cao (chỉ suy hao ~`21 dB`). Cửa sổ Hamming làm tắt êm hai đầu đáp ứng xung, kéo suy hao dải chắn xấu nhất lên `29.76 dB` (từ `1200 Hz`) và triệt tiêu tone nhiễu `2000 Hz` tới **`60.95 dB`**, giúp SNR tăng từ `4.54 dB` lên `20.54 dB` (`+16.01 dB`).

4. **Nếu giảm bậc lọc xuống (ví dụ bậc 10) hoặc tăng lên (bậc 100) thì điều gì xảy ra?**
   - *Trả lời*: Giảm bậc thì vùng chuyển tiếp bị rộng ra, chặn nhiễu `2000 Hz` kém đi (SNR giảm), nhưng tính nhanh hơn và trễ nhóm ít hơn. Tăng bậc thì cắt dốc và chặn nhiễu tốt hơn, nhưng tốn nhiều phép nhân-cộng hơn và tăng độ trễ nhóm ($N/2$ mẫu). Bậc `50` cân bằng rất tốt: đạt `60.95 dB` ở `2000 Hz` mà chỉ mất vài $\mu\text{s}$ xử lý trên STM32.

5. **Tại sao trước khi lọc trên STM32 lại phải trừ `1.65 V` và chia cho `0.77794...`?**
   - *Trả lời*: Vì ADC 12-bit của STM32 chỉ đọc được điện áp dương `0..3.3 V` (`0..4095`), nên bên MATLAB đã dịch tín hiệu hai cực lên quanh điểm giữa `1.65 V` với hệ số tỉ lệ `0.77794 V/đơn vị`. STM32 phải làm phép biến đổi ngược để đưa mẫu về đúng miền biên độ gốc quanh `0` trước khi tính tích chập FIR.

6. **Độ trễ nhóm `25 mẫu = 3.125 ms` có làm sai lệch kết quả lọc không?**
   - *Trả lời*: Không làm sai hình dạng hay biên độ sóng, mà chỉ làm tín hiệu đầu ra **đi sau tín hiệu đầu vào đúng `3.125 ms`** (bằng nửa bậc lọc $N/2$). Trên đồ thị so sánh với tín hiệu gốc `01_tin_hieu_thoi_gian.png`, MATLAB đã bù dịch `25` mẫu (`yAligned`) để nhìn thấy hai đường trùng khít nhau.

7. **Tại sao không gửi số `float` trực tiếp hoặc chuỗi chữ về MATLAB mà lại nhân `10000` rồi ép `int32`?**
   - *Trả lời*: Gửi chuỗi ASCII tốn băng thông gấp 2–3 lần và cần `snprintf` nặng máy; còn nhân `10000` thành `int32` cố định 4 byte giúp khung gọn nhẹ (`263 byte/gói`), giữ độ phân giải $10^{-4}$ (chính xác hơn nhiều so với bước lượng tử của ADC 12-bit).

8. **Tại sao kết quả STM32 và MATLAB vẫn chênh nhau `RMSE = 2.880e-05`?**
   - *Trả lời*: Do 2 nguyên nhân: (1) lượng tử hóa khi làm tròn bước $\Delta = 10^{-4}$ (sai số RMS lý thuyết $\Delta / \sqrt{12} \approx 2.887 \times 10^{-5}$, cực đại $\Delta/2 = 5 \times 10^{-5}$); và (2) STM32 tính bằng `float` 32-bit trên FPU cứng so với `double` 64-bit của MATLAB. Sai số đo được khớp sát lý thuyết, chứng minh phần cứng tính chính xác.

9. **Tại sao dùng Bộ đệm vòng `firHistory[51]` và phải reset khi `sequence == 0`?**
   - *Trả lời*: Bộ đệm vòng chỉ cần xoay con trỏ ghi `% 51`, tránh tốn CPU dịch chuyển 50 phần tử mỗi mẫu. Giữ nguyên mảng qua 125 gói giúp bộ lọc không bị đứt quãng tại ranh giới mỗi gói 64 mẫu, còn xóa mảng về `0` khi `sequence == 0` đảm bảo mỗi lần chạy lại MATLAB luôn có trạng thái ban đầu sạch giống hàm `filter()` của MATLAB.

10. **Tại sao trong firmware lại chuyển từ dao động nội `HSI 16 MHz` sang thạch anh ngoài `HSE 25 MHz`?**
    - *Trả lời*: Thực nghiệm với `HSI` ở `115200 bps` xuất hiện lỗi lật duy nhất bit 7 (`0x54 -> 0xD4`, `0x55 -> 0xD5`, `0x40 -> 0xC0`), phù hợp giả thuyết cộng gộp sai lệch tốc độ tương đối (từ trôi `HSI` theo nhiệt độ/điện áp + dung sai `CP2102`/sườn xung; để vượt từ tâm lấy mẫu bit 7 tại `8.5 T_bit` sang biên Stop tại `9.0 T_bit` cần tổng sai lệch `> +5.88%`). Khi chuyển sang thạch anh ngoài `HSE 25 MHz` (`96.000 MHz`, `BRR=833`, 2 stop bits TX), sai số baud danh định chỉ còn `+0.04%`, truyền **125/125 gói đạt 0 lỗi bit**.

11. **Tại sao nối `EN` xuống `GND` trên ESP32 và nối thẳng `TX0` với `PA9`?**
    - *Trả lời*: Nối `EN` xuống `GND` giữ chip ESP32 tắt hoàn toàn (chân ở trạng thái High-Z), để lại IC cầu `CP2102` làm mạch USB–UART `3.3 V` thuần túy. Còn nhãn `TX0` trên bo ESP32 là TX của chip ESP32 nên trên mạch in nó nối thẳng vào chân `RXD` của `CP2102`, do đó nối vào `PA9` (`USART1_TX` của STM32) chính là nối chéo `TX -> RX`.

12. **Nếu muốn nâng cấp đề tài từ HIL sang lọc tín hiệu analog thật ngoài đời (không cần PC gửi mẫu) thì làm thế nào?**
    - *Trả lời*: Không cần đổi thuật toán lọc (`FIR_ProcessSample`), chỉ cần cấu hình ngoại vi **`TIM2/TIM3`** kích định kỳ **`ADC1`** ở đúng `8000 Hz` + **`DMA`** để tự động đọc điện áp analog từ một chân GPIO (ví dụ `PA0` qua mạch phân áp dịch mức `1.65 V`), tính `FIR_ProcessSample()` và xuất kết quả ra PWM/DAC ngoài hoặc gửi phổ qua UART. Nếu muốn tối ưu tốc độ hơn nữa cho bậc lọc rất lớn, có thể thay vòng lặp `for` bằng hàm `arm_fir_f32()` của thư viện **CMSIS-DSP**.
