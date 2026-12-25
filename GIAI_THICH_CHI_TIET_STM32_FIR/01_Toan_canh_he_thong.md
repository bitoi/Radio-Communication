# Chương 1 · Từ tín hiệu bị nhiễu đến kết quả trên STM32

**Đề tài** · Digital filter design in STM32 platform — Thiết kế bộ lọc số trên nền tảng STM32.

[Đọc Chương 2](02_Ban_chat_FIR.md) · [Cẩm nang gốc](../TONG_HOP_BAN_CHAT_VA_THUC_HANH_STM32_FIR.md) · [Dữ liệu thực nghiệm](../KET_QUA_THUC_NGHIEM_MOI/stm32_usb_results.csv)

Hãy tưởng tượng bạn đang nghe radio. Xen giữa tiếng nói có một tiếng rít đều đều và tiếng rè ngẫu nhiên. Bạn muốn giảm chúng nhưng vẫn nghe rõ nội dung. Trong đồ án này, hai sóng sin đóng vai trò tín hiệu hữu ích. Ta chủ động thêm nhiễu để biết chính xác mình cần giữ gì và loại gì.

Đồ án cần trả lời hai câu hỏi riêng biệt.

1. **Bộ lọc có làm tín hiệu sạch hơn không?** Dùng tỷ số tín hiệu trên nhiễu (SNR) để đánh giá.
2. **STM32 có thực hiện đúng bộ lọc đã thiết kế không?** Cho MATLAB và chip cùng giải một bài toán rồi tính sai số RMSE giữa hai kết quả.

```text
250 Hz + 600 Hz ──┐
                  ├──► Tín hiệu bị nhiễu ──► FIR thông thấp ──► Chủ yếu còn 250 và 600 Hz
2.000 Hz + rè ────┘                            fc = 1.000 Hz
```

## 1.1. Từ tín hiệu thực tế đến bài toán lọc

### Tín hiệu là gì?

Tín hiệu là đại lượng biến thiên mang thông tin. Khi ta nói, áp suất không khí thay đổi. Micro biến sự thay đổi ấy thành điện áp. Trong thông tin vô tuyến, sau khi thu và giải điều chế, ta có thể xử lý tín hiệu băng gốc. Đồ án mô phỏng bước xử lý này bằng những sóng dễ phân tích.

Một sóng sin có dạng **x(t) = A sin(2πft + φ)**. A là biên độ đỉnh, f là số chu kỳ mỗi giây (Hz), t là thời gian tính bằng giây và φ là pha ban đầu. Hai sóng cùng tần số và biên độ vẫn có thể bắt đầu ở các vị trí khác nhau trên chu kỳ do khác pha.

| Tần số | Chu kỳ T = 1/f | Số mẫu trung bình mỗi chu kỳ khi lấy 8.000 mẫu/s |
|---:|---:|---:|
| 250 Hz | 4 ms | 32 |
| 600 Hz | 1,667 ms | 13,33 |
| 1.000 Hz | 1 ms | 8 |
| 2.000 Hz | 0,5 ms | 4 |

Hãy nhìn cùng một khoảng 4 ms. Sóng 250 Hz vừa đi hết một vòng trong khi sóng 2.000 Hz đã đi hết tám vòng. Sự khác nhau về tốc độ dao động này giúp ta tách chúng.

### Tạo tín hiệu sạch và hai loại nhiễu

Trích [Thongtinvotuyen.m](../TTVT/Matlab/Thongtinvotuyen.m), với tần số nhiễu đã thay bằng giá trị cụ thể.

```matlab
desired = 0.65*sin(2*pi*250*t) + 0.30*sin(2*pi*600*t);
interference = 0.40*sin(2*pi*2000*t + pi/7);
whiteNoise = 0.10*randn(size(t));
noiseIdeal = interference + whiteNoise;
xIdeal = desired + noiseIdeal;
```

- **`desired`** gồm hai thành phần hữu ích. Sóng 250 Hz có biên độ 0,65 và sóng 600 Hz có biên độ 0,30. Giữ được cả hai giúp kiểm tra liệu bộ lọc có bảo toàn dạng sóng tổng hợp hay làm một thành phần yếu đi.
- **`interference`** là tiếng rít tuần hoàn 2.000 Hz, biên độ 0,40 và pha ban đầu π/7. Biên độ nhiễu này còn lớn hơn biên độ thành phần hữu ích 600 Hz.
- **`whiteNoise`** là nhiễu trắng Gaussian. `randn` sinh các giá trị ngẫu nhiên có trung bình lý thuyết bằng 0. Nhân với 0,10 đặt độ lệch chuẩn bằng 0,10. Đây không phải giới hạn lớn nhất của từng mẫu. Lệnh `rng(7,"twister")` giúp tái tạo cùng chuỗi khi chạy lại.
- **`xIdeal`** là tổng cả ba trước khi mô phỏng ADC. Từ “Ideal” ở đây chỉ việc chưa lượng tử hóa. Tín hiệu đã có nhiễu.

Trên phổ, hãy hình dung ba đỉnh nổi lên tại 250, 600 và 2.000 Hz trên nền nhiễu. Nhiễu trắng có mật độ công suất đều theo tần số về mặt thống kê. Với một bản ghi ngắn, nền trên hình vẫn nhấp nhô.

### Tại sao chọn lọc thông thấp?

| Loại bộ lọc | Thành phần được giữ | Tình huống minh họa |
|---|---|---|
| Thông thấp | Dưới vùng chuyển tiếp | Giữ tín hiệu chậm, giảm tiếng rít cao tần |
| Thông cao | Trên vùng chuyển tiếp | Giảm trôi nền chậm |
| Thông dải | Một khoảng tần số | Tách một kênh |
| Chắn dải | Bên ngoài một khoảng | Giảm một dải nhiễu hẹp |

Cả 250 Hz và 600 Hz đều thấp hơn 1.000 Hz, còn 2.000 Hz cao hơn nhiều. Thông thấp vừa xử lý được tiếng rít, vừa giảm phần nhiễu trắng ở tần số cao. Phần nhiễu trắng nằm cùng dải với tín hiệu hữu ích vẫn đi qua. Vì thế không nên kỳ vọng đầu ra trùng hoàn toàn với `desired`.

**1.000 Hz có phải một đường ranh cắt thẳng đứng?** Bộ lọc thật có vùng chuyển tiếp. Mã MATLAB đánh giá dải thông đến 800 Hz và dải chắn từ 1.200 Hz. Từ [51 hệ số đã xuất](../TTVT/Matlab/simulation_output/ket_qua_goc/fir_coefficients.csv), ta tính được các giá trị sau ở trạng thái ổn định.

| Tần số | Độ lợi biên độ | Biên độ còn lại so với đầu vào |
|---:|---:|---:|
| 250 Hz | +0,0078 dB | 100,09% |
| 600 Hz | +0,0122 dB | 100,14% |
| 1.000 Hz | −6,005 dB | 50,09% |
| 2.000 Hz | −60,951 dB | 0,0896% |

Riêng tiếng rít ban đầu có biên độ 0,40. Sau lọc, biên độ của riêng nó còn khoảng 0,40 × 0,0008963 = **0,000359**, nhỏ đi khoảng 1.116 lần. Biên độ tổng đầu ra còn bao gồm tín hiệu hữu ích và nhiễu khác.

### FIR hoạt động bằng cách nào?

FIR viết tắt của *Finite Impulse Response*, nghĩa là đáp ứng xung hữu hạn. Thử với ba hệ số [0,25, 0,50, 0,25]. Giả sử mẫu hiện tại bằng 10, mẫu liền trước bằng 6 và mẫu trước nữa bằng 2.

**y = 0,25 × 10 + 0,50 × 6 + 0,25 × 2 = 6.**

Bây giờ thay ba hệ số bằng 51 hệ số của dự án. Một kết quả đầu ra được tính bằng tổng sau.

```text
y[n] = h[0]x[n] + h[1]x[n−1] + … + h[50]x[n−50]
```

Bậc 50 nghĩa là độ trễ lớn nhất trong công thức bằng 50 mẫu. Tính cả mẫu hiện tại là 51 vị trí, hay 51 tap. Bộ lọc sử dụng cửa sổ Hamming, có hệ số đối xứng và trễ nhóm 25 mẫu, tương đương 3,125 ms. Chương 2 sẽ giải thích vì sao.

### Vì sao chọn lọc số thay cho một mạch RC đơn giản?

```text
Vin ─── R ───┬── Vout
             C
             │
            GND
```

Với mạch thông thấp RC bậc một, tần số cắt là **1/(2πRC)**. Muốn đổi tần số cắt, ta cần thay đổi R hoặc C. Với FIR, nếu muốn thử 1.500 Hz, ta đổi `fc` trong MATLAB, tính lại hệ số rồi biên dịch và nạp lại firmware.

| Tiêu chí | RC đơn giản | FIR trên STM32 |
|---|---|---|
| Yếu tố quyết định | Giá trị R, C và dung sai linh kiện | Hệ số, tần số lấy mẫu và độ chính xác số |
| Thay đổi đặc tính | Điều chỉnh linh kiện | Thiết kế lại hệ số |
| Pha | Phụ thuộc tần số theo đặc tính mạch | Có thể tuyến tính nhờ đối xứng |
| Xử lý điện áp analog | Trực tiếp | Cần ADC |
| Giới hạn | Dung sai, nhiệt độ, độ dốc | Tốc độ xử lý, độ trễ, lượng tử hóa |

Khi thu tín hiệu analog thật, vẫn thường cần lọc chống chồng phổ trước ADC. Nếu một tần số quá cao đã bị lấy mẫu thành một tần số thấp trùng với tín hiệu hữu ích, bộ lọc số phía sau rất khó tách chúng.

## 1.2. Vì sao cần đưa phần cứng vào vòng kiểm thử?

HIL là *Hardware-in-the-Loop*. Ví dụ, khi thử hộp điều khiển ô tô, máy tính có thể giả lập tốc độ động cơ, nhiệt độ và vị trí chân ga. Hộp điều khiển thật nhận các tín hiệu ấy và trả phản hồi để người thử đánh giá.

Trong đồ án, MATLAB đóng vai nguồn tín hiệu có thể lặp lại. Nếu dùng micro ngay từ đầu, bạn có thể nghe thấy âm thanh rõ hơn nhưng rất khó biết giá trị sạch chính xác tại mẫu thứ 100. Khi tự tạo tín hiệu, bạn giữ được cả tín hiệu sạch lẫn đáp án sau lọc để kiểm tra từng mẫu.

```text
                              ┌──► MATLAB lọc xAdc ─────► y ──────┐
MATLAB tạo mã ADC 12-bit ──────┤                                   ├──► So sánh
                              └──► UART → STM32 lọc → UART ──────┘
```

| Phần mô phỏng trên PC | Phần cứng thật |
|---|---|
| Hai sóng hữu ích và hai loại nhiễu | Bo STM32F411CEU6 và IC CP2102 |
| Điện áp và ADC 12-bit | Giao tiếp USB và UART |
| Thiết kế hệ số và tính đáp án | Phép tính FIR bằng Cortex-M4F |
| Phân tích kết quả thu về | Kết quả mà chip gửi về |

**Giới hạn của phép thử.** Tài liệu gọi đây là HIL. Cụ thể, PC phát lại một chuỗi có sẵn để kiểm tra thuật toán chạy trên bộ xử lý thật, gần với Processor-in-the-Loop (PIL). Đầu ra không quyết định mẫu tiếp theo. Thử nghiệm này chưa kiểm tra ADC vật lý, nhiễu từ micro hay hoạt động vòng kín thời gian thực.

## 1.3. Năm khối và hai đường đi của dữ liệu

Hãy hình dung một kỳ thi. Khối 1 ra đề và giải mẫu. Khối 2 phát đề rồi chấm bài. Khối 3 chuyển thư. Khối 4 tự giải. Khối 5 là bảng điểm.

```text
                           ┌─ fir_coefficients.h → biên dịch → Flash STM32
1. Thongtinvotuyen.m ──────┤
                           └─ simulation_results.mat
                                        ↓
2. run_stm32_fir_usb.m ◄── USB ──► 3. CP2102 ◄── UART ──► 4. STM32
          ↓
5. Bảng CSV, biểu đồ và RMSE
```

### Khối 1 · MATLAB tạo đề, công thức và đáp án

**Việc 1 — Lấy 8.000 mẫu trong một giây.**

```matlab
fs = 8000;
duration = 1.0;
t = 0:1/fs:duration-1/fs;
```

Khoảng cách giữa hai mẫu là Ts = 1/8.000 giây = **125 µs**. Mẫu n nằm ở thời điểm n/fs. Trong cách ghi toán học, chỉ số bắt đầu từ 0. MATLAB lưu mẫu n trong phần tử thứ n+1.

| n | 0 | 1 | 2 | 3 | 4 | 8 | 100 | 7.999 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Thời điểm (ms) | 0 | 0,125 | 0,250 | 0,375 | 0,500 | 1 | 12,5 | 999,875 |

Tại đúng 1 giây đã là mẫu đầu của giây kế tiếp. Do đó ta dừng trước mốc ấy một bước. Tần số Nyquist bằng fs/2 = 4.000 Hz. Cả ba sóng sin đều nằm dưới mốc này. Riêng 2.000 Hz có bốn mẫu một chu kỳ.

**Việc 2 — Mô phỏng ADC 12-bit.**

ADC (*Analog-to-Digital Converter*) chuyển điện áp thành mã số. Với 12 bit ta có 2¹² = 4.096 mức, đánh số 0 đến 4.095. Theo quy ước quy đổi trong code, mỗi bước tương ứng khoảng 3,3/4.095 = 0,806 mV.

| Điện áp (V) | 0 | 0,825 | 1,65 | 2,475 | 3,3 |
|---|---:|---:|---:|---:|---:|
| Mã xấp xỉ | 0 | 1.024 | 2.048 | 3.071 | 4.095 |

Sóng sin có cả phần âm và dương trong khi ADC mô phỏng làm việc từ 0 đến 3,3 V. Ta chọn 1,65 V làm mốc biểu diễn giá trị 0 của tín hiệu. Một giá trị âm được biểu diễn bằng điện áp dưới 1,65 V.

```matlab
adcVref = 3.3;
adcMidVoltage = adcVref/2;
adcMaxCode = 4095;
inputPeakVoltage = 1.20;
voltsPerSignalUnit = inputPeakVoltage/max(abs(xIdeal));
inputVoltage = adcMidVoltage + voltsPerSignalUnit*xIdeal;
inputVoltage = min(max(inputVoltage, 0), adcVref);
adcCode = round(inputVoltage/adcVref*adcMaxCode);
quantizedVoltage = adcCode/adcMaxCode*adcVref;
xAdc = (quantizedVoltage-adcMidVoltage)/voltsPerSignalUnit;
```

Biên độ đỉnh cách mốc giữa tối đa 1,20 V. Điện áp nằm trong khoảng 0,45 đến 2,85 V, vẫn còn dự phòng ở hai đầu. Bước làm tròn làm mất một ít thông tin. MATLAB đổi mã ngược thành `xAdc` để cả hai bên lọc cùng dữ liệu đã lượng tử hóa.

Hệ số `voltsPerSignalUnit` phụ thuộc đỉnh của bản ghi. Nếu đổi dữ liệu và tính lại hệ số này, cần bảo đảm firmware dùng đúng hệ số mới, kể cả khi 51 tap không đổi.

**Việc 3 — Thiết kế và tự tính kết quả tham chiếu.**

```matlab
filterOrder = 50;
numTaps = filterOrder + 1;
fc = 1000;
b = fir1(filterOrder, fc/(fs/2), "low", hamming(numTaps), "scale");
y = filter(b, 1, xAdc);
```

`fir1` tạo 51 hệ số. Tần số chuẩn hóa bằng 1.000/4.000 = 0,25. `"low"` chọn thông thấp, `hamming` giảm dao động phụ do cắt ngắn đáp ứng lý tưởng và `"scale"` đặt độ lợi DC bằng 1. Trong `filter`, mẫu số bằng 1 nên không có hồi tiếp đầu ra.

Phân biệt ba đường tín hiệu rất dễ nhầm. `desired` là tín hiệu sạch trước khi thêm nhiễu. `xAdc` là tín hiệu nhiễu đã lượng tử hóa. `y` là kết quả tham chiếu sau lọc, có độ trễ và vẫn còn một ít nhiễu. So sánh STM32 với `y` để kiểm tra thuật toán.

**Việc 4 — Lưu kết quả cho hai nơi sử dụng.**

| Tệp | Nội dung | Được dùng ở đâu? |
|---|---|---|
| [fir_coefficients.h](../TTVT/Matlab/simulation_output/ket_qua_goc/fir_coefficients.h) | Hệ số float và hằng số quy đổi ADC | Đưa vào mã C khi biên dịch firmware |
| [simulation_results.mat](../TTVT/Matlab/simulation_output/simulation_results.mat) | `adcCode`, `xAdc`, `y`, `t`, `fs` cùng dữ liệu mô phỏng | Script kiểm thử đọc trên máy tính |

MATLAB còn xuất năm hình mô phỏng. Chương 2 hướng dẫn đọc lần lượt từng hình. Khối 1 chạy được khi chưa cắm bo.

### Khối 2 · MATLAB phát đề và chấm điểm

[run_stm32_fir_usb.m](../TTVT/Matlab/run_stm32_fir_usb.m) đọc tệp MAT, mở cổng COM tương ứng với bo ở 115.200 baud, truyền dữ liệu và so sánh. Tên có chữ USB do lịch sử dự án. Phía STM32 hiện dùng USART1.

| n | Đề gửi đi, mã ADC | Đáp án giữ trên PC |
|---:|---:|---:|
| 0 | 2.128 | 0,00006011 |
| 1 | 2.716 | 0,00049917 |
| 100 | 2.617 | 0,28339721 |

PC chỉ gửi mã ADC kèm thông tin gói. STM32 đã có công thức nhưng phải tự tính đáp án. Chia 8.000 mẫu thành từng nhóm 64 giúp quản lý bộ đệm và thứ tự. Có 8.000/64 = 125 gói, từ số 0 đến 124. Gói 0 chứa mẫu 0–63, gói 1 chứa 64–127 và gói 124 chứa 7.936–7.999.

| Trường | PC gửi xuống | STM32 trả về |
|---|---|---|
| Chữ ký, 4 byte | `FIR1` | `OUT1` |
| Sequence, 2 byte | Số thứ tự gói | Lặp lại số thứ tự để đối chiếu |
| Count, 1 byte | Số mẫu | Số kết quả |
| Dữ liệu gói đầy | 64 × 2 = 128 byte | 64 × 4 = 256 byte |
| Tổng | **135 byte** | **263 byte** |

Mã ADC 12-bit nằm vừa trong `uint16` không dấu. Kết quả có thể âm và có phần thập phân. Giao thức chọn nhân với 10.000, làm tròn và gửi bằng `int32` có dấu. Ví dụ 0,283397 × 10.000 = 2.833,97. Chip gửi 2.834, PC chia ngược được 0,2834.

```text
PC                                  STM32
   ─── FIR1, gói 0, 64 mẫu ───────►  Lọc mẫu 0–63
   ◄── OUT1, gói 0, 64 kết quả ───
   ─── FIR1, gói 1, 64 mẫu ───────►  Lọc tiếp mẫu 64–127
   ◄── OUT1, gói 1, 64 kết quả ───
                   …
   ─── FIR1, gói 124 ─────────────►  Lọc đến mẫu 7.999
   ◄── OUT1, gói 124 ─────────────
```

Cơ chế gửi rồi chờ (*Stop-and-Wait*) giúp hạn chế tràn bộ đệm. **64 là số mẫu một gói. 51 là số hệ số tham gia một phép lọc.** Hai con số phục vụ hai công việc độc lập.

### Khối 3 · Vì sao dùng bo ESP32 khi đã có STM32?

Trên bo DevKit có chip ESP32 và IC chuyển đổi CP2102. Nối EN với GND giữ ESP32 ở trạng thái reset để tránh phát dữ liệu trên đường nối chung. CP2102 vẫn làm việc, chuyển USB của PC thành UART mức logic 3,3 V và ngược lại. Windows hiển thị một cổng COM, chẳng hạn COM4. Số cổng tùy máy.

![Năm dây nối theo cấu hình của dự án](../KET_QUA_THUC_NGHIEM_MOI/so_do_noi_5_day.png)

| Dây | Hai đầu nối | Vai trò |
|---|---|---|
| 1 | EN ↔ GND trên ESP32 | Giữ ESP32 reset |
| 2 | GND ↔ GND | Chung mốc điện áp |
| 3 | VIN ↔ 5V | Cấp nguồn STM32 theo cấu hình bo này |
| 4 | TX0 ↔ PA9 | STM32 gửi lên PC |
| 5 | RX0 ↔ PA10 | STM32 nhận từ PC |

**Vì sao TX0 lại nối với PA9 cũng là TX?** Nhãn in trên bo lấy theo góc nhìn ESP32. Người thực sự giao tiếp với STM32 là CP2102. Lần theo hai chiều sẽ thấy đầu phát vẫn nối đầu thu.

```text
PC → USB → CP2102 TXD → lỗ RX0 → PA10 (STM32 RX)
PC ← USB ← CP2102 RXD ← lỗ TX0 ← PA9  (STM32 TX)
```

Với sơ đồ này, chỉ cấp nguồn qua Micro-USB của bo ESP32. Không đồng thời cắm USB-C của STM32. Phân biệt dây nguồn 5 V với tín hiệu UART 3,3 V.

### Khối 4 · STM32 tự tính FIR

[Firmware main_uart.c](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c) chạy trên STM32F411CEU6 Black Pill, nhân Cortex-M4F. FPU là bộ xử lý dấu phẩy động phần cứng giúp thực hiện các phép tính float32. Với cách tính trực tiếp, một mẫu cần 51 phép nhân và 50 phép cộng để ghép 51 tích. Một lượt có 408.000 phép nhân.

**Nhịp vận hành.** Thạch anh ngoài HSE 25 MHz qua PLL cho 25/25 × 192/2 = 96 MHz. Trong dự án, cấu hình này giúp giảm lỗi do trôi nhịp từng gặp với HSI. USART1 đặt BRR = 833, tốc độ thực xấp xỉ 115.246 baud, phía STM32 phát hai bit dừng.

| Con số | Đang đếm gì? |
|---|---|
| 96 MHz | Chu kỳ clock CPU mỗi giây |
| 8.000 Hz | Mẫu mỗi giây trên trục thời gian tín hiệu |
| 115.200 baud | Ký hiệu truyền trên UART mỗi giây |

Sau khi khởi tạo clock, firmware lặp lại năm bước sau.

1. Đọc chữ ký `FIR1`, số thứ tự và số mẫu hợp lệ từ 1 đến 64.
2. Khi `sequence == 0`, xóa lịch sử về 0 để lần chạy mới bắt đầu giống MATLAB. Nếu giữ dữ liệu cuối lần trước, các mẫu đầu lần sau có thể sai.
3. Đổi mã về điện áp bằng `V = adcCode × 3,3 / 4.095` rồi tính `x = (V − 1,65) / 0,777941577874` với hệ số của bản ghi này.
4. Cập nhật bộ đệm vòng `firHistory[51]` và tính tổng 51 tích bằng FPU. Bộ đệm vòng cho phép ghi đè ô cũ nhất rồi quay về đầu mảng.
5. Nhân kết quả với 10.000, làm tròn, đóng gói `OUT1`, gửi qua PA9 và đảo trạng thái LED PC13 báo hoạt động.

**Tại sao phải giữ lịch sử khi sang gói 1?** Ngay tại mẫu 64, ta cần tính y[64] = h[0]x[64] + h[1]x[63] + … + h[50]x[14]. Toàn bộ 50 mẫu trước đó nằm trong gói 0. Xóa lịch sử mỗi 64 mẫu sẽ làm bộ lọc khởi động lại liên tục.

### Theo chân mẫu đầu tiên từ đầu đến cuối

Lấy dòng n = 0 của [CSV thực nghiệm](../KET_QUA_THUC_NGHIEM_MOI/stm32_usb_results.csv). Dấu chấm trong bảng dưới đây là dấu thập phân như trong code.

| Bước | Điều xảy ra | Kết quả |
|---|---|---|
| 1 | MATLAB lấy mã đầu tiên | `2128` |
| 2 | Đổi thành hex rồi gửi byte thấp trước (Little-Endian) | `0x0850 → 50 08` |
| 3 | CP2102 chuyển USB sang UART, PA10 nhận dữ liệu | STM32 đọc đúng `2128` |
| 4 | Tính 2128 × 3.3 / 4095 | 1.714872 V |
| 5 | Trừ 1.65 rồi chia 0.777941577874 | x[0] ≈ 0.083389 |
| 6 | 50 mẫu quá khứ đều bằng 0, chỉ còn h[0]x[0] | 0.0007208276 × 0.083389 ≈ 0.0000601091 |
| 7 | Nhân 10000 rồi làm tròn | 0.601091 → 1, gửi `01 00 00 00` |
| 8 | MATLAB chia lại cho 10000 | 0.0001 |

Lấy 0,0001 trừ 0,0000601091 được **0,0000398909**. Phần chênh này xuất hiện ngay cả khi phép nhân FIR đúng vì đường truyền chỉ giữ bốn chữ số thập phân.

Ở n = 100, lịch sử đã đủ. Mã 2.617 được đổi thành x[100] ≈ 0,589939. Chip dùng x[100] đến x[50], cho kết quả truyền về 0,2834. MATLAB tính 0,2833972116. Chênh lệch chỉ khoảng 0,0000027884.

### Khối 5 · Đọc bảng điểm đúng cách

![Đối chiếu kết quả MATLAB và STM32](../KET_QUA_THUC_NGHIEM_MOI/06_doi_chieu_MATLAB_STM32.png)

Bảng CSV có 8.000 dòng dữ liệu. `Sample` là chỉ số, `ADC_Code` là mã đầu vào, `Input_xAdc` là giá trị quy đổi. Hai cột `STM32_Output` và `MATLAB_Output` đặt hai kết quả cạnh nhau. `Difference` bằng kết quả STM32 trừ kết quả MATLAB.

**Câu hỏi A — Bộ lọc giảm nhiễu tốt không?**

SNR (*Signal-to-Noise Ratio*) = 10 log₁₀(công suất tín hiệu hữu ích / công suất nhiễu). Với cùng đơn vị, có thể ước lượng công suất bằng trung bình bình phương mẫu. Vì MATLAB biết tín hiệu sạch, nó tách được nhiễu đầu vào bằng `xAdc − desired` rồi lọc riêng từng phần. Mã bỏ qua 51 mẫu đầu khi đánh giá để giảm ảnh hưởng khởi động.

Theo [simulation_metrics.csv](../TTVT/Matlab/simulation_output/ket_qua_goc/simulation_metrics.csv), SNR tăng từ 4,5378 lên 20,5448 dB. Lấy hiệu trước khi làm tròn cho 16,00694 dB, tức khoảng **16,01 dB**. Nếu trừ hai số hiển thị 20,54 và 4,54 thì ra 16,00 dB. Tỷ số công suất hữu ích trên nhiễu tăng khoảng 10^(16,00694/10) ≈ **39,9 lần**.

**Câu hỏi B — STM32 có tính khớp với MATLAB không?**

RMSE (*Root Mean Square Error*) là căn bậc hai của trung bình bình phương sai số. Nếu chỉ lấy trung bình sai số có dấu, một lỗi +0,1 và một lỗi −0,1 sẽ triệt tiêu. Bình phương trước khi lấy trung bình tránh được tình huống ấy.

```text
e[n] = ySTM32[n] − yMATLAB[n]
RMSE = √((e[0]² + e[1]² + … + e[7999]²) / 8000)
     = 0,0000288029023 < 0,0001  → đạt
```

**Vì sao RMSE không bằng 0?** MATLAB thường tính double 64-bit, trong khi chip tính float32. Ngoài ra, làm tròn đầu ra theo bước Δ = 0,0001 gây sai số tối đa Δ/2 = 0,00005 riêng ở bước này. Nếu sai số làm tròn phân bố gần đều thì RMS dự kiến là Δ/√12 ≈ 0,0000288675, rất gần số đo. Đây là bằng chứng kết quả khớp tốt trên bản ghi, chưa phải chứng minh mọi đầu vào đều đúng tuyệt đối.

| Chỉ số | So sánh | Mong muốn |
|---|---|---|
| SNR | Công suất hữu ích và nhiễu | Cao hơn sau lọc |
| RMSE | Đầu ra STM32 và đầu ra MATLAB cùng chỉ số | Gần 0 |

Một bộ lọc thiết kế kém vẫn có thể cho RMSE rất nhỏ nếu hai bên cùng thực hiện đúng bộ lọc đó. Vì thế cần xem cả hai chỉ số.

## 1.4. Vì sao một giây tín hiệu lại chạy mất khoảng sáu giây?

Một giây là độ dài bản ghi. Sáu giây là thời gian hệ thống cần để chuyển dữ liệu, xử lý và chờ phản hồi theo ước tính của cẩm nang.

| Hạng mục | Cách tính | Kết quả |
|---|---|---:|
| Gửi xuống | 125 × 135 | 16.875 byte |
| Gửi lên | 125 × 263 | 32.875 byte |
| Hai chiều | 16.875 + 32.875 | 49.750 byte ≈ 48,6 KiB |
| Truyền tuần tự | Giả sử 10 bit/byte đi và 11 bit/byte về, chia 115.200 | ≈ 4,60 s |
| Phần ngoài truyền và tính FIR | Cẩm nang ghi tổng khoảng 6,04 s. Script có pause(1.0) trước vòng gửi. Không có mốc đo riêng từng phần | Khoảng 1,4 s nếu tính trên cùng khoảng đo |
| Tính FIR | 8.000 × 9,74 µs (đo DWT hard-float thật, gồm quy đổi ADC + FIR + đóng gói) | ~0,078 s |

Một mẫu mới cách mẫu trước 125 µs trên trục tín hiệu. Số đo DWT hard-float thật đạt trung vị 9,74 µs/mẫu (934,6 chu kỳ/mẫu, tải đỉnh 7,79% ngân sách 125 µs/mẫu), nên riêng phần xử lý đủ thời gian. Tuy nhiên, dữ liệu đầu vào 8.000 × 2 = 16.000 byte/s đã vượt khả năng truyền khoảng 11.520 byte/s ở 115.200 baud, 10 bit/byte. Để xác nhận toàn hệ thống thời gian thực cần đo với nguồn lấy mẫu thực, Timer, ADC và cách vận chuyển dữ liệu phù hợp.

## 1.5. Lúc nào phải nạp lại chương trình?

**Pha thiết kế.** Chạy `Thongtinvotuyen.m` → xuất `fir_coefficients.h` → biên dịch cùng `main_uart.c` → tạo `TTVT_UART.bin` → nạp Flash. Thực hiện khi thiết kế ban đầu hoặc thay đổi thông số nhúng trong firmware.

**Pha kiểm thử.** Chạy `run_stm32_fir_usb.m` → đọc `simulation_results.mat` → gửi 125 gói → nhận 8.000 kết quả → tính RMSE và vẽ hình. Khi các hệ số và hằng số quy đổi vẫn khớp, có thể chạy lại nhiều lần mà không cần nạp lại.

## 1.6. Mười câu tự kiểm tra trước khi bảo vệ

1. **Đề tài làm gì?** Thiết kế FIR thông thấp bậc 50 bằng MATLAB, triển khai trên STM32 và đối chiếu kết quả trên cùng dữ liệu.
2. **Vì sao chọn thông thấp?** Hai thành phần cần giữ nằm thấp hơn nhiều so với nhiễu 2.000 Hz.
3. **MATLAB làm gì?** Tạo dữ liệu, thiết kế, tính tham chiếu, điều phối truyền nhận và đánh giá.
4. **ESP32 có lọc không?** ESP32 được giữ reset. IC CP2102 trên bo chuyển USB và UART.
5. **ADC thật đã chạy chưa?** ADC 12-bit đang được mô phỏng. Phép lọc được chip thật thực hiện.
6. **Bằng chứng STM32 tính đúng là gì?** Có 8.000 dòng đối chiếu, RMSE ≈ 2,88 × 10⁻⁵ dưới ngưỡng 10⁻⁴.
7. **Vì sao bậc 50 có 51 tap?** Một mẫu hiện tại cộng 50 mẫu trước.
8. **Sao còn nhiễu?** Nhiễu trắng trong dải thông vẫn được giữ lại.
9. **Vì sao tên file có USB?** Tên cũ từ bản USB CDC. Kiến trúc hiện tại dùng USB tới CP2102 rồi UART tới STM32.
10. **Giới hạn của kết quả?** Chưa đo ADC thật, đường analog hay toàn hệ thống lấy mẫu liên tục ở 8 kHz.

## 1.7. Bảng nhớ nhanh

| Nhóm | Điều cần nhớ |
|---|---|
| Tín hiệu | Giữ 250 và 600 Hz, giảm 2.000 Hz và nhiễu trắng ngoài dải |
| Lấy mẫu | 8.000 Hz, 125 µs/mẫu, ADC giả lập 0–4.095 |
| Bộ lọc | FIR Hamming bậc 50, 51 tap, cắt danh định 1.000 Hz |
| PC | Script thiết kế tạo .h và .mat, script kiểm thử chỉ cần dữ liệu .mat để phát đề và chấm |
| Phần cứng | CP2102 chuyển dữ liệu, STM32 tính FIR |
| Giao thức | FIR1 đi, OUT1 về, 125 lượt × 64 mẫu |
| Kết quả | SNR tăng khoảng 16 dB, RMSE ≈ 2,88 × 10⁻⁵ |

**Câu hỏi nối sang chương sau.** STM32 chỉ nhận một dãy số, không hề nhận nhãn “mẫu này là nhiễu”. Làm thế nào 51 phép nhân lại phân biệt được sóng 250 Hz và 2.000 Hz?

[Tiếp tục với Chương 2 · Bản chất bộ lọc FIR](02_Ban_chat_FIR.md)
