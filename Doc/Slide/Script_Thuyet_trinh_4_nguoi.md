# Script Thuyết trình Online (28 Slide — 4 Người — ~17–18 phút)

**Đề tài:** Thiết kế bộ lọc số thông thấp FIR trên nền tảng STM32  
**Học phần:** Thông tin vô tuyến — Mã lớp: `173878` — Học kỳ: `20261`  
**GVHD:** GS.TS. Nguyễn Văn Đức  
**Bộ slide:** `Doc\Slide\Slide_Bo_loc_FIR_STM32.pptx` (28 slide)

---

## Thứ tự trình bày & thời lượng dự kiến

| Thứ tự | Thành viên | MSSV | Nội dung | Slide | Thời lượng |
| :---: | :--- | :---: | :--- | :---: | :---: |
| 1 | **Lê Xuân Trường** | `20233684` | Mở đầu, Đặt vấn đề & Cơ sở lý thuyết FIR | **Slide 1–9** | ~4p 30s |
| 2 | **Hoàng Quốc Trung** | `20233678` | Thiết kế, Lựa chọn bộ lọc (7 thiết kế) & Triển khai hệ thống | **Slide 10–15** | ~4p 30s |
| 3 | **Nguyễn Thái Hoàng Long** | `20233508` | Phân tích kết quả mô phỏng & Kiểm chứng HIL 8.000 mẫu | **Slide 16–20** | ~4p 00s |
| 4 | **Nguyễn Minh Quân** | `20233596` | Mở rộng Monte Carlo, Đo DWT, Đối chiếu, Hạn chế & Kết luận | **Slide 21–28** | ~4p 45s |

> **Lưu ý khi trình bày online:**
> - Chỉ định **1 người chia sẻ màn hình duy nhất**, các bạn còn lại báo chuyển slide khi hết ý để tránh mất thời gian đổi màn hình.
> - Đọc chậm rãi, tự nhiên, không cần đọc lại từng ô bảng — tập trung giải thích ý chính trên hình và nêu các số liệu quan trọng.
> - *(Nếu thầy hỏi thêm về cách đấu dây cầu nối ESP32–STM32 hoặc quá trình chuyển từ HSI sang HSE, nhóm trả lời theo Chương 3 của báo cáo PDF.)*

---

## 1. LÊ XUÂN TRƯỜNG (`20233684`) · Slide 1–9 (~4 phút 30 giây)

### Slide 1–3 — Mở đầu (~40 giây)
*(Slide 1)*
> Em chào thầy Đức và các bạn ạ. Nhóm em gồm 4 thành viên: em là Lê Xuân Trường, cùng các bạn Nguyễn Minh Quân, Nguyễn Thái Hoàng Long và Hoàng Quốc Trung. Hôm nay nhóm xin trình bày bài tập lớn học phần Thông tin vô tuyến với đề tài **"Thiết kế bộ lọc số thông thấp FIR trên nền tảng STM32"**.

*(Slide 2)*
> Nội dung trình bày gồm 4 phần tương ứng với 4 thành viên:
> - Phần 1 do em trình bày về đặt vấn đề và cơ sở lý thuyết bộ lọc số thông thấp FIR.
> - Phần 2 do bạn Hoàng Quốc Trung trình bày về thiết kế mô hình, so sánh lựa chọn bộ lọc và triển khai firmware trên STM32.
> - Phần 3 do bạn Nguyễn Thái Hoàng Long trình bày về phân tích kết quả đồ thị mô phỏng và kiểm chứng HIL 8.000 mẫu.
> - Phần 4 do bạn Nguyễn Minh Quân trình bày về đánh giá mở rộng Monte Carlo, đo hiệu năng DWT, đối chiếu tài liệu chuẩn, hạn chế và kết luận.

*(Lướt nhanh Slide 3, sau đó chuyển sang Slide 4–5)*

### Slide 5 — Đặt vấn đề và mục tiêu (~55 giây)
> Đầu tiên là bối cảnh bài toán. Trong các hệ thống thông tin vô tuyến và xử lý tín hiệu băng gốc, tín hiệu hữu ích ở dải tần thấp — trong bài nhóm mô phỏng bằng tổng hai sóng sin **250 Hz và 600 Hz** — thường bị lẫn nhiễu giao thoa tần số cao (ở đây là **2.000 Hz**) và nhiễu trắng ngẫu nhiên. Như trên hình giữa bên phải *(di chuột vào đồ thị giữa)*, dạng sóng đầu vào bị nhiễu phủ dày và méo khá rõ so với tín hiệu sạch ở phía trên.
>
> Nếu dùng mạch lọc tương tự RC hoặc Op-amp thì linh kiện dễ sai số khoảng 5–10% theo nhiệt độ, khó đổi tần số cắt nếu không làm lại mạch, và pha thường không tuyến tính. Theo yêu cầu đề tài là **thiết kế bộ lọc số trên nền tảng STM32**, nhóm thiết kế bộ lọc **FIR 51 hệ số** trên MATLAB rồi đưa xuống thực thi trên vi điều khiển **STM32F411CEU6** (Cortex-M4F, 96 MHz) và kiểm chứng theo mô hình HIL. Mục tiêu đặt ra là giữ được hai thành phần 250 Hz và 600 Hz, giảm mạnh nhiễu 2.000 Hz, sai số RMSE giữa STM32 và MATLAB nhỏ hơn **10⁻⁴**, và tải CPU ở mức thấp.

### Slide 6 — Cấu trúc FIR và cơ chế lọc (~55 giây)
*(Chuyển sang Slide 6)*
> Về cơ sở lý thuyết, bộ lọc FIR bậc `N = 50` có `M = 51` hệ số thực hiện phép tính giống như trung bình trượt có trọng số: mỗi mẫu đầu ra `y[n]` bằng tổng của 51 mẫu đầu vào gần nhất nhân với dãy hệ số `h[k]`. Do không có nhánh hồi tiếp từ đầu ra `y[n−k]`, toàn bộ cực nằm tại gốc tọa độ `z = 0`, nên bộ lọc luôn ổn định theo tiêu chuẩn BIBO khi chạy số thực 32-bit trên vi điều khiển.
>
> Để dễ hình dung cơ chế lọc ở tần số lấy mẫu **8.000 Hz**:
> - Thành phần **250 Hz** có chu kỳ dài 32 mẫu. Ở vùng trọng tâm quanh `h[25]`, các mẫu gần như cùng chiều nên sau khi nhân trọng số dương và cộng dồn sẽ giữ được biên độ.
> - Ngược lại, nhiễu **2.000 Hz** chỉ có 4 mẫu một chu kỳ, cứ 2 mẫu dương lại đến 2 mẫu âm liên tiếp. Khi cộng dồn có trọng số trên 51 mẫu, phần dương và phần âm phần lớn tự triệt tiêu lẫn nhau.

### Slide 7 — Cửa sổ Hamming và pha tuyến tính (~45 giây)
*(Chuyển sang Slide 7)*
> Bộ lọc thông thấp lý tưởng ứng với hàm `sinc` kéo dài vô hạn, nên để đưa vào vi điều khiển cần cắt ngắn về 51 hệ số. Nếu cắt trực tiếp bằng cửa sổ chữ nhật thì hai đầu bị ngắt đột ngột, gây hiện tượng Gibbs làm búp phụ dải chắn còn cao. Nhóm nhân thêm **cửa sổ Hamming** để hai đầu đáp ứng xung giảm dần êm về gần 0 — như trên hình bên phải, `h[0] = h[50] ≈ 0,000721` và đỉnh tâm `h[25] ≈ 0,250199`.
>
> Do 51 hệ số **đối xứng** quanh `k = 25` (`h[k] = h[50−k]`), bộ lọc có **pha tuyến tính** với độ trễ nhóm không đổi `τ_g = N/2 = 25` mẫu, tương đương **3,125 ms** cho mọi tần số trong dải thông. Nhờ đó hai thành phần 250 Hz và 600 Hz không bị lệch pha tương đối khi ghép lại. Tùy chọn `"scale"` trong hàm `fir1` giúp chuẩn hóa tổng 51 hệ số bằng 1 để giữ độ lợi 0 dB ở DC, và đặt tần số cắt `1.000 Hz` tại điểm **−6 dB**.

### Slide 8 — So sánh đặc tính FIR và IIR (~30 giây)
*(Chuyển sang Slide 8)*
> Bảng này tóm tắt sự khác nhau cơ bản giữa hai họ bộ lọc. IIR có lợi thế là cần ít hệ số hơn cho cùng độ dốc chuyển tiếp, nhưng vì có hồi tiếp nên dễ chịu ảnh hưởng của sai số lượng tử hóa cực và đặc biệt là pha phi tuyến, độ trễ thay đổi theo tần số. Với yêu cầu ổn định khi chạy `float32` và giữ nguyên dạng sóng đa tần, nhóm chọn họ **FIR**. So sánh cụ thể hơn với bộ lọc IIR Butterworth bậc 6 sẽ được bạn Trung trình bày ở Phần 2.

### Slide 9 — Quy đổi ADC 12-bit và sàn sai số lý thuyết (~40 giây)
*(Chuyển sang Slide 9)*
> Trước khi vào phần thiết kế và triển khai, có hai bước quy đổi số học cần lưu ý:
> - Thứ nhất, bộ **ADC 12-bit** của STM32 chỉ đọc điện áp từ `0` đến `3,3 V` (mã `0..4095`), trong khi tín hiệu gốc dao động quanh 0 trong khoảng **−1,5430 đến +1,4580**. Vì vậy MATLAB dịch tín hiệu lên quanh `1,65 V` với hệ số `Kv ≈ 0,7779 V/đơn vị` (mức điện áp nằm trong `0,45–2,85 V`, không bị cắt biên). Phía STM32 đổi ngược lại về `x[n]` trước khi lọc.
> - Thứ hai, khi gửi kết quả từ STM32 về máy tính, nhóm nhân đầu ra với **10.000** rồi làm tròn sang `int32` (tức bước lượng tử `Δ = 10⁻⁴`). Nếu sai số làm tròn phân bố đều trong `[−Δ/2; +Δ/2]`, sai số cực đại lý thuyết là **`5,0 × 10⁻⁵`** và RMSE lý thuyết là **`Δ/√12 ≈ 2,887 × 10⁻⁵`**. Con số này sẽ dùng để đối chiếu với kết quả đo thực tế trên STM32 ở Phần 3.
>
> Tiếp theo, em xin mời bạn **Hoàng Quốc Trung** trình bày Phần 2 về thiết kế, lựa chọn bộ lọc và triển khai hệ thống ạ.

---

## 2. HOÀNG QUỐC TRUNG (`20233678`) · Slide 10–15 (~4 phút 30 giây)

*(Chuyển sang Slide 10)*
> Em chào thầy và các bạn. Em xin tiếp tục Phần 2 về quy trình mô phỏng hệ thống, cơ sở lựa chọn bộ lọc và cách triển khai firmware trên STM32F411.

### Slide 11 — Quy trình hệ thống HIL 2 pha và bộ thông số (~55 giây)
*(Chuyển sang Slide 11)*
> Để đánh giá chính xác bằng số liệu theo từng mẫu, nhóm xây dựng mô hình kiểm thử vòng kín phần cứng **HIL** gồm 2 pha:
> - **Pha Offline** (thực hiện một lần khi thay đổi bộ lọc): script `Thongtinvotuyen.m` thiết kế 51 hệ số FIR và xuất ra file header `fir_coefficients.h`, sau đó biên dịch cùng mã C để nạp vào bộ nhớ Flash của STM32.
> - **Pha Runtime**: script `run_stm32_fir_usb.m` đọc 8.000 mã ADC từ `simulation_results.mat`, chia thành 125 gói `'FIR1'` gửi tuần tự qua cổng nối tiếp xuống STM32F411 (96 MHz), nhận về 125 gói `'OUT1'` rồi đối chiếu với kết quả tham chiếu của MATLAB. Cách làm này giúp biết chính xác tín hiệu sạch gốc để tính SNR và đo sai số triển khai đến mức `10⁻⁵`.
>
> Phía dưới là bộ thông số chính: tần số lấy mẫu `8.000 Hz`, tần số cắt `1.000 Hz`, thời lượng 1 giây (8.000 mẫu, độ phân giải FFT 1 Hz), firmware biên dịch bằng ARM GCC 14.3 chiếm **5.548 byte Flash**.

### Slide 12 — Lựa chọn bộ lọc (1/3): So sánh 4 hàm cửa sổ (~50 giây)
*(Chuyển sang Slide 12)*
> Trước khi chốt bộ lọc để nạp xuống STM32, nhóm so sánh **7 thiết kế** trên cùng một tín hiệu đầu vào và cùng đánh giá từ mẫu thứ 102 trở đi để cả bộ lọc bậc 100 đã qua giai đoạn quá độ.
>
> Đầu tiên, giữ nguyên bậc 50 và thay đổi **4 hàm cửa sổ** (`Rect`, `Hann`, `Hamming`, `Blackman`). Nhìn vào bảng bên phải, **Hamming50** có độ gợn dải thông nhỏ nhất (**0,314 dB**) và mức suy hao tối thiểu trên toàn dải chắn tốt nhất (**29,76 dB**).
>
> Riêng với **Blackman50**, cột `StopMin` đo cố định từ **`1.200 Hz`** trở lên. Do vùng chuyển tiếp của Blackman rộng hơn nên ngay tại `1.200 Hz` nó chưa giảm xuống sâu, dẫn tới `StopMin = 21,17 dB` thấp hơn `Rect50` (`23,32 dB`). Tuy nhiên, tại vùng tần số cao hơn như `2.000 Hz`, Blackman suy hao tới **85,63 dB** so với `37,48 dB` của `Rect50`. Khi yêu cầu cả dải thông phẳng và suy hao đều ngay từ `1.200 Hz`, **Hamming50** là phương án cân bằng hơn.

### Slide 13 — Lựa chọn bộ lọc (2/3): Đánh đổi bậc lọc 20 / 50 / 100 (~40 giây)
*(Chuyển sang Slide 13)*
> Tiếp theo, giữ nguyên cửa sổ Hamming và thay đổi **bậc lọc 20, 50 và 100**:
> - **Bậc 20** tốn ít phép tính (`21 MAC/mẫu`) và trễ nhỏ (`1,25 ms`), nhưng độ gợn dải thông khá lớn (**2,468 dB**) và suy hao dải chắn tối thiểu chỉ đạt **12,28 dB**.
> - **Bậc 100** cải thiện dải chắn rất rõ (**56,18 dB**), nhưng số phép tính nhân cộng tăng gần gấp đôi (`101 MAC/mẫu`) và độ trễ nhóm cũng gấp đôi (`6,25 ms`).
> - Vì vậy, **bậc 50** (`51 MAC/mẫu`, trễ `3,125 ms`) cân bằng tốt giữa chất lượng lọc, độ trễ và tài nguyên tính toán.

### Slide 14 — Lựa chọn bộ lọc (3/3): So sánh với IIR Butterworth bậc 6 (~45 giây)
*(Chuyển sang Slide 14)*
> So với bộ lọc **IIR Butterworth bậc 6**, cần lưu ý quy ước hàm của MATLAB: `fir1` đặt tần số cắt `1.000 Hz` tại điểm **−6 dB**, còn `butter` đặt tại **−3 dB**.
>
> Trên đồ thị độ trễ nhóm trong dải `0–800 Hz`, đường màu cam của `Butter6` có độ trễ thấp hơn (`4,81` mẫu tại `250 Hz` và `5,77` mẫu tại `600 Hz`), nhưng độ trễ lại thay đổi theo tần số nên có thể làm lệch pha giữa hai sóng hữu ích. Trong khi đó, đường xanh của **FIR Hamming50** giữ phẳng tại **25 mẫu (3,125 ms)** trên toàn dải thông và có `StopMin` cao hơn (`29,76 dB` so với `11,15 dB`). Từ cả ba phép so sánh, nhóm chốt thiết kế **FIR Hamming bậc 50** để triển khai lên vi điều khiển.

### Slide 15 — Triển khai firmware `main_uart.c` và khung nhị phân (~1 phút)
*(Chuyển sang Slide 15)*
> Ở phía vi điều khiển, tệp `main_uart.c` thao tác trực tiếp thanh ghi ngoại vi `USART1` và gồm 4 bước chính cho mỗi mẫu:
> 1. Chuyển mã ADC 12-bit (`0..4095`) về điện áp và khử offset `1,65 V` để khôi phục `x[n]` dạng `float32`.
> 2. Lưu mẫu mới vào **bộ đệm vòng `firHistory[51]`** dùng chỉ số `% 51`, tránh phải dịch chuyển 50 phần tử trong RAM.
> 3. **Giữ liên tục** lịch sử lọc giữa 125 gói để đầu ra không bị gián đoạn tại biên gói, đồng thời tự động **xóa `firHistory` về 0 khi `sequence == 0`** để mỗi lần chạy lại đều khớp trạng thái đầu bằng 0 của MATLAB.
> 4. Tính tích chập 51 hệ số bằng FPU phần cứng (`-mfpu=fpv4-sp-d16 -mfloat-abi=hard`, trình biên dịch sinh lệnh `vfma.f32`), nhân `10.000`, làm tròn `±0,5` sang `int32` Little-Endian và gửi trả.
>
> Bên phải là cấu trúc khung truyền cố định 64 mẫu mỗi gói: chiều đi `'FIR1'` dài **135 byte**, chiều về `'OUT1'` dài **263 byte**. Cơ chế hỏi–đáp tuần tự từng gói giúp không bị tràn bộ đệm dù không dùng DMA. Tổng lưu lượng hai chiều là **49.750 byte**, chạy hết khoảng **6,04 giây** — phần lớn là thời gian truyền nối tiếp (~4,6 giây), còn thời gian tính FIR trên STM32 chỉ khoảng **0,078 giây (1,3%)**.
>
> Tiếp theo, em xin mời bạn **Nguyễn Thái Hoàng Long** trình bày Phần 3 về phân tích các đồ thị kết quả và kiểm chứng HIL ạ.

---

## 3. NGUYỄN THÁI HOÀNG LONG (`20233508`) · Slide 16–20 (~4 phút 00 giây)

*(Chuyển sang Slide 16)*
> Em chào thầy và các bạn. Sau khi nhóm đã thiết kế, lựa chọn bộ lọc và nạp chạy trên STM32, ở Phần 3 em sẽ phân tích các đồ thị kết quả thu được trên MATLAB và kết quả kiểm chứng HIL 8.000 mẫu.

### Slide 17 — Đáp ứng tần số và pha của bộ lọc (~50 giây)
*(Chuyển sang Slide 17)*
> Đây là đáp ứng tần số của bộ lọc FIR Hamming bậc 50 đã chọn trên MATLAB. Trong dải thông `0–800 Hz`, độ lợi khá phẳng với độ gợn đỉnh–đỉnh là **0,314 dB**; tại hai tần số hữu ích `250 Hz` và `600 Hz`, độ lợi lần lượt là `+0,0078 dB` và `+0,0122 dB`. Tại tần số cắt `1.000 Hz`, độ lợi bằng **−6,01 dB** theo quy ước của `fir1`, và từ `1.200 Hz` trở lên mức suy hao nhỏ nhất đạt **29,76 dB**. Đồ thị pha bên dưới là đường thẳng trong dải thông, đúng với tính chất pha tuyến tính.

### Slide 18 — Phổ FFT và mức cải thiện SNR (~55 giây)
*(Chuyển sang Slide 18)*
> Trên phổ biên độ một phía bên trái, trước khi lọc có ba đỉnh rõ tại `250 Hz`, `600 Hz` và đỉnh nhiễu tại **`2.000 Hz`** trên nền nhiễu trắng. Sau khi lọc, hai đỉnh `250 Hz` và `600 Hz` được giữ nguyên, còn đỉnh `2.000 Hz` giảm **60,95 dB** — tức biên độ riêng của thành phần này còn khoảng `0,09%` so với ban đầu.
>
> Tính sau khi bỏ 51 mẫu quá độ đầu tiên, tỷ số SNR tăng từ **4,54 dB lên 20,54 dB**, cải thiện **16,01 dB** (gấp khoảng 39,9 lần tỷ số công suất tín hiệu trên nhiễu). Lưu ý thêm là mức suy giảm công suất nhiễu toàn bản ghi là **16,00 dB** (`16,0033`), còn mức tăng SNR là **16,01 dB** (`16,0069`) — đây là hai chỉ số tính theo công thức khác nhau.

### Slide 19 — Kết quả kiểm chứng HIL trên 8.000 mẫu (~1 phút 15 giây)
*(Chuyển sang Slide 19)*
> Khi chạy thực tế đủ **8.000 mẫu** trên phần cứng STM32F411 *(di chuột vào đồ thị trên)*, đường đầu ra màu xanh của STM32 (`float32`) chồng sát lên đường nét đứt đen của MATLAB (`double`). Biểu đồ đỏ phía dưới cho thấy sai số tức thời trên suốt 1 giây nằm gọn trong khoảng **`±5 × 10⁻⁵`**.
>
> Về mặt định lượng:
> - **Sai số RMS toàn bản ghi là `2,88 × 10⁻⁵`**, đạt yêu cầu nhỏ hơn `10⁻⁴` và rất sát mức lý thuyết `2,887 × 10⁻⁵` đã tính ở Phần 1.
> - **Sai số tuyệt đối cực đại là `5,01 × 10⁻⁵`** tại mẫu **`n = 496`** (`adcCode = 2449`, `t = 62 ms`), chênh lệch nhỏ so với `Δ/2 = 5,0 × 10⁻⁵` chủ yếu do khác biệt giữa `float32` và `double`.
> - Truyền nhận đủ **125/125 gói** với 0 lỗi khung, SNR trên STM32 đạt `20,5448 dB`. Bảng dưới hiển thị một vài mẫu truy vết thực tế từ mẫu đầu `n = 0`, mẫu âm `n = 3` (truyền bù hai `FB FF FF FF = −5`) đến mẫu `n = 100` ở gói thứ hai (`seq = 1`), xác nhận bộ đệm vòng giữ liên tục đúng qua ranh giới gói.

### Slide 20 — Phân bố sai số và ước lượng ngược hệ số (~1 phút)
*(Chuyển sang Slide 20)*
> Để kiểm tra chéo từ chính dữ liệu đầu ra mà STM32 trả về, nhóm phân tích thêm hai biểu đồ:
> - Bên trái phía dưới, **histogram sai số** `STM32 − MATLAB` có dạng phân bố đều trên đoạn `[−5×10⁻⁵; +5×10⁻⁵]` với giá trị trung bình rất nhỏ (`−3,02 × 10⁻⁷`), cho thấy không có độ lệch hệ thống và sai số chủ yếu phát sinh từ bước làm tròn `×10.000`.
> - Bên phải, nhóm dùng hồi quy bình phương tối thiểu trên 6.000 mẫu đầu (và kiểm chứng lại trên 2.000 mẫu cuối) để suy ngược lại **51 hệ số FIR** từ dữ liệu vào/ra. Độ lệch lớn nhất so với hệ số thiết kế chỉ là **`1,05 × 10⁻⁵`**.
>
> Tiếp theo, em xin mời bạn **Nguyễn Minh Quân** trình bày Phần 4 về đánh giá mở rộng Monte Carlo, đo hiệu năng DWT, hạn chế và kết luận đề tài ạ.

---

## 4. NGUYỄN MINH QUÂN (`20233596`) · Slide 21–28 (~4 phút 45 giây)

*(Chuyển sang Slide 21)*
> Em xin trình bày Phần 4 gồm đánh giá mở rộng bằng Monte Carlo, đo hiệu năng thời gian thực bằng bộ đếm DWT, đối chiếu với tài liệu chuẩn, hạn chế và kết luận đề tài.

### Slide 22 — Monte Carlo (1/2): 300 lượt mô phỏng (~55 giây)
*(Chuyển sang Slide 22)*
> Để tránh chỉ đánh giá trên một kịch bản cố định `250/600/2000 Hz`, nhóm chạy mô phỏng **Monte Carlo 300 lượt** với số sóng, tần số, biên độ, pha và mức nhiễu trắng ngẫu nhiên (cả 300 lượt đều không bị cắt biên), chia làm 3 nhóm:
> - **Nhóm A** (hữu ích `100–800 Hz`, nhiễu `1,2–3,5 kHz`): hai dải tách biệt rõ nên SNR tăng trung bình **17,78 dB**, còn tổn hao tín hiệu hữu ích gần như bằng 0 (`0,0005 dB`).
> - **Nhóm B** (hữu ích sát biên `800–999 Hz`): SNR vẫn tăng trung bình **15,24 dB**, nhưng biểu đồ tổn hao bên dưới cho thấy công suất tín hiệu hữu ích bị mất trung bình **2,36 dB** (lớn nhất tới `5,77 dB`). Điều này cho thấy khi thiết kế gần vùng chuyển tiếp, cần xem thêm chỉ số tổn hao chứ không chỉ nhìn SNR.
> - **Nhóm C** (nhiễu chồng lấn trong dải `0,1–1,0 kHz`): mức tăng SNR trung bình chỉ còn **0,91 dB**, chủ yếu do giảm phần nhiễu trắng ngoài dải. Đây là giới hạn tự nhiên của bộ lọc tần số cố định.

### Slide 23 — Monte Carlo (2/2): 15 lượt HIL trên STM32 (~35 giây)
*(Chuyển sang Slide 23)*
> Từ mỗi nhóm A, B, C, nhóm chọn 5 lượt đại diện tại các phân vị `0%, 25%, 50%, 75%, 100%` (tổng **15 lượt**) để chạy HIL trực tiếp trên `STM32F411`. Cả **15/15 lượt đều đạt** ngưỡng `RMSE < 10⁻⁴`, nằm trong dải **`2,848` đến `2,924 × 10⁻⁵`**. Ngay cả ở nhóm C khi SNR ít cải thiện, vi điều khiển vẫn thực thi chính xác thuật toán lọc. Phạm vi kết luận dừng ở 15 lượt đại diện đã đo qua bo.

### Slide 24 — Đo chu kỳ bằng `DWT->CYCCNT` (Hard vs Soft) (~1 phút)
*(Chuyển sang Slide 24)*
> Ở tần số lấy mẫu `8.000 Hz`, mỗi mẫu có ngân sách thời gian là **`125 µs`**, tương ứng **`768.000` chu kỳ CPU** cho mỗi khối 64 mẫu ở xung nhịp `96 MHz`. Nhóm sử dụng bộ đếm chu kỳ phần cứng **`DWT->CYCCNT`** đặt quanh toàn bộ vòng xử lý khối (gồm đổi ADC, tích chập FIR có `% 51`, nhân `10.000`, làm tròn và xếp byte; không tính thời gian truyền UART) để đo hai bản biên dịch **Hard-float** và **Soft-float**.
>
> Kết quả thực đo trên 125 khối cho thấy:
> - Bản **Hard-float (FPU)** tốn trung vị **`59.816` chu kỳ/khối**, tức **`9,74 µs/mẫu`**, tải đỉnh **`7,79%`** — vẫn còn dư hơn `92%` thời gian CPU cho các tác vụ khác.
> - Bản **Soft-float** tốn trung vị **`365.903` chu kỳ/khối**, tức **`59,55 µs/mẫu`**, tải đỉnh **`48,12%`**. Như vậy FPU phần cứng giúp tăng tốc khoảng **`6,12` lần**.
>
> Trên đồ thị góc trên trái, khối đầu tiên (`seq = 0`) của bản soft-float thấp hơn khoảng `12%` so với mức ổn định. Nguyên nhân là `firHistory` được xóa về 0 ở đầu lượt nên 50 mẫu đầu có nhiều phép nhân với 0 mà thư viện soft-float xử lý nhanh hơn; do đó nhóm dùng giá trị trung vị để tính hệ số tăng tốc.

### Slide 25 — Đối chiếu với ST AN4841, AN4044 và bài báo IEEE (~45 giây)
*(Chuyển sang Slide 25)*
> Để đánh giá mức độ hợp lý của kết quả, nhóm đối chiếu với hai tài liệu ứng dụng chuẩn của STMicroelectronics và hai công bố IEEE cùng chủ đề:
> - Theo **ST AN4841**, hàm tối ưu `arm_fir_f32` (`-O3`) đạt khoảng **`2,53` chu kỳ/tap**, trong khi vòng lặp C trực tiếp của nhóm đạt khoảng **`18,3` chu kỳ/tap** do bao gồm thêm 51 phép chia dư `% 51`, 2 phép chia `VDIV` khi quy đổi ADC và đóng gói byte. Điều này cũng cho thấy nếu chuyển sang CMSIS-DSP thì có thể tối ưu thêm khoảng `5–7` lần.
> - Theo **ST AN4044**, với tác vụ thuần dấu phẩy động trên STM32F4, FPU tăng tốc khoảng **`12,2` đến `12,7` lần**. Do vùng đo của nhóm có cả các lệnh số nguyên nên mức **`6,12×`** phù hợp với định luật Amdahl.
> - Về quy trình xuất hệ số `.h` từ MATLAB và mô hình sai số lượng tử hóa ADC 12-bit (`σ² = q²/12`), đề tài tương đồng với các công bố của **Sim, Lendek và Dobra (IEEE AQTR 2022, ICSTCC 2023)**.

### Slide 26 — Hạn chế hiện tại (~40 giây)
*(Chuyển sang Slide 26)*
> Nhóm tổng hợp 4 hạn chế còn tồn tại ở phiên bản hiện tại:
> 1. Đầu vào ADC vẫn đang là dữ liệu mô phỏng gửi từ MATLAB, chưa lấy mẫu điện áp tương tự trực tiếp từ chân vật lý.
> 2. Giao thức UART trên `main_uart.c` chưa có CRC/checksum, chưa có inter-byte timeout và khi gặp cờ lỗi `ORE/FE/NE/PE` vẫn đưa byte `dummy` vào parser thay vì reset khung.
> 3. Firmware đo DWT dùng chung header `'OUT1'` (chưa có cờ phân biệt hard/soft) và chưa tạm tắt ngắt `SysTick` `1 ms` quanh đoạn đo.
> 4. Vòng lặp tích chập vẫn gọi phép chia dư `% 51` lặp lại 51 lần cho mỗi mẫu, chưa tối ưu bằng dịch con trỏ hoặc `arm_fir_f32()`.

### Slide 27–28 — Kết luận, hướng phát triển và lời cảm ơn (~50 giây)
*(Chuyển sang Slide 27)*
> Tóm lại, đề tài đã hoàn thành quy trình từ thiết kế trên MATLAB (SNR tăng **16,01 dB**, suy hao **60,95 dB tại 2 kHz**), so sánh qua 7 thiết kế bộ lọc, triển khai trên `STM32F411CEU6` đạt **`RMSE = 2,88 × 10⁻⁵`** trên 8.000 mẫu, kiểm chứng **15/15 lượt Monte Carlo HIL**, và đo DWT cho thấy FPU cứng tăng tốc **`6,12×`** với tải đỉnh **`7,79%`**.
>
> Trong hướng phát triển tiếp theo, đề tài có thể tích hợp **`TIM3 + ADC1 + DMA`** để lọc tín hiệu analog thời gian thực ở 8 kHz; chuyển lõi lọc sang **`arm_fir_f32()`** của CMSIS-DSP; bổ sung **CRC-16, timeout và DMA** cho giao tiếp nối tiếp; và nghiên cứu **lọc thích nghi LMS/NLMS** để xử lý nhiễu trong dải thông như ở nhóm C.

*(Chuyển sang Slide 28)*
> Phần trình bày của nhóm em đến đây là kết thúc. Nhóm xin cảm ơn thầy **GS.TS. Nguyễn Văn Đức** và các bạn đã lắng nghe, rất mong nhận được nhận xét và câu hỏi từ thầy ạ.
