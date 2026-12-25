# Chương 4 · Đọc firmware C từ byte đầu tiên đến kết quả FIR

[← Chương 3](03_Phan_cung_va_UART.md) · [Chương 5 →](05_Truy_vet_mau_thuc_nghiem.md) · [Mở main_uart.c](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c) · [Mở script MATLAB](../TTVT/Matlab/run_stm32_fir_usb.m)

Một gói tới PA10 không mang theo nhãn kiểu dữ liệu của MATLAB. Với chương trình C, mọi thứ bắt đầu từ một byte. Chương này lần theo cách firmware biết byte nào thuộc tiêu đề, lúc nào đủ một gói và vì sao chip vẫn nhớ các mẫu ở gói trước.

## 4.0. Bản đồ đọc code

```text
main()
  ├─ Khởi tạo clock, GPIO, USART1, nháy LED và đọc bỏ dữ liệu tồn
  └─ Lặp mãi, đọc thanh ghi trạng thái SR
       └─ Có byte → đọc DR → FIR_FeedByte()
             └─ Đủ khung → FIR_ProcessAndReplyFrame()
                  ├─ Nếu sequence = 0, xóa lịch sử FIR
                  ├─ Lặp count lần
                  │    ├─ Ghép hai byte thành adcCode
                  │    ├─ FIR_ProcessSample() → một float
                  │    └─ Nhân 10.000, làm tròn, ghi bốn byte
                  └─ Đảo PC13 → UART1_SendBuffer()
             Sau khi trả lời → FIR_ResetParser() → đợi khung mới
```

Hãy đọc `main()` trước để biết trình tự gọi. Thứ tự định nghĩa hàm trong file C có thể khác thứ tự chúng chạy.

| Biến | Kiểu hoặc dung lượng dữ liệu | Được giữ trong bao lâu? |
|---|---|---|
| `requestBuffer` | 135 byte | Gói đang nhận |
| `responseBuffer` | 263 byte | Gói đang trả |
| `requestIndex` | uint32_t | Số byte đã ghép của gói hiện tại |
| `requestLength` | uint32_t | Độ dài cần chờ, biết sau byte thứ 7 |
| `firHistory` | 51 × 4 = 204 byte | Xuyên qua các gói trong một lượt |
| `firWriteIndex` | uint32_t | Vị trí ghi mẫu tiếp theo |
| `output` | float cục bộ | Khởi tạo về 0 cho mỗi mẫu |
| `fir_coefficients` | 51 số float hằng | Được biên dịch cùng firmware |

Riêng ba mảng dữ liệu ghi được chiếm 135 + 263 + 204 = **602 byte**, chưa kể biến khác, căn chỉnh và stack. Không cần giữ 8.000 mẫu trong SRAM để tính 8.000 đầu ra.

## 4.1. Từ mã ADC đến tín hiệu quanh 0

Đọc [FIR_ProcessSample](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c#L85) cùng [fir_coefficients.h](../TTVT/Matlab/simulation_output/ket_qua_goc/fir_coefficients.h).

```c
if (adcCode > FIR_ADC_MAX_CODE)
{
  adcCode = FIR_ADC_MAX_CODE;
}
voltage = ((float)adcCode * FIR_ADC_VREF_V) / (float)FIR_ADC_MAX_CODE;
input = (voltage - FIR_ADC_MID_V) / FIR_VOLTS_PER_SIGNAL_UNIT;
```

`uint16_t` chứa được 0–65.535, còn mã ADC hợp lệ chỉ từ 0 đến 4.095. Điều kiện đầu chặn các mã quá lớn ở 4.095. Việc chặn không khôi phục được một byte bị truyền sai. Vì biến không dấu, không cần kiểm tra giá trị âm.

**Bước đầu.** MATLAB biến x thành V = 1,65 + g × x để phù hợp dải điện áp ADC. Sau đó làm tròn V × 4.095 / 3,3 thành số nguyên. g của bản ghi này bằng 0,777941577874 V trên một đơn vị tín hiệu.

**Bước đảo.** Chip đổi mã thành V trước, bỏ 1,65 V rồi chia g để trả về cùng thang đo với `xAdc` trong MATLAB.

| Mã ADC | V quy đổi | Tín hiệu sau quy đổi, xấp xỉ |
|---:|---:|---:|
| 0 | 0 V | −2,1210 |
| 2.047 | 1,64960 V | −0,000518 |
| 2.048 | 1,65040 V | +0,000518 |
| 2.128 | 1,71487 V | +0,083389 |
| 4.095 | 3,3 V | +2,1210 |

Điểm giữa chính xác là 2.047,5 nên không có mã nguyên nào đại diện hoàn hảo cho 0 tín hiệu theo phép quy đổi này. Hai mã giữa nằm hai phía rất gần 0.

**Nếu quên trừ 1,65 thì sao?** Bộ lọc thông thấp giữ DC vì tổng hệ số bằng 1. Nếu vẫn chia cho g mà bỏ bước trừ, khi ổn định đầu ra sẽ bị nâng lên khoảng 1,65/g ≈ 2,121 đơn vị. Nếu đã trừ nhưng quên chia, biên độ sẽ còn khoảng 77,8% giá trị đúng. Hai lỗi tạo hai dấu hiệu khác nhau trên đồ thị.

Hậu tố `f` trong `3.3f` chỉ hằng số float. Ép kiểu và dùng hằng số float giữ phép tính ở độ chính xác đơn, phù hợp FPU của Cortex-M4F.

## 4.2. Bộ đệm vòng · Vì sao không phải dời 50 phần tử?

### Thử trước với năm ô

Muốn giữ năm mẫu mới nhất, có thể dịch bốn ô cũ khi mẫu mới tới. Cách trong firmware giữ nguyên các ô và chỉ thay đổi vị trí ghi. Đánh số ô từ 0 đến 4.

| Mẫu vừa ghi | Ô 0 | Ô 1 | Ô 2 | Ô 3 | Ô 4 | Lần sau ghi vào |
|---|---|---|---|---|---|---:|
| A | A | 0 | 0 | 0 | 0 | 1 |
| B | A | B | 0 | 0 | 0 | 2 |
| E, sau khi đã ghi C và D | A | B | C | D | E | 0 |
| F | F | B | C | D | E | 1 |
| G | F | G | C | D | E | 2 |

Sau khi ghi G, thứ tự ô trong RAM là F, G, C, D, E. Thứ tự cần cho tích chập là **G, F, E, D, C**. Ta đọc ô 1, 0, 4, 3, 2. Mẫu mới nhất luôn nhân h[0], dù nó đang nằm ở ô nào.

### Chuyển sang đúng 51 ô trong C

```c
firHistory[firWriteIndex] = input;
for (k = 0U; k < FIR_NUM_TAPS; ++k)
{
  uint32_t historyIndex = (firWriteIndex + FIR_NUM_TAPS - k) % FIR_NUM_TAPS;
  output += fir_coefficients[k] * firHistory[historyIndex];
}
firWriteIndex = (firWriteIndex + 1U) % FIR_NUM_TAPS;
return output;
```

- `%` lấy phần dư. Ví dụ 51 % 51 = 0, 52 % 51 = 1. Khi chạm cuối mảng, chỉ số tự quay về đầu.
- Cộng 51 trước khi trừ k giúp biểu thức không âm với k từ 0 đến 50. Điều này đặc biệt quan trọng khi biến có kiểu không dấu.
- `output += a*b` nghĩa là lấy tổng đang có cộng thêm tích mới. Tổng được khởi tạo bằng 0 ở mỗi lần gọi hàm.
- Chỉ số ghi tăng **sau** khi tính xong. Trong vòng lặp, nó vẫn trỏ tới mẫu vừa nhận.

Ví dụ lúc n = 52, chỉ số ghi là 52 % 51 = 1.

| k | Cách tính vị trí | Ô đọc | Dữ liệu |
|---:|---|---:|---|
| 0 | (1+51−0) % 51 | 1 | x[52] |
| 1 | (1+51−1) % 51 | 0 | x[51] |
| 2 | (1+51−2) % 51 | 50 | x[50] |
| 50 | (1+51−50) % 51 | 2 | x[2] |

Khi ghi x[52] vào ô 1, nó thay thế x[1]. Cửa sổ cần x[2] đến x[52] nên mẫu bị ghi đè đã hết tác dụng.

### Hai kiểu reset có hậu quả rất khác

`FIR_ResetParser()` đặt `requestIndex` và `requestLength` về 0 sau mỗi gói hoặc khi độ dài không hợp lệ. Hàm chỉ chuẩn bị nhận khung mới. Nó không xóa lịch sử số học.

```c
if (sequence == 0U)
{
  memset(firHistory, 0, sizeof(firHistory));
  firWriteIndex = 0U;
}
```

Khối trên xóa lịch sử và đặt lại vị trí ghi khi bắt đầu một lượt mới. Gói 1 bắt đầu tại n = 64. Nếu reset nhầm sau gói 0, mẫu này chỉ còn h[0]x[64] ≈ −0,000171 thay vì +0,497064. Chương 5 kiểm chứng bằng dữ liệu thật.

## 4.3. Khả năng thời gian thực · Cần tính gì và cần đo gì?

### Một mẫu có bao nhiêu thời gian?

Nếu sau này ADC lấy mẫu đều ở 8 kHz, hai lần có dữ liệu mới cách nhau 1/8.000 = 125 µs. Với CPU 96 MHz, thời gian này tương ứng 96.000.000/8.000 = **12.000 chu kỳ CPU**. Đó là ngân sách cho tất cả việc cần làm trong một khoảng mẫu nếu xử lý đồng bộ từng mẫu.

Vòng lặp C thực hiện 51 lần cập nhật tổng trên một mẫu, tức 408.000 lượt mỗi giây tín hiệu. Ngoài phép nhân cộng còn có đọc RAM, đọc hệ số, tính chỉ số, quy đổi ADC và điều khiển vòng lặp. Không thể coi một vòng lặp C là một chu kỳ.

### Có bằng chứng FPU được dùng không?

Cẩm nang ghi cấu hình biên dịch `-mcpu=cortex-m4 -mfpu=fpv4-sp-d16 -mfloat-abi=hard`. Ba cờ lần lượt chọn nhân Cortex-M4, tập lệnh FPU đơn chính xác và quy ước truyền tham số số thực qua thanh ghi phần cứng. Để kiểm tra phép toán trình biên dịch thực sự sinh ra, cần đọc mã máy. Trong [TTVT_UART.elf](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/TTVT_UART.elf), kiểm tra mã máy bằng công cụ ARM objdump cho thấy đoạn sau.

```text
080005ba    vdiv.f32   s13, s14, s9
080005c2    vdiv.f32   s13, s14, s11
080005e8    vfma.f32   s15, s13, s14
```

`vdiv.f32` là phép chia float32. `vfma.f32` tính tích rồi cộng vào thanh ghi tích lũy với một lần làm tròn kết quả gộp. Nếu mô phỏng bằng cách làm tròn cả tích trung gian trước khi cộng, kết quả có thể chênh rất nhỏ. Ở hai mẫu đặc biệt của Chương 5, mức chênh nhỏ ấy đủ làm thay đổi số nguyên gửi qua UART.

### Vì sao chưa thể tuyên bố cả hệ thống chạy trực tuyến 8 kHz?

Số đo thực tế bằng bộ đếm chu kỳ `DWT->CYCCNT` (trong `THUC_HANH_MO_RONG/Matlab/simulation_output/extensions/bench/summary.csv`, `96 MHz`) cho kết quả:
- **Hard-float (`-mfloat-abi=hard`)**: trung vị `59.816` chu kỳ/khối 64 mẫu (`934,6` chu kỳ/mẫu = **`9,74 µs/mẫu`**), cực đại `59.824` chu kỳ/khối (**tải đỉnh `7,79%`** quỹ `125 µs/mẫu`).
- **Soft-float (`-mfloat-abi=soft`)**: trung vị `365.903` chu kỳ/khối (**`59,55 µs/mẫu`**), cực đại `369.560` chu kỳ/khối (**tải đỉnh `48,12%`**) — FPU cứng nhanh gấp **`6,12×`**.

Vùng đo bao gồm cả quy đổi ADC, phép `% 51` lặp 51 lần/mẫu, làm tròn và xếp byte kết quả (không tính thời gian chờ UART). Riêng `bench_soft.csv`, khối 0 chỉ tốn `321.995` chu kỳ (~12% thấp hơn mức ổn định `~365.900`) vì `sequence == 0` xóa `firHistory` về `0` nên phép nhân-cộng với `0` ở soft-float nhanh hơn ở 50 mẫu đầu — do đó dùng trung vị là hợp lý. Để tối ưu thêm có thể thay `% 51` bằng dịch con trỏ hoặc dùng `arm_fir_f32()` của CMSIS-DSP.

Tính riêng giới hạn đường truyền đã đủ thấy vấn đề.

| Hạng mục | Phép tính | Thời gian |
|---|---|---:|
| 64 mẫu tín hiệu | 64 / 8.000 | 8 ms |
| Gửi 135 byte, 8N1 | 135 × 10 / 115.200 | 11,72 ms |
| Trả 263 byte, 8N2 | 263 × 11 / 115.200 | 25,11 ms |
| Một lượt tuần tự | 11,72 + 25,11 | ≈ 36,83 ms |
| 125 lượt | 125 × (1.350 + 2.893) / 115.200 | ≈ 4,60 s |

Một khối chỉ đại diện 8 ms tín hiệu, nhưng riêng truyền hai chiều mất hơn 36 ms. Script còn có `pause(1.0)` khi mở cổng và thời gian chờ từng lượt. Cẩm nang ghi lần chạy khoảng 6,04 giây. Không có mốc đo chi tiết để phân bổ chính xác phần thời gian còn lại.

**Kết luận cần bảo vệ.** Bài thử xác nhận kết quả tính trên dữ liệu phát lại. Để chứng minh thu ADC đều 8.000 mẫu/s cần kiểm thử nguồn lấy mẫu, Timer, ADC, lịch xử lý, bộ đệm và đường xuất dữ liệu. Giá trị `FIR_SAMPLE_RATE_HZ` trong header không tự tạo ra ngắt định kỳ.

## 4.4. Giao thức FIR1 / OUT1 và phép nhân 10.000

Xem khung như một dãy byte đánh địa chỉ từ 0. Bốn byte đầu giúp nhận biết loại gói, hai byte tiếp theo là số thứ tự và một byte chỉ số lượng mẫu.

| Offset từ 0 | Dữ liệu đi | Dữ liệu về |
|---|---|---|
| 0–3 | ASCII FIR1 | ASCII OUT1 |
| 4–5 | sequence, uint16 | Sao lại sequence |
| 6 | count từ 1 đến 64 | Sao lại count |
| Từ 7 | count số uint16 | count số int32 |
| Tổng byte | 7 + 2 × count | 7 + 4 × count |

Với 64 mẫu, gói đi dài 135 byte và gói về dài 263 byte. Nếu chỉ có 3 mẫu thì tương ứng 13 và 19 byte. Kích thước 64 là giới hạn mỗi gói trong giao thức này.

### Làm tròn số dương và âm

```c
float scaledFloat = filtered * FIR_SCALE;
if (scaledFloat >= 0.0f)
  scaled = (int32_t)(scaledFloat + 0.5f);
else
  scaled = (int32_t)(scaledFloat - 0.5f);
```

Ép kiểu số thực sang số nguyên trong miền biểu diễn sẽ bỏ phần lẻ về phía 0. Muốn làm tròn gần nhất, code cộng 0,5 cho số dương và trừ 0,5 cho số âm.

| Giá trị sau nhân | Trước khi ép kiểu | int32 | MATLAB chia 10.000 |
|---:|---:|---:|---:|
| 2.833,97 | 2.834,47 | 2.834 | 0,2834 |
| −5,1522 | −5,6522 | −5 | −0,0005 |
| −5,5 | −6,0 | −6 | −0,0006 |

Tại đúng nửa bước, code chọn phía xa 0. Số nguyên 1 truyền về có nghĩa 0,0001 đơn vị tín hiệu. Bước 0,0001 không phải bước điện áp của ADC.

## 4.5. Theo từng thanh ghi và từng hàm

### Chặng 1 · Khởi động và chọn chức năng chân

[main()](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c#L32) đặt VTOR tại 0x08000000 để trỏ bảng vector ngắt về ứng dụng, khởi tạo HAL và cấu hình lại clock. Sau đó gọi hàm cấu hình GPIO và USART1. PC13 làm đầu ra LED. PA9 và PA10 chọn chức năng thay thế AF7 để phần cứng USART1 điều khiển.

```c
USART1->CR1 = 0U;
USART1->CR2 = USART_CR2_STOP_1;
USART1->CR3 = 0U;
USART1->BRR = 833U;
USART1->CR1 = USART_CR1_UE | USART_CR1_TE | USART_CR1_RE;
```

CR1 cuối bật ngoại vi (UE), phát (TE) và nhận (RE). CR2 chọn hai bit dừng. Tên STOP_1 là tên bit số 1 của trường STOP, không có nghĩa chọn một bit dừng. CR3 bằng 0 ở đây không bật DMA hay bắt tay RTS/CTS. BRR đặt bộ chia đã giải thích ở Chương 3.

### Chặng 2 · Đọc một byte

Vòng `while (1)` đọc SR liên tục. Đây là polling, tức CPU tự hỏi ngoại vi có dữ liệu chưa. Khi RXNE bật, code đọc DR và lấy tám bit thấp bằng `& 0xFFU`.

| Cờ | Ý nghĩa |
|---|---|
| RXNE | Có dữ liệu nhận chưa đọc |
| ORE | Dữ liệu mới tới trước khi dữ liệu cũ được lấy kịp |
| FE | Lỗi khung, chẳng hạn không thấy mức dừng mong đợi |
| NE | Phát hiện nhiễu |
| PE | Lỗi parity khi kiểm tra parity được bật |
| TXE | Thanh ghi dữ liệu phát có thể nhận byte tiếp theo |
| TC | Đã hoàn tất truyền, kể cả phần cuối trên đường dây |

Chi tiết dễ bỏ qua trong code thật. Khi có cờ lỗi (`ORE | FE | NE | PE`), chương trình đọc DR sau SR. Nếu SR đồng thời báo RXNE, byte `dummy` vẫn được đưa vào `FIR_FeedByte`. Ở hướng cải tiến, nên **bỏ byte lỗi và gọi `FIR_ResetParser()`** để tránh nhiễm dữ liệu rác vào khung. Không có bộ đếm lỗi UART được gửi cho MATLAB trong giao thức hiện tại.

### Chặng 3 · Ghép từng byte thành gói

[FIR_FeedByte](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c#L161) so khớp F, I, R, 1. Nếu đang chờ I lại gặp F, nó giữ F mới làm ký tự đầu cho lần thử sau. Ví dụ chuỗi `X F F I R 1` vẫn có thể đồng bộ ở chữ F thứ hai.

Khi đủ 7 byte, đọc count. Nếu bằng 0 hoặc lớn hơn 64 thì đặt lại bộ ghép khung. Nếu hợp lệ, tính chiều dài dự kiến. Khi đủ đúng số byte, gọi hàm xử lý. Firmware sao lại sequence và count. Phía MATLAB kiểm tra cả OUT1, sequence và count trước khi đọc thân phản hồi.

**Giới hạn kiểm tra.** Firmware không tự kiểm tra sequence phải tăng liên tiếp, chưa có **inter-byte timeout** (nếu mất byte giữa gói `requestIndex` có thể bị kẹt), giao thức chưa có CRC cho dữ liệu và không tự gửi lại khi lỗi. Tiêu đề đúng chưa đủ chứng minh từng bit dữ liệu đúng. Đối chiếu đầu ra với MATLAB bổ sung một phép kiểm tra độc lập.

### Chặng 4 · Gửi phản hồi

[UART1_SendBuffer](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c#L206) chờ TXE rồi ghi một byte vào DR. Sau byte cuối, hàm chờ TC (cả hai vòng chờ đều là **blocking không timeout**). Có thể hình dung TXE là chỗ đặt byte mới đã trống, còn TC là byte cuối đã ra hết khỏi đường truyền.

Trong lúc đợi phát, vòng chính chưa quay lại lấy gói mới. Việc MATLAB chờ phản hồi trước khi gửi tiếp giúp hai phía làm việc tuần tự.

## 4.6. Tự đọc một khung HEX

Các byte dưới đây được dựng lại từ cấu trúc gói và bốn dòng đầu [CSV thực nghiệm](../KET_QUA_THUC_NGHIEM_MOI/stm32_usb_results.csv). Dấu … biểu diễn 60 mẫu còn lại, không phải byte trên dây.

```text
FIR1   46 49 52 31 | 00 00 | 40 | 50 08 | 9C 0A | 0D 09 | 5D 09 | …
OUT1   4F 55 54 31 | 00 00 | 40 | 01 00 00 00 | 05 00 00 00 |
                                 01 00 00 00 | FB FF FF FF | …
```

`40` là hex 0x40 = 64 thập phân. Hai byte `50 08` có byte thấp 0x50 = 80 và byte cao 0x08 = 8. Ghép bằng 80 + 8 × 256 = 2.128. Trong C, `high << 8` dịch byte cao sang trái 8 bit, phép OR ghép với byte thấp.

| n | Hai byte ADC | Mã | Bốn byte kết quả | int32 | Sau chia |
|---:|---|---:|---|---:|---:|
| 0 | 50 08 | 2.128 | 01 00 00 00 | 1 | 0,0001 |
| 1 | 9C 0A | 2.716 | 05 00 00 00 | 5 | 0,0005 |
| 2 | 0D 09 | 2.317 | 01 00 00 00 | 1 | 0,0001 |
| 3 | 5D 09 | 2.397 | FB FF FF FF | −5 | −0,0005 |

**Vì sao FB FF FF FF là −5?** Ghép lại được 0xFFFFFFFB. Số +5 dạng 32 bit là 0x00000005. Đảo toàn bộ bit được 0xFFFFFFFA, cộng 1 thành 0xFFFFFFFB. Đó là biểu diễn bù hai của −5. Đọc nhầm thành uint32 sẽ được 4.294.967.291. Vì thế MATLAB dùng `typecast(...,"int32")` để diễn giải đúng bốn byte trước khi chia 10.000.

## 4.7. Tự kiểm tra

1. **Gói có count = 10 thì chờ bao nhiêu byte?** Nhận 27 byte và trả 47 byte.
2. **Đổi số mẫu mỗi gói từ 64 xuống 32 thì cần đổi 51 tap không?** Không. Gói quyết định cách vận chuyển, tap quyết định phép lọc. Vẫn phải giữ lịch sử qua gói.
3. **Mỗi mẫu có phải xóa output không?** Có, tổng mới bắt đầu bằng 0. Lịch sử thì giữ.
4. **Tại sao không thấy code gọi FFT?** Chip thực hiện tích chập miền thời gian. FFT dùng trên PC để quan sát phổ.
5. **Có FPU thì chắc chắn chạy kịp không?** FPU giúp tính nhanh. Cần đo toàn đường xử lý và đối chiếu ngân sách thời gian.
6. **Tại sao n = 64 là mẫu tốt để tìm lỗi?** Đó là lần đầu đổi gói. Nó giúp phân biệt lỗi mất lịch sử với lỗi tính hệ số.

[Tiếp tục với Chương 5 · Truy vết bằng số thật](05_Truy_vet_mau_thuc_nghiem.md)
