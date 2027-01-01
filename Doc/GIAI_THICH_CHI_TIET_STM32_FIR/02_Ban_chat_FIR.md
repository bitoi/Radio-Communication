# Chương 2 · Vì sao 51 phép nhân và cộng có thể lọc nhiễu?

[Quay lại Chương 1](01_Toan_canh_he_thong.md) · [Cẩm nang gốc](../TONG_HOP_BAN_CHAT_VA_THUC_HANH_STM32_FIR.md) · [Mã MATLAB](../TTVT/Matlab/Thongtinvotuyen.m) · [51 hệ số thật](../TTVT/Matlab/simulation_output/ket_qua_goc/fir_coefficients.csv)

Ở Chương 1, ta thấy STM32 nhận những số như 2128, 2716… Trong đó chẳng có nhãn nào ghi “250 Hz”, “600 Hz” hay “nhiễu”. Nếu chỉ nhìn một con số thì đúng là không thể biết. **Thông tin về tần số nằm trong cách các mẫu thay đổi theo thời gian.** FIR khai thác điều ấy bằng cách kết hợp nhiều mẫu liên tiếp.

## 2.1. Từ bốn mẫu có thể tính nhẩm đến 51 hệ số thật

### Thử nghiệm 1 · Đoán xem số nào biến mất

Giả sử tín hiệu hữu ích tạm thời giữ nguyên ở mức 2. Ta cộng vào một sóng nhiễu rồi lấy trung bình bốn mẫu liên tiếp.

| Đại lượng | Mẫu 0 | Mẫu 1 | Mẫu 2 | Mẫu 3 | Trung bình |
|---|---:|---:|---:|---:|---:|
| Hữu ích | 2 | 2 | 2 | 2 | 2 |
| Nhiễu | +1 | 0 | −1 | 0 | 0 |
| Chip nhìn thấy | 3 | 2 | 1 | 2 | **2** |

Chip chỉ nhận hàng cuối. Tính (3 + 2 + 1 + 2)/4 = 2 là đã khôi phục được phần hữu ích. Trượt đi một mẫu, ta có (2 + 1 + 2 + 3)/4 = 2. Các giá trị dương và âm của nhiễu bù nhau.

Vì sao chọn bốn mẫu? Với fs = 8.000 Hz, mỗi mẫu cách nhau 125 µs. Sóng 2.000 Hz có chu kỳ 500 µs, tức đúng bốn khoảng lấy mẫu. Sau hai khoảng, nó đi nửa vòng và đổi dấu. Nói gọn, i[n−2] = −i[n].

Trong code, nhiễu có biên độ 0,40 và pha π/7. Bốn mẫu đầu của riêng nó xấp xỉ **+0,17355, +0,36039, −0,17355, −0,36039**. Tổng vẫn bằng 0. Vì vậy cách giải thích này đúng cả khi sóng không bắt đầu ở đỉnh.

### Nếu bốn mẫu đã đủ thì tại sao cần 51?

Thử đem bộ trung bình bốn mẫu ấy lọc sóng hữu ích 600 Hz. Nó chỉ giữ khoảng 86,6% biên độ. Với FIR của dự án, con số là 100,14%. Phép trung bình đơn giản có điểm triệt đúng 2.000 Hz nhưng làm yếu cả tín hiệu cần giữ và có thể cho các tần số cao khác lọt qua.

| Sóng | Số mẫu/chu kỳ | Góc thay đổi sau mỗi mẫu | Độ lợi trung bình 4 mẫu | Độ lợi FIR 51 tap |
|---|---:|---:|---:|---:|
| 250 Hz | 32 | 11,25° | 0,976 | 1,00090 |
| 600 Hz | 13,33 | 27° | 0,866 | 1,00141 |
| 2.000 Hz | 4 | 90° | 0 | 0,000896 |

Góc mỗi bước bằng 360° × f/fs. Con số 13,33 là số khoảng lấy mẫu trung bình trong một chu kỳ, không có thao tác đọc một phần ba mẫu. Với 600 Hz, sau 40 khoảng lấy mẫu sóng vừa đi đúng ba vòng.

### Thử nghiệm 2 · Tự trượt cửa sổ ba hệ số

Thu nhỏ hệ thống còn ba hệ số h = [0,25, 0,50, 0,25]. Mỗi lần có mẫu mới, ta đặt nó ở đầu, đẩy các mẫu cũ sang phải và bỏ mẫu đã ra khỏi cửa sổ. Giả sử trước lúc bắt đầu mọi giá trị đều bằng 0.

| n | Mẫu mới | [hiện tại, trước 1, trước 2] | Phép tính | y[n] |
|---:|---:|---|---|---:|
| 0 | 2 | [2, 0, 0] | 0,25×2 | 0,5 |
| 1 | 6 | [6, 2, 0] | 0,25×6 + 0,50×2 | 2,5 |
| 2 | 10 | [10, 6, 2] | 0,25×10 + 0,50×6 + 0,25×2 | 6 |
| 3 | 4 | [4, 10, 6] | 0,25×4 + 0,50×10 + 0,25×6 | 7,5 |

Tại n = 3, mẫu mới chỉ bằng 4 nhưng đầu ra là 7,5 vì mẫu 10 vừa qua có trọng số lớn nhất. Bạn vừa thực hiện **tích chập rời rạc** bằng tay.

### Đọc công thức của dự án

```text
          50
y[n] =    Σ   h[k] × x[n−k]
         k=0

     = h[0]x[n] + h[1]x[n−1] + … + h[50]x[n−50]
```

| Ký hiệu | Cách đọc | Khi n = 100 |
|---|---|---|
| n | Thời điểm đang tính | 100 |
| k | Lùi lại bao nhiêu mẫu | 0 đến 50 |
| x[n−k] | Giá trị tín hiệu sau quy đổi ADC | x[100] đến x[50] |
| h[k] | Trọng số dành cho độ trễ k | h[0] đến h[50] |
| Σ | Cộng các tích lại | 51 tích tạo một số |
| y[n] | Kết quả lọc ở thời điểm n | 0,2833972116 theo MATLAB |

Trong [main_uart.c](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c), phép tính cốt lõi chính là dòng sau.

```c
output += fir_coefficients[k] * firHistory[historyIndex];
```

Mỗi vòng lấy một hệ số và một mẫu tương ứng, nhân rồi cộng dồn. Bộ đệm vòng thay đổi vị trí đọc để thực hiện việc “trượt” mà không phải sao chép toàn bộ mảng. Mẫu n = 100 thuộc gói 1 nhưng vẫn cần mẫu 50–63 của gói 0.

Có thể hình dung FIR thông thấp như trung bình trượt có trọng số. Tên toán học chính xác hơn là **tổng có trọng số**, vì dự án có cả hệ số âm. Không chia thêm cho 51 sau khi tính tổng.

### Vì sao gọi là đáp ứng xung hữu hạn?

Cho đầu vào một xung đơn vị, nghĩa là [1, 0, 0, 0, …]. Tại n = 0 chỉ h[0] nhân với 1. Đến n = 1, số 1 đã lùi một ô nên h[1] nhân với 1. Cứ thế cho đến n = 50.

```text
n          0      1      2     …     49      50     51    52
x[n]       1      0      0     …      0       0      0     0
y[n]      h[0]   h[1]   h[2]   …    h[49]   h[50]    0     0
```

Tại n = 51, số 1 đã ra khỏi cửa sổ. Nếu không có thêm tín hiệu, đầu ra từ đó bằng 0. Đó là ý nghĩa của *Finite Impulse Response*. Đồng thời, đây là lý do biểu đồ đáp ứng xung chính là biểu đồ 51 hệ số.

### Thử nghiệm 3 · Chứng minh bằng 51 hệ số của chính đồ án

Đây là bước nối trực giác bốn mẫu với bộ lọc thật. Bốn mẫu liên tiếp của sóng 2.000 Hz có dạng a, b, −a, −b. Sau bốn mẫu lại lặp lại, nên x[n], x[n−4], x[n−8]… cùng giá trị a. Ta gom 51 tích thành bốn nhóm theo số dư của k khi chia cho 4.

| Nhóm | Chỉ số hệ số | Giá trị của riêng sóng nhiễu | Tổng hệ số lấy từ CSV |
|---|---|---:|---:|
| S₀ | 0, 4, 8, …, 48 | a | 0,2502487252 |
| S₁ | 1, 5, 9, …, 49 | b | 0,2501994237 |
| S₂ | 2, 6, 10, …, 50 | −a | 0,2502487252 |
| S₃ | 3, 7, 11, …, 47 | −b | 0,2493031258 |

```text
y_nhiễu = aS₀ + bS₁ − aS₂ − bS₃
        = a(S₀ − S₂) + b(S₁ − S₃)
        ≈ a × 0 + b × 0,000896298
```

Hai nhóm của a triệt tiêu. Hai nhóm của b gần cân bằng, chỉ còn hệ số 0,000896298. Vì b cũng là một mẫu của cùng sóng, biên độ đầu ra bằng biên độ đầu vào nhân với hệ số này. Kết luận áp dụng khi cửa sổ đã chứa đủ mẫu của sóng.

- Nếu biên độ vào là 1, biên độ ra khoảng 0,0008963.
- Với biên độ 0,40 trong code, kết quả là 0,0003585.
- Đổi sang dB bằng 20 log₁₀(0,000896298) ≈ **−60,95 dB**.

Đây là cách ta phân tích trên giấy. STM32 vẫn dùng một vòng lặp chung cho mọi mẫu. Nhờ tính tuyến tính, lọc tổng các sóng cho cùng kết quả với lọc từng sóng rồi cộng, nếu bỏ qua sai số số học. Do đó phép phân tích riêng tiếng rít vẫn có ý nghĩa khi đầu vào chứa đủ bốn thành phần.

### Còn 250 và 600 Hz thì sao?

Điều kiện đối dấu sau hai mẫu không còn đúng. Sau hai mẫu, sóng 250 Hz chỉ đi 22,5° và sóng 600 Hz đi 54°. Các mẫu không ghép được thành những cặp đối dấu như trên. Để biết chính xác mức giữ lại, ta cần tính đóng góp của cả 51 hệ số.

Vì hệ số đối xứng qua tâm 25, ta ghép hai mẫu cách tâm d bước. Với sóng sin, dùng sin(u+v) + sin(u−v) = 2 sin(u) cos(v). Cả cặp có thể viết bằng giá trị sóng tại tâm nhân với một con số phụ thuộc tần số.

```text
A(f) = h[25] + 2 × tổng từ d=1 đến 25 của h[25−d] × cos(2πfd/fs)
y[n] = A(f) × x[n−25]   (với một sóng sin đã ổn định)
```

| f | A(f) | Biên độ vào | Biên độ ra của riêng sóng |
|---:|---:|---:|---:|
| 250 Hz | 1,00090084 | 0,65 | 0,650586 |
| 600 Hz | 1,00140864 | 0,30 | 0,300423 |
| 1.000 Hz | 0,50089007 | 1 để thử | 0,500890 |
| 2.000 Hz | 0,00089630 | 0,40 | 0,000359 |

**Tổng 51 hệ số bằng 1 chỉ bảo đảm giữ đúng tín hiệu không đổi ở 0 Hz.** Hai giá trị gần 1 ở 250 và 600 Hz là kết quả của hình dạng cả bộ hệ số.

### Vì sao vẫn còn nhiễu trắng?

Nhiễu trắng có mặt cả dưới 1.000 Hz. Phần cùng dải với tín hiệu hữu ích vẫn đi qua. Có thể ước lượng riêng phần nhiễu trắng độc lập, trung bình 0, bằng công thức phương sai đầu ra bằng phương sai đầu vào nhân tổng bình phương hệ số.

Với 51 hệ số này, tổng h[k]² ≈ 0,234813. Nếu độ lệch chuẩn vào là 0,10 thì độ lệch chuẩn ra dự kiến khoảng 0,10 × √0,234813 = 0,04846. Đó là mức giảm công suất khoảng 6,29 dB cho riêng nhiễu trắng lý tưởng. Mức cải thiện SNR khoảng 16 dB trong dự án còn bao gồm việc loại bỏ tiếng rít mạnh.

## 2.2. Giải mã dòng thiết kế MATLAB

```matlab
b = fir1(filterOrder, fc/(fs/2), "low", hamming(numTaps), "scale");
y = filter(b, 1, xAdc);
```

Dòng đầu tạo công thức. Dòng sau áp dụng công thức vào dữ liệu. Với thông số cụ thể, dòng đầu tương đương `b = fir1(50, 0.25, "low", hamming(51), "scale");`.

### Bậc 50 và 51 tap

Bậc là chỉ số trễ lớn nhất. Nếu tăng từ 50 lên 100, số tap từ 51 lên 101. Cùng cách thiết kế Hamming, vùng chuyển tiếp thường hẹp hơn nhưng số phép tính tăng và trễ nhóm từ 25 lên 50 mẫu, tức từ 3,125 lên 6,25 ms. Độ suy hao tại từng tần số riêng lẻ không nhất thiết tăng đều theo bậc. Cần kiểm tra lại đáp ứng sau mỗi thay đổi.

### Tần số chuẩn hóa 0,25 và loại thông thấp

Ở fs = 8.000 Hz, tần số Nyquist là 4.000 Hz. Trong cách gọi `fir1` này, 1 tương ứng 4.000 Hz. Vì thế 1.000 Hz tương ứng 0,25. Nếu nhầm dùng 1.000/8.000 = 0,125 thì bạn đã yêu cầu tần số cắt 500 Hz, khiến 600 Hz bị suy giảm.

`"low"` chọn thông thấp. Trong mã đánh giá, dải thông là 0–800 Hz, vùng chuyển tiếp là 800–1.200 Hz và dải chắn là 1.200–4.000 Hz. Tại 1.000 Hz, biên độ còn khoảng một nửa, tức −6,005 dB. Nửa biên độ tương ứng khoảng một phần tư công suất.

### Tại sao lại có Hamming?

Muốn đáp ứng tần số lý tưởng chuyển thẳng từ 1 xuống 0, ta cần đáp ứng xung dạng sinc kéo dài vô hạn về hai phía. Chip chỉ dùng 51 số. Nếu cắt ngang đột ngột, đáp ứng tần số xuất hiện gợn và các búp phụ. Cửa sổ Hamming giảm trọng số hai đầu trước khi dùng đoạn hữu hạn. Đổi lại, vùng chuyển tiếp rộng hơn so với cắt chữ nhật cùng chiều dài.

Với k từ 0 đến 50, đặt m = k − 25. Có thể dựng lại thiết kế như sau.

```text
Nếu m = 0, h_lý_tưởng = 2fc/fs = 0,25
Nếu m ≠ 0, h_lý_tưởng = sin(2πfc m/fs) / (πm)
w[k] = 0,54 − 0,46 cos(2πk/50)
g[k] = h_lý_tưởng × w[k]
h[k] = g[k] / tổng g
```

Tại tâm, w[25] = 1. Ở hai đầu, w[0] = w[50] = 0,08. Giá trị 0,0007208276 là **hệ số FIR cuối cùng ở mép**, sau khi nhân sinc với cửa sổ và chuẩn hóa. Cửa sổ Hamming tự nó có giá trị mép 0,08.

Dấu âm của một số hệ số xuất phát từ những đoạn âm của sinc. Ví dụ h[20] ≈ −0,04109. Những hệ số này cũng góp phần tạo đáp ứng thông thấp mong muốn.

### Tác dụng của "scale"

Hãy cho đầu vào không đổi bằng 2. Sau khi đầy bộ nhớ, đầu ra bằng 2 × tổng h[k]. Nếu tổng là 0,8 thì ra 1,6. Nếu tổng là 1 thì ra đúng 2. Đây là lý do chuẩn hóa độ lợi DC. Tổng tính từ tệp CSV bằng 1 trong giới hạn sai số số học.

**Hai thao tác dễ lẫn.** `"scale"` ở đây chuẩn hóa bộ hệ số. Phép nhân 10.000 ở Chương 1 dùng để đóng gói kết quả UART. Chúng diễn ra ở hai thời điểm và có mục tiêu khác nhau.

## 2.3. Đối xứng, pha tuyến tính và độ trễ 25 mẫu

### Tâm của cửa sổ nằm ở đâu?

| Hệ số trái | Giá trị | Hệ số phải | Giá trị |
|---|---:|---|---:|
| h[0] | 0,00072083 | h[50] | 0,00072083 |
| h[20] | −0,04109383 | h[30] | −0,04109383 |
| h[23] | 0,15698000 | h[27] | 0,15698000 |
| h[24] | 0,22444156 | h[26] | 0,22444156 |
| h[25] | 0,25019942 | Tâm | Chỉ tính một lần |

Xét lúc n = 100. Mẫu mới nhất là x[100], cũ nhất là x[50]. Tâm nằm đúng tại x[75].

```text
Mẫu tín hiệu   x[50] … x[73]  x[74]  x[75]  x[76]  x[77] … x[100]
Hệ số          h[50] … h[27]  h[26]  h[25]  h[24]  h[23] … h[0]
                                       ↑
                                Tâm cửa sổ
```

Mẫu x[74] và x[76] cách tâm một bước nên có cùng trọng số. Mỗi cặp đóng góp đối xứng quanh thời điểm 75. Phép ghép cặp ở mục 2.1 cho thấy chính xác vì sao y[100] của một sóng sin bằng sóng tại n = 75 nhân A(f).

**Độ trễ nhóm = (51 − 1)/2 = 25 mẫu = 25/8.000 s = 3,125 ms.**

Hai sóng hữu ích cùng bị dịch 3,125 ms. Góc pha của chúng thay đổi khác nhau vì mỗi sóng quay với tốc độ khác nhau. Theo pha chưa cuộn, φ = −360° × f × 0,003125. Tại 250 Hz là −281,25°, tại 600 Hz là −675°. Chia mỗi góc cho −360° × f đều được 0,003125 s. Đó là ý nghĩa của pha tuyến tính trong dải thông. Vì độ lợi của hai sóng cũng gần 1, hình dạng tổng gần được bảo toàn sau khi dịch thời gian.

### Có phải chờ đến mẫu 25 mới có kết quả?

Có kết quả ngay từ y[0] = h[0]x[0] nếu lịch sử ban đầu bằng 0. Hãy phân biệt bốn mốc.

| Mốc | Ý nghĩa |
|---|---|
| n = 0 | Có kết quả đầu tiên, quá khứ được giả sử bằng 0 |
| n = 25 | Với xung đơn vị tại n = 0, đầu ra đạt đỉnh h[25] |
| n = 50 | Lần đầu cửa sổ có đủ 51 mẫu thật từ x[0] đến x[50] |
| n = 64 | Bắt đầu gói thứ hai, vẫn giữ lịch sử |

Trễ nhóm 3,125 ms là tính chất tín hiệu. Thời gian CPU tính một mẫu và thời gian chờ một gói UART là hai đại lượng khác.

### Vì sao MATLAB dùng yAligned?

```matlab
groupDelaySamples = filterOrder/2;
yAligned = nan(size(y));
yAligned(1:end-groupDelaySamples) = y(groupDelaySamples+1:end);
```

MATLAB đánh số từ 1 nên `yAligned(1) = y(26)`. Trên trục n bắt đầu từ 0, đó là đặt y[25] cạnh desired[0]. Tương tự y[100] đặt cạnh desired[75]. Có 25 vị trí cuối không có dữ liệu tương ứng nên giữ NaN.

- Khi vẽ để xem dạng sóng sạch, so sánh `desired` với `yAligned`.
- Khi kiểm chứng firmware, so sánh `STM32_Output[n]` với `y[n]`. Cả hai cùng trễ nên không dịch riêng một bên.

## 2.4. FIR và IIR khác nhau ở điểm nào?

Cho một xung 1 rồi toàn số 0 đi qua hai bộ lọc nhỏ, giả sử mọi giá trị trước đó bằng 0.

```text
FIR   y[n] = 0,5x[n] + 0,5x[n−1]
IIR   y[n] = 0,5x[n] + 0,5y[n−1]
```

| n | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| Đầu vào | 1 | 0 | 0 | 0 | 0 | 0 |
| FIR | 0,5 | 0,5 | 0 | 0 | 0 | 0 |
| IIR | 0,5 | 0,25 | 0,125 | 0,0625 | 0,03125 | 0,015625 |

Chỉ thay x[n−1] bằng y[n−1] mà hành vi đã khác. IIR lấy một phần kết quả cũ để tính tiếp. Trong toán học chính xác, đuôi ví dụ này tiến dần về 0 nhưng không hết sau một số bước hữu hạn. Đây là *Infinite Impulse Response*.

| Tiêu chí | FIR của đồ án | IIR điển hình |
|---|---|---|
| Dữ liệu dùng để tính | Mẫu vào hiện tại và quá khứ | Có thêm hồi tiếp đầu ra |
| Ổn định | Hệ số hữu hạn cho ổn định BIBO | Tùy vị trí cực, có thể thiết kế ổn định |
| Pha | Tuyến tính nhờ đối xứng | Thường phi tuyến |
| Chi phí | 51 tap ở thiết kế này | Thường cần bậc thấp hơn cho yêu cầu biên độ tương tự |

BIBO nghĩa là đầu vào bị chặn thì đầu ra cũng bị chặn. Nếu mọi mẫu vào có trị tuyệt đối không quá M, đầu ra FIR có trị tuyệt đối không quá M × tổng |h[k]|. Tổng chỉ có 51 số hữu hạn. Trên chip vẫn phải kiểm soát miền biểu diễn số để tránh tràn.

Dự án ưu tiên bảo toàn dạng sóng và dễ kiểm tra từng phép nhân. FIR đối xứng đáp ứng tốt hai yêu cầu ấy. IIR có thể hữu ích nếu số phép tính hoặc độ trễ là ràng buộc chính.

## 2.5. Đọc năm biểu đồ của dự án

### Hình 1 · Sau lọc, sóng có giống tín hiệu sạch hơn không?

![Dạng sóng 40 ms đầu](../TTVT/Matlab/simulation_output/ket_qua_goc/01_tin_hieu_thoi_gian.png)

Trục ngang là thời gian theo ms, trục dọc là biên độ. Mã chỉ vẽ 40 ms đầu. Hãy chọn một đỉnh của đường đen nét đứt `desired`, rồi nhìn đường xám `xAdc` và xanh `yAligned` tại cùng thời điểm. Đường xám có dao động nhanh chồng lên. Đường xanh bám gần dạng sạch hơn sau khi đã dịch trái 25 mẫu. Chênh lệch nhỏ còn lại có thể do nhiễu trong dải, độ lợi và quá độ đầu bản ghi.

### Hình 2 · Bản thân bộ lọc xử lý từng tần số ra sao?

![Độ lợi, độ lợi dB và pha](../TTVT/Matlab/simulation_output/ket_qua_goc/02_dap_ung_tan_so.png)

Đọc từ trên xuống. Đường trên cho hệ số nhân biên độ, 1 là giữ nguyên và 0,5 là còn một nửa. Đường giữa cho cùng đại lượng theo dB để nhìn rõ các giá trị rất nhỏ. Đường dưới biểu diễn pha. Hãy nhìn độ dốc đều trong dải thông. Gần các điểm biên độ bằng 0, pha có thể nhảy 180° khi đáp ứng thực đổi dấu.

| Số liệu | Cách đọc đúng |
|---|---|
| 0,314 dB đỉnh–đỉnh | Chênh giữa độ lợi lớn nhất và nhỏ nhất trong dải 0–800 Hz |
| 29,76 dB | Mức suy hao nhỏ nhất trên các điểm được tính từ 1.200 Hz đến gần 4.000 Hz |
| 60,95 dB | Mức suy hao tại đúng 2.000 Hz |

Đừng dùng 60,95 dB làm mức bảo đảm cho toàn dải chắn. Tưởng tượng kiểm tra một lớp học, 29,76 là điểm thấp nhất của nhóm còn 60,95 là điểm của một vị trí cụ thể.

### Hình 3 · Trong bản ghi thật, đỉnh nào đã giảm?

![Phổ tín hiệu trước và sau lọc](../TTVT/Matlab/simulation_output/ket_qua_goc/03_pho_tin_hieu.png)

Trục ngang là Hz, trục dọc là biên độ phổ theo dB so với 1 đơn vị. Tìm ba vị trí 250, 600 và 2.000 Hz. Hai đỉnh đầu gần như giữ nguyên, còn tại 2.000 Hz đường xanh thấp hơn rõ rệt. Nền cao tần cũng hạ xuống.

Có thể kiểm tra bằng biến đổi Fourier trên hai cột `Input_xAdc` và `MATLAB_Output` của CSV thực nghiệm, dùng cách chuẩn hóa phổ một phía như script. Bản ghi có 8.000 mẫu tại 8.000 Hz nên khoảng cách giữa các điểm FFT là 1 Hz.

| Tần số | Trước lọc (dB) | Sau lọc (dB) | Chênh lệch (dB) |
|---|---:|---:|---:|
| 250 Hz | −3,76 | −3,78 | −0,025 |
| 600 Hz | −10,47 | −10,50 | −0,026 |
| 2.000 Hz | −7,96 | −67,59 | −59,63 |

Chênh lệch tính trước khi làm tròn. **Vì sao 59,63 khác 60,95?** Hình 2 tính từ hệ số cho sóng sin ở trạng thái ổn định. Hình 3 lấy FFT của đúng 8.000 mẫu, có quá độ khởi động và dừng khi đầu ra vẫn còn phần đuôi chưa ghi. Bản ghi hữu hạn này không phải toàn bộ tích chập. Hai phép đo trả lời hai câu hỏi khác nhau.

### Hình 4 · Con chip dùng những con số nào?

![Đáp ứng xung và hệ số FIR](../TTVT/Matlab/simulation_output/ket_qua_goc/04_he_so_FIR.png)

Trục ngang là chỉ số hệ số k từ 0 đến 50, không phải Hz. Hai đồ thị biểu diễn cùng một mảng dưới hai kiểu vẽ. Hãy tìm đỉnh giữa k = 25, nhìn sang hai bên tại 24 và 26 rồi tiếp tục tới 23 và 27. Các cột cao bằng nhau theo từng cặp. Các cột âm là những trọng số hợp lệ.

### Hình 5 · Hiệu quả toàn bộ bộ lọc

![SNR trước và sau FIR](../TTVT/Matlab/simulation_output/ket_qua_goc/05_so_sanh_SNR.png)

Cột trước lọc khoảng 4,54 dB, sau lọc khoảng 20,54 dB. Dùng các giá trị chưa làm tròn trong [bảng chỉ số](../TTVT/Matlab/simulation_output/ket_qua_goc/simulation_metrics.csv) cho mức cải thiện 16,00694 dB, tức tỷ số công suất hữu ích trên nhiễu tăng khoảng 39,9 lần. Riêng công suất nhiễu tổng giảm 16,00326 dB. Hai con số gần nhau vì công suất hữu ích được giữ gần nguyên.

**Vì sao có lúc dùng 10 log và lúc dùng 20 log?** Tỷ số công suất dùng 10 log₁₀. Công suất tỷ lệ với bình phương biên độ trong cùng điều kiện nên 10 log₁₀(r²) = 20 log₁₀(r) với r là tỷ số biên độ dương.

## 2.6. Tự kiểm tra bằng MATLAB

Sau khi chạy `Thongtinvotuyen.m`, có thể chạy đoạn dưới trong Command Window. Đoạn này chỉ tính và hiển thị, không cần kết nối bo hay nạp firmware.

```matlab
h = b(:).';
fprintf("So tap = %d, tong = %.12f\n", numel(h), sum(h));
fprintf("Sai lech doi xung = %.3g\n", max(abs(h-fliplr(h))));
S = [sum(h(1:4:end)), sum(h(2:4:end)), ...
     sum(h(3:4:end)), sum(h(4:4:end))];
disp(S)
fprintf("Do loi tai 2000 Hz = %.9f\n", hypot(S(1)-S(3),S(2)-S(4)));

fTest = [250 600 1000 2000];
k = 0:numel(h)-1;
for f0 = fTest
    gain = abs(sum(h .* exp(-1j*2*pi*f0*k/fs)));
    fprintf("%4d Hz   %.9f   %+.3f dB\n", f0, gain, 20*log10(gain));
end

impulse = [1 zeros(1,59)];
response = filter(h,1,impulse);
disp(max(abs(response(1:51)-h)))
disp(response(52:end))
```

Kỳ vọng có 51 tap, tổng gần 1 và sai lệch đối xứng gần 0. Độ lợi tại 2.000 Hz tính bằng hai cách đều gần 0,000896298. Cuối cùng 51 mẫu đầu khớp h và từ phần tử MATLAB thứ 52 trở đi đều bằng 0.

## 2.7. Tự trả lời trước khi xem đáp án

1. **Có cần FFT để lọc trên STM32 không?** Không. Chip chỉ cần lịch sử, hệ số và phép nhân cộng. FFT trong MATLAB để quan sát phổ.
2. **Tại sao 2.000 Hz bị giảm mạnh?** Sau hai mẫu nó đảo dấu. Khi gom theo chu kỳ bốn mẫu, các nhóm có tổng trọng số gần bằng nhau nên tín hiệu đối dấu gần triệt tiêu.
3. **Mọi FIR 51 tap có đáp ứng giống vậy không?** Không. Thay hệ số sẽ thay đổi tần số được giữ và bị giảm.
4. **Tổng hệ số bằng 1 có nghĩa là giữ mọi tần số?** Chỉ bảo đảm giữ DC. Với sóng khác cần xét cả độ lệch pha giữa các mẫu.
5. **Vì sao có trễ 25 mẫu?** Trọng số đối xứng quanh chỉ số 25. Đó là tâm của cửa sổ 0–50.
6. **Trễ 25 mẫu có nghĩa là bỏ 25 kết quả đầu?** Không. Chip vẫn trả đủ 8.000 kết quả. MATLAB chỉ dịch để vẽ khi cần so với tín hiệu sạch.
7. **Tại sao giảm 60,95 dB mà SNR chỉ tăng khoảng 16 dB?** Giá trị đầu dành cho một tần số. Giá trị sau tính cả nhiễu trắng còn lại trong dải thông.
8. **Có thể đổi fs thành 16.000 Hz mà giữ nguyên hệ số không?** Khi đó tần số cắt tính bằng Hz tăng gấp đôi lên 2.000 Hz. Muốn giữ cắt 1.000 Hz phải thiết kế lại với tần số chuẩn hóa 0,125.

**Tóm tắt để trình bày.** Bộ lọc FIR dùng 51 mẫu liên tiếp và 51 trọng số cố định. Cùng một phép nhân cộng nhưng các sóng có tốc độ dao động khác nhau sẽ cộng lại khác nhau. Bộ hệ số Hamming giữ gần nguyên 250 và 600 Hz, giảm khoảng 60,95 dB tại 2.000 Hz và tạo trễ nhóm 25 mẫu. MATLAB đánh giá hiệu quả giảm nhiễu bằng SNR, sau đó kiểm tra kết quả trên chip bằng RMSE.

[Quay lại Chương 1](01_Toan_canh_he_thong.md) · [Xem lại cẩm nang toàn tập](../TONG_HOP_BAN_CHAT_VA_THUC_HANH_STM32_FIR.md)

[Tiếp tục với Chương 3 · Phần cứng và UART](03_Phan_cung_va_UART.md)
