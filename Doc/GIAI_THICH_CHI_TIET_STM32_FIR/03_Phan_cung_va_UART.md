# Chương 3 · Một sợi cáp USB, hai bo mạch và đường đi của từng bit

[← Chương 2](02_Ban_chat_FIR.md) · [Chương 4 →](04_Firmware_va_thoi_gian_thuc.md) · [Cẩm nang gốc](../TONG_HOP_BAN_CHAT_VA_THUC_HANH_STM32_FIR.md)

**Thử đoán trước khi đọc.** Giữ chip ESP32 ở trạng thái reset thì tại sao máy tính vẫn nhìn thấy cổng COM? Vì đầu cáp USB nối tới IC CP2102. Chính IC này giao tiếp với PC. Việc ESP32 có chạy chương trình hay không là chuyện riêng.

## 3.1. Ba con chip đang làm gì?

Giả sử MATLAB muốn đưa mã ADC 2128 xuống STM32. Máy tính chưa thể đặt trực tiếp số 2128 lên chân PA10. Nó gửi hai byte dữ liệu xuống thiết bị USB. CP2102 nhận các byte rồi phát lần lượt từng bit dưới dạng mức điện áp UART. USART1 của STM32 ghép lại thành byte, chương trình C mới ghép hai byte thành 2128.

```text
Máy tính                   Bo ESP32 DevKit                  Black Pill
MATLAB ↔ cổng COM ↔ USB ↔ [ CP2102 ] ↔ UART 3,3 V ↔ [ USART1 | CPU | FPU ]
                              │                                    │
                     ESP32 được giữ reset                   Flash và SRAM
```

| Thành phần | Vai trò trong lần chạy FIR | Dấu hiệu dễ nhầm |
|---|---|---|
| CP2102 trên DevKit | Cầu nối USB và UART | Thấy COM chỉ xác nhận PC nhận được cầu nối |
| ESP32 | Được giữ reset qua EN–GND | Không có chương trình FIR chạy trên ESP32 |
| STM32F411CEU6 | Đọc mã ADC, tính FIR rồi trả kết quả | Cổng USB-C trên bo không tham gia đường dữ liệu này |

Bên trong STM32, **Flash** giữ chương trình và hệ số sau khi mất nguồn. **SRAM** giữ lịch sử mẫu, chỉ số ghi và các gói đang xử lý. **USART1** giao tiếp nối tiếp. **Cortex-M4F** chạy chương trình, FPU thực hiện phép tính số thực đơn chính xác. Theo [thông số STM32F411CE của ST](https://www.st.com/en/microcontrollers-microprocessors/stm32f411ce.html), chip hỗ trợ đến 100 MHz. Firmware dự án chọn 96 MHz.

### Vì sao bỏ đường USB trực tiếp trong lần thử này?

Cẩm nang ghi nhận lỗi nhận diện thiết bị và lỗi ghi khi thử USB DFU trực tiếp trên hệ thống trước đây. Dùng CP2102 cho phép tiếp tục nạp qua UART và kiểm thử bằng cổng COM. Những lỗi đó chưa đủ để kết luận mọi bo F411 đều có vấn đề với USB.

Phân biệt ba tên dễ lẫn. **DFU** là chế độ cập nhật firmware qua USB. **USB CDC** là cách firmware có thể xuất hiện như cổng nối tiếp ảo. **USB–UART** trong cấu hình hiện tại dùng một IC riêng để chuyển dữ liệu giữa hai giao diện. Tên [run_stm32_fir_usb.m](../TTVT/Matlab/run_stm32_fir_usb.m) và một số chú thích đầu file còn nhắc CDC. Với CP2102, giá trị baud thực sự có tác dụng trên đoạn UART.

## 3.2. Lần theo năm dây nối

![Sơ đồ nối dây của hai bo trong dự án](../KET_QUA_THUC_NGHIEM_MOI/so_do_noi_5_day.png)

**Nguồn theo đúng sơ đồ dự án.** Ngắt nguồn trước khi đổi dây. Chỉ cấp nguồn qua Micro-USB của DevKit khi có dây VIN–5V. Không cắm đồng thời USB-C của Black Pill. Nếu thay bo khác, kiểm tra lại sơ đồ chân và đường cấp nguồn của đúng phiên bản bo.

| Dây | Nối ở đâu? | Nếu thiếu thì điều gì có thể xảy ra? |
|---|---|---|
| 1 | EN ↔ GND ngay trên DevKit | ESP32 có thể khởi động, phát log và cùng điều khiển đường truyền |
| 2 | GND DevKit ↔ GND Black Pill | Hai bên thiếu mốc điện áp chung để hiểu mức 0 và 1 |
| 3 | VIN DevKit ↔ 5V Black Pill | Black Pill không được cấp nguồn theo đường này |
| 4 | TX0 DevKit ↔ PA9 Black Pill | PC có thể gửi được nhưng không thấy phản hồi |
| 5 | RX0 DevKit ↔ PA10 Black Pill | STM32 không nhận được yêu cầu |

**Vì sao cần cả hai dây GND?** Dây 1 đặt một chân điều khiển về mức thấp trên chính DevKit. Dây 2 nối mốc điện áp giữa hai bo. Dù cùng mang tên GND, hai dây đang hoàn thành hai việc khác nhau.

**5 V và 3,3 V khác nhau ở đâu?** 5 V đi vào chân cấp nguồn của Black Pill, qua mạch ổn áp trên bo. UART trong cấu hình này dùng mức logic 3,3 V. Không đưa dây nguồn 5 V vào PA9 hay PA10.

### TX nối TX mà vẫn đúng?

Hãy che tạm chữ TX0 và RX0 trên bo, chỉ nhìn hai IC thực sự đang truyền nhận.

```text
Chiều đi   CP2102 TXD ── lỗ RX0 ──► PA10 = USART1_RX
Chiều về   CP2102 RXD ◄── lỗ TX0 ── PA9  = USART1_TX
```

Nhãn trên bo được đặt theo hướng nhìn của ESP32. Lỗ RX0 vốn là nơi ESP32 nhận từ đầu phát của CP2102. Khi dùng lỗ đó nối sang PA10, chính PA10 nhận dữ liệu do CP2102 phát. Chiều về cũng tương tự. **Quy tắc đầu phát nối đầu thu vẫn được giữ nguyên.**

Đừng áp dụng cách nhìn nhãn này cho mọi module USB–UART rời. Nếu module ghi TXD theo chính cầu USB–UART, TXD sẽ nối trực tiếp tới RX của vi điều khiển.

## 3.3. Cùng hai chân PA9 và PA10, vì sao lúc nạp được, lúc lọc được?

Hãy hình dung bạn gọi cùng một số điện thoại nhưng tùy thời điểm sẽ có hai người nhấc máy. Trên STM32, cấu hình khởi động khi reset quyết định chương trình nào tiếp nhận dữ liệu.

| | Nạp firmware | Chạy kiểm thử |
|---|---|---|
| Phía PC | STM32CubeProgrammer | MATLAB |
| Phía STM32 | Bootloader do ST cài trong system memory | Chương trình FIR trong Flash |
| Cách vào theo bo dự án | Giữ BOOT0, nhấn rồi thả NRST, sau đó thả BOOT0 | Để BOOT0 thấp rồi reset |
| Thông tin trao đổi | Lệnh nạp, địa chỉ và dữ liệu chương trình | FIR1 và OUT1 |
| Định dạng | 115200, 8E1 theo giao thức nạp | PC mặc định 8N1, STM32 phát 8N2 |

**BOOT0** chọn đường khởi động trong cấu hình bo này. **NRST** yêu cầu chip khởi động lại. Nhấn reset không tự xóa chương trình trong Flash. Địa chỉ 0x08000000 là đầu vùng Flash ứng dụng ở dự án này.

Nếu chip đang nghe lệnh bootloader thì chuỗi FIR1 không có ý nghĩa với nó. Ngược lại, firmware đang tìm FIR1 cũng không xử lý lệnh nạp của CubeProgrammer. Đóng kết nối CubeProgrammer trước khi MATLAB mở cùng COM. [ST AN3155](https://www.st.com/resource/en/application_note/an3155-usart-protocol-used-in-the-stm32-bootloader-stmicroelectronics.pdf) mô tả bước đồng bộ 0x7F và parity chẵn của giao thức nạp.

**Dấu hiệu tại bo.** Khi chương trình FIR khởi động, PC13 được kéo thấp rồi cao hai lần, mỗi trạng thái khoảng 60 ms theo lệnh HAL. LED trên Black Pill này sáng khi chân ở mức thấp. Khi chạy, firmware đảo LED một lần mỗi khung hợp lệ trước khi gửi trả. Hai lần đảo mới tạo một chu kỳ sáng–tắt hoàn chỉnh. LED chỉ giúp biết chương trình đã đi tới đâu, không chứng minh phép lọc đúng.

## 3.4. Clock và câu chuyện bit cuối bị đổi

### HSI, HSE và PLL

- **HSI** là nguồn dao động RC bên trong chip, danh định 16 MHz.
- **HSE** dùng nguồn ngoài. Trên bo dự án, thạch anh là 25 MHz.
- **PLL** tạo các tần số cần dùng bằng các bước chia và nhân.

Trong [SystemClock_Config](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c#L220), đường ưu tiên là HSE.

```text
25 MHz ÷ 25 = 1 MHz
 1 MHz × 192 = 192 MHz
192 MHz ÷ 2 = 96 MHz  → SYSCLK → AHB /1 → APB2 /1 → USART1
                               └────────→ APB1 /2 → 48 MHz
```

PLLQ = 4 cũng cho một nhánh 48 MHz từ 192 MHz. Không dùng nhánh đó để tính baud USART1. Nếu cấu hình HSE thất bại, code còn thử HSI với PLLM = 16. Cả hai nhánh đều nhắm 96 MHz danh định. Muốn biết trên một lần khởi động cụ thể đã dùng nhánh nào thì cần đọc trạng thái clock hoặc đo trực tiếp.

### Tại sao BRR bằng 833?

BRR là thanh ghi đặt tốc độ. Với chế độ lấy mẫu UART 16 lần đang dùng, có thể tính trực tiếp giá trị mã hóa BRR bằng cách làm tròn PCLK2/baud.

```text
96.000.000 / 115.200 = 833,333…  → chọn 833
96.000.000 / 833 ≈ 115.246,10 baud
(115.246,10 / 115.200 − 1) × 100 ≈ +0,0400%
```

Đây là sai số do chọn bộ chia với clock danh định. Sai số thực của thạch anh và phía CP2102 còn có thể đóng góp thêm.

### Vì sao 0x54 thành 0xD4 là manh mối hữu ích?

```text
           b7 b6 b5 b4 b3 b2 b1 b0
0x54 (T)    0  1  0  1  0  1  0  0
0xD4        1  1  0  1  0  1  0  0
            ↑ chỉ bit 7 khác
```

Cẩm nang ghi nhận cả 0x55 → 0xD5 và 0x40 → 0xC0. Mỗi cặp khác đúng 0x80. UART phát bit thấp trước nên b7 nằm sát bit dừng mức 1. Nếu phía thu lấy mẫu b7 quá muộn, nó có thể đọc nhầm mức dừng. Đây là **một giả thuyết phù hợp với hiện tượng**. Chỉ từ ba cặp byte chưa thể xác định duy nhất nguyên nhân. Cấu hình HSE và hai bit dừng đã được dùng cho lần chạy thành công. Thêm bit dừng tăng khoảng nghỉ giữa byte, không thể tự sửa một b7 đã bị đọc sai.

## 3.5. Đọc một byte UART bằng mắt

UART là truyền nối tiếp không đồng bộ. Hai đầu thống nhất tốc độ và định dạng, không có dây clock riêng. Đường rỗi ở mức cao. Cạnh xuống của bit start giúp bên thu đặt lại mốc thời gian cho từng byte. Ở 115.200 baud, một bit dài khoảng 8,681 µs.

Thử lấy chữ F đầu gói FIR1. Mã ASCII là 0x46, viết theo thứ tự b7 đến b0 là 01000110. Khi phát, đọc từ phải sang trái theo thứ tự b0 đến b7.

```text
Rỗi | Start | b0 b1 b2 b3 b4 b5 b6 b7 | Stop
 1  |   0   |  0  1  1  0  0  0  1  0 |  1
```

| Ký hiệu | Cấu trúc một byte trên dây | Thời gian gần đúng |
|---|---|---:|
| 8N1 | 1 start + 8 dữ liệu + không parity + 1 stop | 86,81 µs |
| 8N2 | 1 start + 8 dữ liệu + không parity + 2 stop | 95,49 µs |
| 8E1 | 1 start + 8 dữ liệu + 1 parity chẵn + 1 stop | 95,49 µs |

Trong [script MATLAB](../TTVT/Matlab/run_stm32_fir_usb.m), lệnh `serialport(portName,115200,"Timeout",20)` không chỉ định riêng số bit dừng. Theo [tài liệu serialport của MathWorks](https://www.mathworks.com/help/matlab/ref/serialport.html), mặc định là 8 bit dữ liệu, không parity và 1 stop. Với firmware hiện tại, STM32 phát hai bit dừng. Phía PC có thể nhìn phần thời gian cao bổ sung như thời gian rỗi. Cần mô tả từng chiều riêng khi ước lượng thông lượng.

**Hai thứ tự cần tách biệt.** UART gửi bit thấp trước trong một byte. Little-Endian quy định thứ tự các byte của một số nhiều byte. Chẳng hạn 2128 = 0x0850 được đóng gói thành 50 08. Sau đó UART mới lần lượt phát các bit của 50 rồi các bit của 08.

## 3.6. Khi gặp lỗi, nên kiểm tra từ đâu?

| Quan sát | Kiểm tra đầu tiên | Chưa thể kết luận |
|---|---|---|
| PC không có COM | Cáp dữ liệu, nhận diện CP2102 và driver | FIR tính sai |
| Có COM nhưng không mở được | Đúng cổng chưa, ứng dụng khác còn giữ cổng không | STM32 đã nhận gói |
| Mở được COM nhưng không có OUT1 | Chế độ boot, LED khởi động, GND và hai chiều UART | Bộ hệ số có lỗi |
| Có byte nhưng sai chữ ký | Baud, định dạng, clock, xung đột đường truyền | Một linh kiện cụ thể đã hỏng |
| Khung đúng nhưng số lệch | Kiểm tra hệ số, quy đổi ADC, trạng thái và scale | Cần thay dây ngay |

**Tự kiểm tra.** Nếu tháo đường PA9 nhưng vẫn giữ PA10, PC có thể thấy COM không? Có. CP2102 vẫn kết nối PC. STM32 còn có thể nhận yêu cầu qua PA10, tính lọc và đảo LED. Nhưng đường phản hồi qua PA9 đã mất, vì vậy MATLAB không nhận được OUT1.

[Tiếp tục với Chương 4 · Từ thanh ghi UART đến 51 phép nhân](04_Firmware_va_thoi_gian_thuc.md)
