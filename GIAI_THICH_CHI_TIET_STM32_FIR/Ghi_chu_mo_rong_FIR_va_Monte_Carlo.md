# Ghi chú mở rộng FIR trên STM32 và kế hoạch thực hành Monte Carlo

[Hướng dẫn thực hành từng bước](../DE_XUAT_CAI_THIEN_VA_MO_RONG.md) · [Chương 2 về FIR](02_Ban_chat_FIR.md) · [Chương 4 về firmware](04_Firmware_va_thoi_gian_thuc.md) · [Chương 5 về dữ liệu thật](05_Truy_vet_mau_thuc_nghiem.md)

**Khi quay lại thực hành**, hãy bắt đầu bằng [ba câu hỏi về bộ lọc](#hoi-dap), sau đó xem [ví dụ tạo dữ liệu ngẫu nhiên](#vi-du) và [danh sách việc cần làm](#thuc-hanh). Phần đầu giải thích vì sao mỗi phép thử đáng thực hiện. File đề xuất đi kèm chứa các lệnh build, nạp, đo và khôi phục firmware.

> **Phân biệt kết quả đã có và kế hoạch.** Đã có bản ghi STM32 gốc 8.000 mẫu, kết quả MATLAB so sánh thiết kế, **số đo DWT trên bo** (hard/soft), **Monte Carlo** (`300` lượt sim + `15` lượt HIL), **Doppler** (sim + HIL) và **BPSK** (sim + HIL) trong `THUC_HANH_MO_RONG/Matlab/simulation_output/extensions/`. Chỉ riêng phép thu **`ADC1 + TIM3 + DMA` vật lý** là chưa đo trên bo. Theo **Phương án 1**, báo cáo chính tập trung vào **Bài gốc + So sánh 7 thiết kế + Monte Carlo + DWT** (loại Doppler và BPSK khỏi báo cáo chính vì giới hạn mô hình băng gốc).

## 1. Đồ án đã chứng minh được gì?

MATLAB tạo hai sóng hữu ích 250 Hz và 600 Hz, cộng tone 2.000 Hz cùng nhiễu trắng, rồi mô phỏng ADC 12-bit. Mã ADC đi qua CP2102 và UART xuống STM32F411. Chip tự tính FIR rồi trả kết quả để MATLAB so sánh từng mẫu.

| Mốc đối chiếu | Giá trị | Ý nghĩa |
|---|---:|---|
| Tần số lấy mẫu | 8.000 Hz | 125 µs giữa hai mẫu trên trục tín hiệu |
| FIR Hamming | Bậc 50, 51 tap | Cắt danh định 1.000 Hz, trễ 25 mẫu = 3,125 ms |
| SNR mô phỏng | 4,54 → 20,54 dB | Tăng 16,01 dB khi lấy hiệu trước khi làm tròn |
| Suy hao tại 2.000 Hz | 60,95 dB | Khả năng giảm riêng tone này ở trạng thái ổn định |
| RMSE STM32 so với MATLAB | 2,88 × 10⁻⁵ | Đạt ngưỡng 10⁻⁴ trên 8.000 mẫu gốc |

Nguồn số liệu gồm [bảng mô phỏng](../TTVT/Matlab/simulation_output/ket_qua_goc/simulation_metrics.csv) và [bản ghi phần cứng](../KET_QUA_THUC_NGHIEM_MOI/stm32_usb_results.csv). SNR đánh giá chất lượng tín hiệu. RMSE đánh giá hai cách thực hiện cùng phép lọc có khớp nhau hay không. Một bộ lọc không phù hợp với tín hiệu vẫn có thể cho RMSE rất nhỏ nếu cả hai bên tính giống nhau.

## 2. Năm hướng đề xuất giải quyết vấn đề gì?

| Câu hỏi cần trả lời | Cách kiểm tra | Bằng chứng cần thu |
|---|---|---|
| Vì sao chọn FIR Hamming bậc 50? | Thay từng yếu tố thiết kế trên cùng dữ liệu | Gợn, suy hao, trễ, số phép tính |
| Chip lọc nhanh đến mức nào? | Đếm chu kỳ DWT trên hai bản hard và soft | Chu kỳ/khối, µs/mẫu, tải CPU |
| Nếu tần số thu bị dịch thì sao? | Quét độ lệch tần và quan sát phổ | SNR và tổn hao tín hiệu hữu ích |
| Lọc có giúp đọc đúng bit hơn không? | Truyền BPSK băng gốc và đếm lỗi | Số bit sai trên cùng số bit chấm |
| Chip có tự thu điện áp và xử lý kịp không? | Dùng ADC1, TIM3 và DMA | Nhịp lấy mẫu, lỗi mất khối, tín hiệu và kết quả thật |

### 2.1. Chứng minh lựa chọn bộ lọc

Giữ nguyên dữ liệu và chỉ đổi một yếu tố mỗi lần. Khi so cửa sổ, giữ bậc 50. Khi so bậc, giữ Hamming. Dùng cùng mép đánh giá 800 và 1.200 Hz. Như vậy, kết quả không bị lẫn với thay đổi của chuỗi nhiễu.

[Code compare_filters.m](../THUC_HANH_MO_RONG/Matlab/compare_filters.m) · [Bảng đủ bảy thiết kế](../THUC_HANH_MO_RONG/ket_qua_tham_khao/compare/filter_comparison_metrics.csv)

| Cửa sổ bậc 50 | Gợn dải thông p-p | Suy hao nhỏ nhất trong dải chắn | Suy hao tại 2.000 Hz |
|---|---:|---:|---:|
| Chữ nhật | 0,883 dB | 23,32 dB | 37,48 dB |
| Hann | 0,420 dB | 27,71 dB | 75,29 dB |
| Hamming | **0,314 dB** | **29,76 dB** | 60,95 dB |
| Blackman | 0,796 dB | 21,17 dB | **85,63 dB** |

![So sánh các cửa sổ](../THUC_HANH_MO_RONG/ket_qua_tham_khao/compare/compare_windows.png)

Nếu chỉ hỏi “cửa sổ nào giảm mạnh nhất đúng 2.000 Hz?”, Blackman thắng trong bốn thiết kế. Nếu chưa biết nhiễu sẽ nằm ở đâu từ 1.200 Hz trở lên, hãy nhìn vị trí yếu nhất của mỗi bộ lọc. Hamming có mức suy hao tối thiểu tốt nhất trong nhóm, đồng thời gợn dải thông nhỏ nhất.

| Hamming | Bậc 20 | Bậc 50 | Bậc 100 |
|---|---:|---:|---:|
| Số tap | 21 | 51 | 101 |
| Gợn p-p (dB) | 2,468 | 0,314 | 0,020 |
| Suy hao tối thiểu dải chắn (dB) | 12,28 | 29,76 | 56,18 |
| Suy hao tại 2.000 Hz (dB) | 49,86 | 60,95 | 66,19 |
| Trễ nhóm (ms) | 1,25 | 3,125 | 6,25 |
| Phép nhân mỗi giây tín hiệu, tính trực tiếp | 168.000 | 408.000 | 808.000 |

![So sánh ba bậc Hamming](../THUC_HANH_MO_RONG/ket_qua_tham_khao/compare/compare_orders.png)

**Ví dụ chọn theo yêu cầu.** Nếu đặt trễ ≤ 4 ms, gợn ≤ 0,5 dB và suy hao tối thiểu ≥ 25 dB, trong ba bậc trên chỉ bậc 50 đạt cả ba. Bậc 20 trễ thấp nhưng gợn lớn. Bậc 100 lọc tốt hơn nhưng trễ quá mức giả định. Ba giới hạn này chỉ dùng để minh họa cách quyết định.

**FIR và IIR.** Butterworth bậc 6 trễ khoảng 4,81 mẫu ở 250 Hz và 5,77 mẫu ở 600 Hz. FIR trễ 25 mẫu ở cả hai. IIR có lợi thế về độ trễ trong phép so này. FIR giữ cùng độ dịch thời gian cho các thành phần trong dải thông, phù hợp khi cần bảo toàn hình dạng tổng hợp. Cùng tần số cắt danh định chưa bảo đảm hai thiết kế có cùng đáp ứng biên độ.

![Trễ nhóm FIR và IIR](../THUC_HANH_MO_RONG/ket_qua_tham_khao/compare/compare_fir_vs_iir_groupdelay.png)

### 2.2. Đo tốc độ tính thật bằng DWT

Một kết quả đúng nhưng đến quá muộn vẫn có thể làm hệ thống mất mẫu. Tại 8 kHz, mỗi mẫu có ngân sách 125 µs. Với CPU 96 MHz, ngân sách là 12.000 chu kỳ/mẫu hoặc 768.000 chu kỳ cho 64 mẫu.

Bộ đếm `DWT->CYCCNT` tăng theo chu kỳ CPU khi được bật. Đọc trước và sau đoạn cần đo rồi lấy hiệu ΔC. Nếu đo 64 mẫu ở 96 MHz thì có thể tính nhanh như sau.

```text
Chu kỳ/mẫu         = ΔC / 64
Thời gian (µs/mẫu) = ΔC / 64 / 96
Tải tại 8 kHz (%)  = 100 × ΔC / 768.000
```

Ví dụ **giả định** ΔC = 24.576 cho 384 chu kỳ/mẫu, tức 4 µs và 3,2% ngân sách. **Số đo DWT thực tế** trên STM32F411 (bao gồm quy đổi ADC, `% 51`, làm tròn và đóng gói byte, không tính chờ UART) đạt:
- **Hard-float**: trung vị `59.816` chu kỳ/khối (`934,6` chu kỳ/mẫu = **`9,74 µs/mẫu`**), cực đại `59.824` chu kỳ/khối (**tải đỉnh `7,79%`**).
- **Soft-float**: trung vị `365.903` chu kỳ/khối (**`59,55 µs/mẫu`**), cực đại `369.560` chu kỳ/khối (**tải đỉnh `48,12%`**) — nhanh gấp **`6,12×`**.

Nếu xử lý trung bình 150 µs/mẫu trong thời gian dài, dữ liệu tới nhanh hơn tốc độ xử lý và có thể đầy bộ đệm.

- **Hard-float** dùng phần cứng FPU. **Soft-float** dùng các phép toán phần mềm. Giữ nguyên CPU, dữ liệu, thuật toán, clock và tối ưu, chỉ đổi cấu hình tính số thực.
- Mẫu đo trong Mục 3 của file đề xuất bao gồm giải mã ADC, FIR và đóng gói kết quả, không tính thời gian chờ UART. Muốn đo riêng FIR cần thu hẹp vị trí đặt bộ đếm.
- Ghi min, trung vị và max của 125 khối mỗi bản. Hệ số tăng tốc = trung vị soft / trung vị hard. Kiểm tra cả RMSE. Để đánh giá trễ hạn, xem khối lâu nhất.
- Bản đo trả 267 byte thay vì 263 byte. Dùng [fir_extension_run.m](../THUC_HANH_MO_RONG/Matlab/fir_extension_run.m) với đối số thứ tư `true`. Khôi phục firmware chuẩn trước các bài HIL khác.

### 2.3. Khảo sát dịch tần Doppler

Ví dụ dễ hình dung là tiếng còi xe thay đổi độ cao khi xe tiến đến hoặc đi xa. Trong vô tuyến, chuyển động tương đối cũng có thể làm lệch tần số thu. Với vận tốc nhỏ so với tốc độ ánh sáng, độ dịch gần đúng là **fd = (v/c) × fRF × cos(θ)**. Ở đây v tính bằng m/s, c ≈ 3 × 10⁸ m/s, θ xác định phần vận tốc theo phương truyền và quy ước dấu.

Với sóng mang 2,4 GHz và chuyển động dọc đường truyền, 45, 90, 135, 180 và 225 km/h tương ứng độ lớn dịch tần 100, 200, 300, 400 và 500 Hz. Phân biệt sóng mang 2,4 GHz với tần số cắt FIR băng gốc 1.000 Hz.

[Test Doppler](../THUC_HANH_MO_RONG/Matlab/test_doppler_impact.m) · [CSV 11 mốc](../THUC_HANH_MO_RONG/ket_qua_tham_khao/doppler/sim/doppler_impact_metrics.csv) · [Phổ ba mốc](../THUC_HANH_MO_RONG/ket_qua_tham_khao/doppler/sim/08_pho_tin_hieu_co_doppler.png)

| fd | SNR sau lọc | Tổn hao công suất hữu ích | Điều cần chú ý |
|---:|---:|---:|---|
| −1.000 Hz | 10,56 dB | 0,038 dB | Nhiễu 2.000 Hz xuống đúng 1.000 Hz, chỉ còn suy hao khoảng 6 dB |
| −800 Hz | 20,39 dB | −0,012 dB | Nhiễu còn 1.200 Hz |
| 0 Hz | 20,54 dB | −0,004 dB | Tái lập kết quả gốc |
| +200 Hz | 20,50 dB | 0,042 dB | Sóng 600 Hz lên mép dải thông 800 Hz |
| +400 Hz | 19,95 dB | 0,590 dB | Hai sóng lên 650 và 1.000 Hz, sóng thứ hai còn khoảng nửa biên độ |
| +500 Hz | 19,69 dB | 0,846 dB | Sóng thứ hai lên 1.100 Hz, suy giảm rõ hơn |

![SNR và tổn hao theo độ lệch tần](../THUC_HANH_MO_RONG/ket_qua_tham_khao/doppler/sim/07_tac_dong_doppler_SNR.png)

SNR vẫn gần 20 dB ở +500 Hz nhưng một phần tín hiệu đã mất. Do đó cần theo dõi cả tổn hao hữu ích, tốt hơn nữa là đo từng tone khi một thành phần yếu bị che bởi thành phần mạnh. Tổn hao âm rất nhỏ có thể đến từ độ lợi hơi lớn hơn 1.

Đây là mô hình dịch cùng độ lệch cho các tone thực. Giữ dấu tần số trong hàm sin. Riêng tại −600 Hz, tone 600 Hz pha đầu 0 trở thành sin(0) ngay ở đầu vào. Bài thử chưa mô tả đầy đủ tín hiệu I/Q hay kênh đa đường với nhiều độ dịch khác nhau.

Ba hướng xử lý có thể thử tiếp gồm chừa dải bảo vệ cho độ dịch dự kiến, ước lượng và bù lệch tần trước FIR bằng pilot hoặc preamble, và nghiên cứu LMS/NLMS khi có tham chiếu phù hợp. Bộ lọc thích nghi không mặc nhiên thay được khối đồng bộ tần số.

### 2.4. BPSK và BER · Sóng sạch hơn có giúp đọc đúng bit?

Trong mô hình BPSK băng gốc, bit 1 ánh xạ thành +1 và bit 0 thành −1. Bộ quyết định đọc 1 nếu mẫu ≥ 0, còn lại đọc 0. Khi tín hiệu +1 gặp nhiễu −1,4 thì mẫu thu là −0,4 và quyết định sai. Lọc trước bước quyết định có thể giảm số lần vượt nhầm ngưỡng.

**BER = số bit sai / số bit được chấm.** Chẳng hạn, trong 1.000 bit, nếu giảm từ 100 lỗi xuống 5 lỗi thì BER giảm từ 10% xuống 0,5%.

[Script BPSK](../THUC_HANH_MO_RONG/Matlab/test_bpsk_ber_stm32.m) · [CSV mô phỏng](../THUC_HANH_MO_RONG/ket_qua_tham_khao/bpsk/sim/bpsk_ber.csv)

Trong bài thử, biên độ sau ánh xạ là 0,16 để chừa khoảng cho nhiễu. Mỗi bit chiếm 8 mẫu tại 8 kHz. Với bit MATLAB thứ k, so dấu ở i = (k−1) × 8 + 5 trước lọc và i+25 sau lọc. Bỏ bốn bit mỗi đầu để tránh quá độ và thiếu đuôi, còn 992 bit trên tổng số 1.000. Eb/N0 là tỷ số năng lượng mỗi bit trên mật độ phổ công suất nhiễu. Tone 2.000 Hz được cộng riêng.

| Eb/N0 | Lỗi trước | Lỗi sau FIR MATLAB | BER sau lọc |
|---:|---:|---:|---:|
| 0 dB | 343 | 90 | 9,07% |
| 2 dB | 326 | 54 | 5,44% |
| 4 dB | 297 | 25 | 2,52% |
| 6 dB | 288 | 8 | 0,81% |
| 8 dB | 284 | 1 | 0,10% |
| 10 dB | 287 | 0 | 0 lỗi quan sát được |
| 12 dB | 291 | 0 | 0 lỗi quan sát được |

![Kết quả BPSK mô phỏng](../THUC_HANH_MO_RONG/ket_qua_tham_khao/bpsk/sim/09_bpsk_ber.png)

Ở 6 dB, BER giảm từ 29,03% xuống 0,81%, số lỗi giảm 36 lần. Không có lỗi trong 992 bit chưa chứng minh BER thật bằng 0. Trên đồ thị log, giá trị 0 được đặt ở 0,5/992 chỉ để hiển thị. Kết quả áp dụng cho cách lấy một mẫu mỗi bit và tone cố định này. Một bộ thu tích phân đủ tám mẫu có thể tự triệt hai chu kỳ nhiễu 2.000 Hz.

### 2.5. Từ ADC mô phỏng sang điện áp thật

Hiện PC tạo mã ADC. Khi thử analog, đường đi sẽ là nguồn tín hiệu hoặc micro có tiền khuếch đại → mạch chỉnh mức và chống chồng phổ → PA0/ADC1 → DMA → SRAM → FIR.

- **TIM3** phát sự kiện lấy mẫu mỗi 125 µs. Với clock timer 96 MHz, PSC = 119 và ARR = 99 cho 96.000.000 / (120 × 100) = 8.000 Hz.
- **ADC1** đổi điện áp thành mã 0–4.095. Theo phép quy đổi dự án, 1,65 V xấp xỉ mã 2.048 khi Vref = 3,3 V.
- **DMA** ghi 128 mẫu vào RAM theo vòng. Khi 64 mẫu đầu đầy, CPU có 8 ms để xử lý nửa này trong lúc DMA ghi nửa kia. Giữ lịch sử FIR qua hai nửa.
- **Kiểm tra trước khi nối PA0.** Đo điện áp thực tế, bảo đảm nằm trong 0 đến VREF+ có dự phòng. Không nối trực tiếp sóng có phần âm. Với cấu hình VIN–5V của dự án, chỉ cấp nguồn qua Micro-USB DevKit, không cấp đồng thời qua USB-C Black Pill.
- **Kiểm tra chạy thật.** Thử thu 512 mẫu, xem số khối, lỗi DMA/ADC và so FIR với MATLAB trên cùng mã vừa đo. Một phản hồi 263 byte ở 115.200 baud 8N2 cần khoảng 25,1 ms, dài hơn 8 ms giữa các khối. Vì vậy nên dừng thu rồi truyền bản ghi thử. Muốn xác nhận hoạt động liên tục cần đo lâu hơn, kiểm tra nhịp và số khối bị lỡ.

<a id="hoi-dap"></a>

## 3. Ba câu hỏi cần nhớ khi thực hành

### Câu 1. Gợn dải thông peak-to-peak do mình đặt hay do MATLAB tính?

**Với lệnh fir1 hiện tại, bạn đặt cách thiết kế và vùng đo. MATLAB tính ra độ gợn.** Nếu đưa từng sóng sin biên độ 1 vào bộ lọc, ta muốn mọi sóng trong dải thông cũng có biên độ ra bằng 1. Vì đáp ứng sinc lý tưởng được xấp xỉ bằng 51 hệ số hữu hạn và nhân cửa sổ, độ lợi thật thay đổi đôi chút theo tần số.

Peak-to-peak (p-p) là khoảng cách giữa độ lợi cao nhất và thấp nhất trong vùng xét. Ví dụ minh họa, nếu cao nhất +0,100 dB và thấp nhất −0,214 dB thì chênh 0,314 dB. Đây không phải hai cực trị đã đo của dự án. Gợn 0,314 dB p-p cũng không có nghĩa dao động ±0,314 dB.

[Đọc mã gốc Thongtinvotuyen.m](../TTVT/Matlab/Thongtinvotuyen.m). Sau khi có b, fs và fc, có thể tự kiểm tra bằng đoạn sau.

```matlab
[H,fResponse] = freqz(b,1,8192,fs);
magDb = 20*log10(max(abs(H),1e-12));
passband = fResponse <= 0.8*fc;
highest = max(magDb(passband));
lowest  = min(magDb(passband));
passbandRippleDb = highest-lowest
```

- Người thiết kế chọn fs = 8.000 Hz, fc = 1.000 Hz, bậc 50, Hamming, scale, lưới 8.192 điểm và phạm vi đánh giá đến 0,8fc.
- MATLAB tính hệ số, đáp ứng và hiệu hai cực trị. Kết quả trên lưới này là **0,3135176274 dB**, làm tròn 0,314 dB. Đổi tập tín hiệu đầu vào mà giữ nguyên b, fs và cách đo sẽ không đổi độ gợn của bộ lọc.
- Mốc 0–800 Hz được dùng để đánh giá dải thông. Nếu tính tới 1.000 Hz thì đưa cả phần chuyển tiếp vào và có chênh lệch khoảng 6 dB. Các mép đánh giá 800 và 1.200 Hz là quy ước dự án, có thể thay đổi theo ứng dụng.

![Ba đồ thị đáp ứng tần số của bộ lọc](../TTVT/Matlab/simulation_output/ket_qua_goc/02_dap_ung_tan_so.png)

**Có thể đặt gợn trước khi thiết kế không?** Có. Ví dụ đặt dải thông đến 800 Hz, dải chắn từ 1.200 Hz, gợn tối đa 0,1 dB và suy hao tối thiểu 60 dB. Dùng phương pháp Equiripple hoặc ước lượng bậc với Kaiser, sau đó đo lại để xác nhận. Khi đó số tap và trễ có thể khác. Đây là ví dụ đặc tả mới, chưa phải kết quả của bộ lọc hiện tại.

### Câu 2. Hệ số không đổi, tại sao phải reset h[k]?

**Firmware không reset h[k]. Nó xóa lịch sử đầu vào và đưa chỉ số ghi về đầu.** Mỗi đầu ra là tổng các tích h[k] × x[n−k] với k từ 0 đến 50.

| | `fir_coefficients` | `firHistory` |
|---|---|---|
| Nội dung | 51 trọng số h[k] | 51 ô lưu mẫu gần nhất |
| Nơi lưu trong dự án | Flash | SRAM |
| Khi có mẫu mới | Giữ nguyên | Ghi một mẫu mới lên ô cũ nhất |
| Khi sequence = 0 | Giữ nguyên | Xóa về 0 và đặt lại vị trí ghi |

Trong [main_uart.c](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c#L119) có đoạn sau.

```c
if (sequence == 0U)
{
    memset(firHistory, 0, sizeof(firHistory));
    firWriteIndex = 0U;
}
```

Nếu thật sự xóa mọi h[k] về 0 thì mọi đầu ra đều bằng 0, dù tín hiệu đầu vào có giá trị nào.

**Ví dụ tính tay.** Cho h = [0,25  0,50  0,25]. Lượt cũ kết thúc lần lượt bằng 100, 80, 60. Lượt mới bắt đầu với 4.

| Điều kiện | Mẫu theo thứ tự mới đến cũ | Phép tính | Kết quả |
|---|---|---|---:|
| Giữ lịch sử cũ | 4, 60, 80 | 0,25×4 + 0,50×60 + 0,25×80 | 51 |
| Xóa lịch sử | 4, 0, 0 | 0,25×4 | 1 |

MATLAB mặc định bắt đầu từ lịch sử bằng 0 nên trả 1. Nếu không xóa, hai bên lệch 50 ngay mẫu đầu. Với 51 tap, sau lượt 8.000 mẫu, SRAM còn x[7.949]…x[7.999]. Mẫu mới đầu tiên ghi đè ô cũ nhất, còn tối đa 50 mẫu cũ có thể ảnh hưởng đến 50 đầu ra đầu tiên.

**Quy tắc thực hành**

- Bắt đầu một lượt thử độc lập, một mốc Doppler mới hoặc một bộ dữ liệu Monte Carlo mới thì khởi tạo hai bên giống nhau. Với bài thử hiện tại, gửi sequence = 0 ở gói đầu.
- Chuyển gói 0 sang 1, chuyển nửa DMA hay đi qua mốc một giây của cùng luồng audio thì giữ lịch sử. Ví dụ thực nghiệm n = 64 cần x[14]…x[64]. Giữ lịch sử cho +0,4971, còn xóa nhầm chỉ còn −0,0002 sau đóng gói.
- `FIR_ResetParser()` chỉ đặt lại trạng thái ghép gói. Biến `output` khởi tạo về 0 cho mỗi đầu ra. Cả hai khác với xóa lịch sử.
- Nếu sau này truyền liên tục rất lâu, sequence kiểu uint16 quay về 0 sau 65.536 gói. Với firmware hiện tại điều này sẽ kích hoạt reset. Nên tách lệnh bắt đầu bản ghi mới khỏi số thứ tự khi thiết kế giao thức truyền liên tục.

### Câu 3. Đổi tần số, biên độ, pha, số lượng sóng hoặc dùng tín hiệu ngẫu nhiên thì sao?

Trong mã hiện tại, tín hiệu hữu ích gồm 250 Hz biên độ 0,65 và 600 Hz biên độ 0,30. Tone nhiễu 2.000 Hz có biên độ 0,40 và pha π/7. Nhiễu trắng có độ lệch chuẩn 0,10. `rng(7,"twister")` đặt lại bộ sinh giả ngẫu nhiên nên mỗi lần chạy từ đầu với cùng trình tự lệnh đều có cùng bản ghi nhiễu. Điều này giúp so sánh công bằng giữa các thiết kế.

Xem lại lệnh tạo bộ lọc.

```matlab
b = fir1(50,1000/(8000/2),"low",hamming(51),"scale");
```

Không có số 250, 600 hay 2.000 trong lệnh. Bộ lọc phản ứng với từng tần số theo đáp ứng H(f). Thay 250 và 600 bằng 150 và 750 Hz vẫn phù hợp. Thêm năm sóng 100, 250, 400, 550 và 750 Hz vẫn dùng cùng 51 hệ số. Nhờ tính tuyến tính, lọc tổng các sóng tương đương cộng từng kết quả lọc nếu bỏ qua sai số số học và không bị cắt đỉnh.

**Số phép nhân mỗi mẫu vẫn là 51** dù đầu vào chứa nhiều sóng hơn. Thay đổi biên độ làm thay đổi độ lớn đầu ra tương ứng. Thay pha làm thay hình dạng tổng và có thể khiến các đỉnh trùng nhau. Phải kiểm tra miền ADC trước khi kết luận bộ lọc làm méo tín hiệu.

| Vị trí thành phần | Điều sẽ xảy ra |
|---|---|
| 100–800 Hz | Được giữ gần nguyên, dù đó là tín hiệu hữu ích hay nhiễu |
| 900 hoặc 950 Hz | Dưới 1 kHz nhưng đã trong vùng chuyển tiếp, có thể suy giảm đáng kể |
| 1.000 Hz | Còn khoảng 50,09% biên độ, gần −6,005 dB |
| 1.050 Hz | Vẫn thuộc vùng chuyển tiếp |
| 1.200–3.500 Hz | Trong dải chắn được xét, mức giảm phụ thuộc vị trí cụ thể |

Nếu nhiễu 500 Hz nằm giữa hai sóng hữu ích 250 và 600 Hz, thông thấp 1 kHz sẽ giữ cả ba. Khi nhiễu hẹp, biết vị trí và cách đủ xa phổ hữu ích, có thể thử notch hoặc chắn dải. Nếu hai tín hiệu thực sự chồng lên nhau ở cùng tần số, chỉ phân loại bằng tần số không đủ để tách chúng.

**Hai yêu cầu “dưới 1 kHz” dễ bị nhầm**

1. Muốn tần số cắt danh định 1.000 Hz thì thiết kế hiện tại đáp ứng.
2. Muốn giữ gần nguyên mọi tần số tới 1.000 Hz thì phải đặt **mép dải thông** tại 1.000 Hz, chọn gợn cho phép và đặt mép dải chắn cao hơn, chẳng hạn 1.200 hoặc 1.400 Hz. Sau đó thiết kế lại và kiểm tra độ trễ. FIR hữu hạn luôn cần vùng chuyển tiếp.

**Khi nào cần nạp lại?** Chỉ đổi dữ liệu thì có thể giữ firmware nếu b, fs và phép quy đổi không đổi. Script gốc lấy g = 1,20/max(abs(xIdeal)), nên thay dữ liệu có thể làm g đổi. Nếu MATLAB dùng g = 0,925 còn chip vẫn chia cho 0,777941577874 thì hai biên độ sẽ lệch. Với các lượt ngẫu nhiên, giữ g cố định và kiểm tra cắt đỉnh. Nếu đổi bộ lọc thật, cần đồng bộ header và build lại. Nếu giữ hệ số mà đổi fs lên 16 kHz, tần số cắt thực tính bằng Hz cũng tăng gấp đôi.

<a id="vi-du"></a>

## 4. Ví dụ MATLAB tạo một bản ghi ngẫu nhiên có thể tái lập

Đây là đoạn minh họa để thực hành sau, **chưa chạy kiểm thử**. Khi sẵn sàng, tạo script riêng trong `THUC_HANH_MO_RONG/Matlab` và đứng tại thư mục đó. Đoạn mã lấy lại b đã lưu, không ghi đè kết quả gốc, không mở COM. Dùng tín hiệu đã đi qua ADC cho cả mô phỏng và đối chiếu.

| Tham số | Khoảng dùng thử |
|---|---|
| Tín hiệu hữu ích | 1–5 tone, 100–800 Hz |
| Nhiễu hình sin | 1–3 tone, 1.200–3.500 Hz |
| Pha | Ngẫu nhiên trong [0, 2π) |
| Biên độ | Chia tổng 0,9 cho các sóng hữu ích và 0,5 cho các tone nhiễu theo tỷ lệ ngẫu nhiên |
| Độ lệch chuẩn nhiễu trắng | 0,02–0,15 |
| Phần cố định | fs = 8.000 Hz, fc = 1.000 Hz, 51 hệ số và g của firmware |

```matlab
S = load("simulation_output/simulation_results.mat");
fs = S.fs;
b = S.b(:).';
g = 0.777941577874;
assert(fs==8000 && S.fc==1000 && numel(b)==51)
assert(abs(S.voltsPerSignalUnit-g)<1e-10)
t = (0:7999)'/fs;

seed = 7;                     % Doi seed de tao luot khac
rng(seed,"twister");
% Neu muon ngau nhien theo thoi gian, thay dong rng tren bang rng("shuffle")
stateBefore = rng;            % Luu trang thai truoc khi sinh du lieu
numSignal = randi([1 5]);
numNoise = randi([1 3]);
fSignal = randperm(701,numSignal) + 99;
fNoise = randperm(2301,numNoise) + 1199;
phaseSignal = 2*pi*rand(1,numSignal);
phaseNoise = 2*pi*rand(1,numNoise);
aSignal = 0.2 + 0.8*rand(1,numSignal);
aNoise = 0.2 + 0.8*rand(1,numNoise);
aSignal = 0.9*aSignal/sum(aSignal);
aNoise = 0.5*aNoise/sum(aNoise);

desired = zeros(size(t));
interference = zeros(size(t));
for k = 1:numSignal
    desired = desired + aSignal(k)*sin(2*pi*fSignal(k)*t + phaseSignal(k));
end
for k = 1:numNoise
    interference = interference + aNoise(k)*sin(2*pi*fNoise(k)*t + phaseNoise(k));
end

sigma = 0.02 + 0.13*rand;
x = desired + interference + sigma*randn(size(t));
voltage = 1.65 + g*x;
clipped = nnz(voltage<0 | voltage>3.3);
adcCode = uint16(round(min(max(voltage,0),3.3)/3.3*4095));
xAdc = (double(adcCode)/4095*3.3 - 1.65)/g;
y = filter(b,1,xAdc);
usefulOut = filter(b,1,desired);

P = @(u) mean(u(52:end).^2);
snrIn = 10*log10(P(desired)/P(xAdc-desired));
snrOut = 10*log10(P(usefulOut)/P(y-usefulOut));
gainSNR = snrOut-snrIn;
signalLoss = -10*log10(P(usefulOut)/P(desired));
disp(fSignal); disp(fNoise)
disp(table(seed,sigma,clipped,snrIn,snrOut,gainSNR,signalLoss))
```

Muốn chạy lại đúng bản ghi dùng `rng(stateBefore)` rồi bắt đầu từ dòng `numSignal`. Nếu chọn `rng("shuffle")`, phải lưu trạng thái thực để lặp lại. Không đặt lại cùng seed ở mọi vòng Monte Carlo. Tổng biên độ được giới hạn nhưng Gaussian không có cận cứng, nên vẫn cần kiểm tra `clipped`. Đánh dấu riêng lượt bị cắt đỉnh, không loại âm thầm.

Khi có bo đã nạp firmware UART chuẩn, đặt biến `port` theo cổng CP2102 thực rồi mới chạy khối tùy chọn dưới đây. So đủ 8.000 mẫu không dịch trễ. Việc bỏ 51 mẫu đầu chỉ dùng trong phép đo công suất phía trên.

```matlab
% Chi chay sau khi chon dung port va kiem tra firmware chuan
assert(clipped==0)
[yRef,ySTM32] = fir_extension_run(adcCode,b,port);
assert(numel(ySTM32)==8000 && all(isfinite(ySTM32)))
rmse = sqrt(mean((ySTM32-yRef).^2))
assert(rmse<1e-4)
```

<a id="thuc-hanh"></a>

## 5. Mở rộng 6 đề xuất · Thống kê Monte Carlo

**Câu hỏi nghiên cứu.** Khi giữ bộ lọc cố định nhưng thay đổi dữ liệu, mức cải thiện SNR, tổn hao tín hiệu và sai số phần cứng phân bố thế nào? Monte Carlo là lặp lại thí nghiệm với nhiều đầu vào ngẫu nhiên rồi tổng hợp phân bố kết quả, thay vì kết luận từ một trường hợp thuận lợi.

### 5.1. Chia ba nhóm để biết nguyên nhân

| Nhóm | Tần số hữu ích | Tần số nhiễu hình sin | Câu hỏi |
|---|---|---|---|
| A | 100–800 Hz | 1.200–3.500 Hz | Khi hai dải tách tốt, mức cải thiện có ổn định không? |
| B | 800–999 Hz | 1.200–3.500 Hz | Khi tiến sát 1 kHz, mất bao nhiêu công suất hữu ích? |
| C | 100–800 Hz | 100–1.000 Hz | Nhiễu trong cùng dải còn lại bao nhiêu? |

Ví dụ một lượt A có thể gồm 175 và 635 Hz kèm nhiễu 1.830 Hz. Lượt khác có thể có 320, 520 và 710 Hz kèm nhiễu 1.450 và 2.700 Hz. Đây là ví dụ đầu vào, chưa phải dữ liệu đo. Đổi dải bằng công thức MATLAB `randperm(fmax-fmin+1,K)+fmin-1` cho K tần số nguyên khác nhau trong mỗi danh sách. Ở C, ghi chú nếu có tone nhiễu trùng hẳn tone hữu ích.

### 5.2. Danh sách việc cần làm khi quay lại

- [ ] **Tái lập mốc gốc.** Kiểm tra MAT, hệ số, fs, g và kết quả [Chương 5](05_Truy_vet_mau_thuc_nghiem.md). Không ghi đè bản ghi gốc.
- [ ] **Thử một lượt MATLAB.** Chạy ví dụ mục 4, xem phổ, clipping, SNR và tổn hao. Kiểm tra trường hợp không thêm nhiễu để phân biệt lỗi quy đổi với ảnh hưởng của nhiễu.
- [ ] **Chạy theo nhóm.** Bắt đầu với 100 lượt, có thể tăng lên 1.000. Ghi rõ số lượt mỗi nhóm. Đổi seed theo chỉ số lượt hoặc khởi tạo một lần trước vòng lặp. Nếu so hai thiết kế, dùng chính xác cùng dữ liệu đầu vào cho chúng.
- [ ] **Lưu dữ liệu.** Tạo thư mục riêng dự kiến `simulation_output/extensions/monte_carlo/`. Lưu seed hoặc trạng thái RNG, tần số, biên độ, pha, sigma, số mẫu cắt đỉnh, mã ADC và đáp án của các lượt cần phát lại.
- [ ] **Chọn 10–20 lượt HIL đại diện.** Bao gồm nhiễu mạnh/yếu, nhiều tone, cận mép thông, cận mép chắn và các trường hợp khó nhất trên MATLAB. Báo cáo rõ đây là tập được chọn có chủ đích.
- [ ] **Đối chiếu STM32.** Bắt đầu mỗi bản ghi độc lập với sequence = 0, giữ lịch sử qua 125 gói. Ghi RMSE, sai số tuyệt đối lớn nhất và tình trạng truyền. Dùng NaN cho lượt chưa đo, không thay bằng 0.
- [ ] **Tổng hợp riêng A, B, C.** Báo cáo trung bình, nhỏ nhất, lớn nhất và độ lệch chuẩn của mức tăng SNR. Ghi tổn hao hữu ích, số lượt clipping, RMSE trung bình/lớn nhất và số lượt HIL đạt ngưỡng trên số lượt thực sự kiểm thử. Tách lỗi truyền khỏi sai số tính toán.
- [ ] **Viết kết luận trong phạm vi đã đo.** SNR có thể tăng ít ở nhóm C dù RMSE vẫn đạt. Nếu SNR tăng nhưng mất tín hiệu ở nhóm B, phải báo cáo cả hai. Không khẳng định mọi tần số dưới 1 kHz đều đi qua nguyên vẹn.

Mẫu bảng kết quả để điền sau khi chạy

| Lượt / nhóm | Seed | Tone hữu ích và nhiễu (Hz) | Cắt đỉnh | SNR vào / ra | Tăng SNR | Tổn hao hữu ích | RMSE HIL |
|---|---|---|---|---|---|---|---|
| 01 / A | — | — | — | — | — | — | Chưa đo |
| 02 / B | — | — | — | — | — | — | Chưa đo |
| 03 / C | — | — | — | — | — | — | Chưa đo |

## 6. Thứ tự ưu tiên đề xuất

| Thứ tự | Công việc | Độ khó | Thiết bị cần dùng |
|---:|---|---|---|
| 1 | Đọc và so sánh các thiết kế đã chạy | Thấp | MATLAB |
| 2 | Tín hiệu ngẫu nhiên và Monte Carlo | Trung bình | MATLAB, sau đó bo hiện có |
| 3 | Dịch tần Doppler | Trung bình | MATLAB, bo hiện có để đối chiếu |
| 4 | DWT và FPU | Trung bình | Bo hiện có, cần nạp firmware thử |
| 5 | BPSK và BER | Trung bình–cao | MATLAB, bo với firmware chuẩn |
| 6 | ADC thật, Timer và DMA | Cao | Nguồn tín hiệu, thiết bị đo và mạch đầu vào phù hợp |

Nếu ưu tiên nội dung **Thông tin vô tuyến**, tập trung vào Monte Carlo, Doppler và BER. Có thể chạy cả ba bằng firmware UART chuẩn trước khi chuyển sang DWT để giảm số lần đổi firmware.

**Ghi nhớ khi bảo vệ.** Bộ lọc được thiết kế theo tần số, không học thuộc 8.000 mẫu. Độ gợn là kết quả của thiết kế và cách đo. Hệ số được giữ nguyên, lịch sử được khởi tạo khi bắt đầu một bản ghi độc lập. Khi đổi dữ liệu, tính lại đáp án theo đúng mã ADC và đánh giá cả tín hiệu bị mất lẫn nhiễu còn lại.

