# Chương 5 · Theo dấu từng mẫu từ MATLAB qua STM32 rồi trở về

[← Chương 4](04_Firmware_va_thoi_gian_thuc.md) · [Chương 1](01_Toan_canh_he_thong.md) · [CSV thực nghiệm](../KET_QUA_THUC_NGHIEM_MOI/stm32_usb_results.csv) · [Hệ số FIR](../TTVT/Matlab/simulation_output/ket_qua_goc/fir_coefficients.csv)

Mục tiêu của chương này là giúp bạn mở một dòng bất kỳ trong CSV, tìm được gói chứa nó và giải thích tại sao kết quả lại có giá trị như vậy. Ta dùng năm mẫu, mỗi mẫu trả lời một câu hỏi.

| n | Điều cần tìm hiểu |
|---:|---|
| 0 | Chưa có lịch sử thì tại sao đã lọc được? |
| 3 | Tại sao mã ADC dương mà kết quả âm? |
| 64 | STM32 có nhớ gói trước không? |
| 100 | Cả 51 tích cộng lại bằng bao nhiêu? |
| 496 | Vì sao chênh lệch có thể lớn hơn 0,00005 một chút? |

**Cách đọc chứng cứ.** Mã ADC, xAdc, kết quả MATLAB và kết quả STM32 sau chia lấy từ CSV lưu sẵn. Các byte HEX được dựng lại từ dữ liệu và giao thức. Các giá trị float bên trong chip là kết quả tái tính theo mã C và lệnh trong ELF, không phải số đọc từ debugger. Không có bản ghi logic analyzer của từng bit trong phép kiểm tra này.

## 5.0. Mở một dòng CSV đúng cách

| Tên cột | Đơn vị và nguồn |
|---|---|
| Sample | n, bắt đầu tại 0 |
| ADC_Code | Mã 12-bit do MATLAB mô phỏng |
| Input_xAdc | Giá trị đã khử dịch mức và trả về thang tín hiệu trên PC |
| STM32_Output | Số nguyên nhận qua UART chia cho 10.000 |
| MATLAB_Output | Kết quả `filter(b,1,xAdc)` chưa dịch thời gian |
| Difference | STM32_Output − MATLAB_Output, có dấu |

Ba hệ đếm xuất hiện cùng lúc. Chỉ số mẫu n và sequence của giao thức bắt đầu từ 0. MATLAB đánh số phần tử từ 1. CSV có dòng tiêu đề. Do đó, mẫu n = 100 là phần tử MATLAB 101 và dòng văn bản 102 khi tính cả tiêu đề.

```text
t (ms)             = n × 0,125
sequence           = phần nguyên của n / 64
i trong gói        = n % 64
offset yêu cầu     = 7 + 2i
offset phản hồi    = 7 + 4i
ô ghi bộ đệm FIR   = n % 51   nếu bắt đầu ở 0 và đã nhận liên tục
```

Offset đánh số từ 0 và tính từ đầu từng khung, bao gồm 7 byte tiêu đề. Trong mảng MATLAB, cộng 1 để chuyển offset thành vị trí phần tử.

| n | Thời gian tín hiệu (ms) | seq | i | Offset ADC | Offset kết quả | Ô ghi |
|---:|---:|---:|---:|---|---|---:|
| 0 | 0 | 0 | 0 | 7–8 | 7–10 | 0 |
| 3 | 0,375 | 0 | 3 | 13–14 | 19–22 | 3 |
| 63 | 7,875 | 0 | 63 | 133–134 | 259–262 | 12 |
| 64 | 8 | 1 | 0 | 7–8 | 7–10 | 13 |
| 100 | 12,5 | 1 | 36 | 79–80 | 151–154 | 49 |
| 496 | 62 | 7 | 48 | 103–104 | 199–202 | 37 |
| 7.999 | 999,875 | 124 | 63 | 133–134 | 259–262 | 43 |

Mốc 12,5 ms của mẫu 100 nằm trên trục thời gian của tín hiệu. Đây không phải thời gian thực đo được từ lúc nhấn Run tới lúc chip nhận mẫu đó.

## 5.1. Mẫu n = 0 · Thử tính từ đầu bằng tay

### Bước 1. MATLAB có gì?

Dòng đầu tiên trong CSV dùng dấu chấm làm dấu thập phân.

```text
0,2128,0.0833890316661835,0.0001,6.01091151534615e-05,3.98908848465385e-05
```

PC giữ lại đáp án để chấm. Mã gửi xuống là 2128, được lưu dưới dạng uint16.

### Bước 2. Vì sao 2128 thành 50 08?

Chia 2.128 cho 256 được thương 8, dư 80. Byte cao 8 viết hex là 08. Byte thấp 80 viết hex là 50. Số đầy đủ là 0x0850. Little-Endian truyền byte thấp trước.

```text
46 49 52 31 | 00 00 | 40 | 50 08 | 9C 0A | …
 F  I  R  1    seq 0   64    n=0     n=1
```

CP2102 chuyển hai byte sang UART. Sau khi nhận đủ cả gói, firmware biết sequence bằng 0, xóa lịch sử, đặt chỉ số ghi về 0 rồi ghép lại 0x50 + (0x08 << 8) = 2.128.

### Bước 3. Từ mã ADC đến tín hiệu quanh 0

```text
V = 2128 × 3,3 / 4095 ≈ 1,714871795 V
V − 1,65 ≈ 0,064871795 V
x[0] = (V − 1,65) / 0,777941577874 ≈ 0,083389032
```

Hãy chú ý ba đại lượng có đơn vị khác nhau. 2128 là mã số. 1,71487 là điện áp mô phỏng theo volt. 0,083389 là giá trị đã trở về thang tín hiệu mà bộ lọc sử dụng.

### Bước 4. Tính FIR khi lịch sử bằng 0

```text
Hệ số      h[0]          h[1]    h[2]    …    h[50]
Dữ liệu    0,083389      0       0       …    0
```

Tổng của 51 tích chỉ còn h[0]x[0]. Với h[0] = 0,000720827595, MATLAB được y[0] ≈ 0,00006010911515. Mô phỏng float32 cho khoảng 0,00006010910874. Sự chênh lệch ở đây rất nhỏ so với bước truyền.

### Bước 5. Phản hồi và sai số

```text
float32 × 10.000 ≈ 0,601091
làm tròn → 1 → 01 00 00 00
MATLAB chia lại → 0,0001
e[0] = 0,0001 − 0,00006010911515 ≈ +0,00003989088485
```

Nếu chỉ thấy 0,0001 và 0,00006011, có thể bạn nghĩ phép nhân sai đáng kể. Nhưng giữa 0 và 0,0001, số gần 0,00006011 hơn là 0,0001. Đây chính là giá trị gần nhất mà định dạng truyền có thể biểu diễn.

## 5.2. Ba mẫu giúp hiểu trạng thái, dấu và 51 hệ số

### A. Mẫu n = 3 · Vì sao số dương cho kết quả âm?

Mã 2397 → 5D 09 → 1,931648 V → x[3] ≈ 0,362043. Bốn giá trị đầu vào x[0] đến x[3] đều dương. Nhưng một số trọng số âm.

```text
 y[3] = h[0]x[3] + h[1]x[2] + h[2]x[1] + h[3]x[0]
      ≈ 0,000720828 × 0,362043
        + gần 0
        − 0,000925047 × 0,692492
        − 0,001626164 × 0,083389
      ≈ −0,0005152205
```

Hai đóng góp âm lớn hơn phần dương. Chip nhân 10.000 được khoảng −5,1522, làm tròn thành −5, đóng gói FB FF FF FF. MATLAB đọc int32 rồi chia 10.000 được −0,0005. Sai số là −0,0005 − (−0,0005152205) = **+0,0000152205**. Một đầu ra âm vẫn có thể có sai số dương.

### B. Mẫu n = 64 · Khoảnh khắc chuyển gói

Gói 0 vừa kết thúc tại x[63]. Gói 1 có tiêu đề `46 49 52 31 01 00 40` và bắt đầu bằng `1A 07`, tức 1.818. Giá trị sau quy đổi là −0,237736432. Đây là mẫu đầu của gói mới, nhưng đã là mẫu thứ 65 của tín hiệu.

| Cách xử lý | Các mẫu tham gia | Kết quả trước khi đóng gói | PC sẽ nhận |
|---|---|---:|---:|
| Giữ lịch sử đúng | x[64] đến x[14] | +0,4970643274 | +0,4971 |
| Giả sử xóa nhầm | Chỉ còn x[64] | −0,0001713670 | −0,0002 |

CSV ghi **+0,4971**. Việc chênh cả dấu và gần nửa đơn vị giúp ta nhận ra ngay lỗi xóa lịch sử nếu nó xảy ra. Mẫu này còn cho thấy đầu ra có thể dương dù đầu vào hiện tại âm vì 50 mẫu phía trước vẫn đóng góp.

### C. Mẫu n = 100 · Tính đủ 51 tap

**Tìm vị trí.** 100 = 1 × 64 + 36. Đây là gói có sequence 1, mẫu thứ 37 trong gói. Giao thức dùng vị trí 36 vì đếm từ 0. Vị trí ghi SRAM là 100 % 51 = 49.

```text
ADC = 2617 = 0x0A39 → 39 0A
V ≈ 2,108937729 V
x[100] ≈ 0,5899385532
```

**Đọc lịch sử.** Gói 0 cung cấp x[50] đến x[63], gồm 14 mẫu. Gói 1 cung cấp x[64] đến x[100], gồm 37 mẫu. Tổng cộng 51. Tâm ở x[75], tức thời điểm 9,375 ms.

| k | Mẫu sử dụng | x[n−k] | h[k] | Tích xấp xỉ |
|---:|---|---:|---:|---:|
| 0 | x[100] | +0,589939 | +0,000721 | +0,000425244 |
| 1 | x[99] | +0,005697 | ≈ 0 | ≈ 0 |
| 2 | x[98] | +0,375510 | −0,000925 | −0,000347364 |
| 24 | x[76] | +0,299890 | +0,224442 | +0,067307722 |
| 25 | x[75] | −0,168332 | +0,250199 | −0,042116543 |
| 26 | x[74] | +0,329931 | +0,224442 | +0,074050119 |
| 50 | x[50] | −0,746358 | +0,000721 | −0,000537995 |

Tích tính trước khi làm tròn các cột để hiển thị. Để kiểm tra đủ cả 51 số mà không phải nhìn 51 dòng, cộng thành ba nhóm liên tiếp.

| Nhóm | Số tích | Tổng theo dữ liệu tham chiếu |
|---|---:|---:|
| k = 0…23 | 24 | 0,023583908575 |
| k = 24…26 | 3 | 0,099241297235 |
| k = 27…50 | 24 | 0,160572005752 |
| **Cộng** | **51** | **0,283397211563** |

Cộng các giá trị đầy đủ rồi làm tròn ở cuối nên có thể chênh một đơn vị ở chữ số cuối so với cộng ba dòng đã hiển thị. Phân nhóm chỉ để giải thích tổng tham chiếu. Firmware vẫn cộng lần lượt theo k. Tái tính float32 theo ELF được khoảng 0,2833971977. Khi nhân 10.000 trên float32, nhận 2.833,9719238 và làm tròn thành 2.834.

```text
2834 = 0x00000B12 → 12 0B 00 00
MATLAB đọc 2834 rồi chia 10000 → 0,2834
e[100] = 0,2834 − 0,283397211562646
       ≈ +0,000002788437354
```

Đây cũng là ví dụ cho thấy trễ nhóm không có nghĩa là y[100] phải bằng x[75]. Mẫu x[75] còn nhiễu, còn y[100] là tổng có trọng số của toàn bộ cửa sổ quanh nó.

## 5.3. Kiểm tra toàn bộ 8.000 mẫu

![So sánh MATLAB và STM32 trong 40 ms đầu của bản ghi](../KET_QUA_THUC_NGHIEM_MOI/06_doi_chieu_MATLAB_STM32.png)

Trên hình, đầu vào ADC màu xám, kết quả MATLAB nét đứt đen và kết quả STM32 màu xanh. Hình minh họa 40 ms đầu. Hai đường đầu ra rất sát nhau nên có thể che nhau. Muốn kết luận trên toàn bộ bản ghi, cần tính sai số bằng CSV.

### A. Mẫu cuối cho biết gì?

n = 7.999 tương ứng gói 124, vị trí 63. ADC = 1.407 → 7F 05. MATLAB dự kiến 0,7291847983, STM32 trả số nguyên 7.292 → 7C 1C 00 00 → 0,7292. Sai số khoảng +0,0000152017. Đếm cả n = 0 thì có đúng 8.000 đầu ra.

### B. RMSE và sai số cực đại khác nhau thế nào?

```text
e[n] = STM32_Output[n] − MATLAB_Output[n]
RMSE = √(tổng e[n]² / 8000)
MaxAbs = giá trị lớn nhất của |e[n]|
```

Bình phương để các lỗi trái dấu không bù trừ. Chia cho số mẫu để lấy trung bình. Lấy căn để kết quả trở về đơn vị tín hiệu. RMSE phản ánh mức sai số chung. MaxAbs giúp tìm trường hợp lệch nhiều nhất.

| Kiểm tra lại trên dữ liệu lưu sẵn | Kết quả |
|---|---:|
| Sample liên tục từ 0 đến 7.999 | 8.000 dòng |
| RMSE | 0,00002880290228 |
| Ngưỡng RMSE của dự án | 0,0001 |
| MaxAbs | 0,00005008637034 |
| Chỉ số có MaxAbs | n = 496 |
| Số mẫu có sai số tuyệt đối lớn hơn 0,00005 | 5 |
| Chỉ số của năm mẫu đó | 139, 496, 2.262, 7.301, 7.865 |

RMSE bằng khoảng 28,8% ngưỡng cho phép. Con số này không phải tỷ lệ phần trăm sai của dạng sóng.

### C. Vì sao RMSE gần 2,887 × 10⁻⁵?

Đầu ra sau truyền nằm trên các nấc cách nhau Δ = 1/10.000 = 0,0001. Khi làm tròn đến nấc gần nhất trong mô hình lý tưởng, khoảng cách lớn nhất là nửa bước. Nếu sai số làm tròn phân bố đều từ −Δ/2 đến +Δ/2 thì trung bình bình phương bằng Δ²/12 và RMS bằng Δ/√12 ≈ 0,0000288675.

Số đo 0,0000288029 gần với dự báo đó. Đây là lý do hợp lý để cho rằng lượng tử hóa đầu ra chiếm phần lớn sai số. Giả thiết phân bố đều không buộc bản ghi hữu hạn phải cho đúng y hệt công thức.

### D. Điều tra mẫu n = 496 · Vì sao có năm mẫu vượt nửa bước?

MATLAB tính −0,331749913629656. Hai nấc gần nhất là −0,3317 và −0,3318. Điểm giữa là −0,33175.

```text
−0,3318             −0,33175             −0,3317
   |--------------------|--------------------|
                       ↑ ↑
        float32 gần đây   MATLAB gần đây
```

Hai phép tính rất sát nhau nhưng nằm khác phía điểm giữa. Tái hiện theo thứ tự của firmware cho kết quả float32 khoảng −0,33175000548. Nhân 10.000 ở độ chính xác float32 cho đúng −3.317,5. Nhánh số âm trừ 0,5 rồi ép kiểu, nên chip gửi −3.318. PC thu −0,3318.

```text
e[496] = −0,3318 − (−0,331749913629656)
       = −0,000050086370344…
```

Nửa bước giới hạn sai số của phép làm tròn lý tưởng đối với chính số đem làm tròn. Ở đây ta còn so với một số tham chiếu khác tính bằng double. Sai số cộng thêm khoảng 8,64 × 10⁻⁸ tại mẫu này giải thích vì sao tổng chênh lệch có thể vượt 0,00005 đôi chút.

### E. Kiểm tra chéo mã nguồn, firmware và CSV

1. Cả 51 hệ số trong header trùng với hệ số CSV sau khi chuyển về float32. Dãy 204 byte của chúng xuất hiện liên tiếp trong [TTVT_UART.bin](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/TTVT_UART.bin) tại offset 5.300 byte tính từ đầu file.
2. Dùng các hệ số CSV và cột Input_xAdc tính lại 8.000 phép tích chập trực tiếp. Chênh lệch tuyệt đối lớn nhất so với MATLAB_Output khoảng 5,56 × 10⁻¹⁵.
3. Mã máy trong [ELF](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/TTVT_UART.elf) có `vfma.f32` ở 0x080005E8. Mô phỏng phép nhân cộng gộp, quy đổi ADC, nhân 10.000 và làm tròn theo C cho **8.000/8.000 số nguyên trùng CSV**.
4. Thử riêng cách làm tròn tích trước khi cộng cho 7.998/8.000 số nguyên trùng. Hai trường hợp khác nhau là n = 496 và n = 7.865. Điều này không mâu thuẫn với năm mẫu vượt nửa bước. Hai phép kiểm tra dùng hai tiêu chuẩn khác nhau.

| n | Làm tròn tích trước rồi cộng | Nhân cộng gộp | Số nguyên từ CSV |
|---:|---:|---:|---:|
| 496 | −3.317 | −3.318 | −3.318 |
| 7.865 | −139 | −138 | −138 |

**Phạm vi kết luận.** Hai bản CSV ở thư mục kết quả và simulation_output trùng nhau từng byte. Script MATLAB có kiểm tra tiêu đề, sequence và count trước khi lưu. Cẩm nang ghi nhận lượt truyền hoàn tất. CSV không lưu lại tiêu đề hay mọi cờ lỗi UART nên riêng CSV không thể chứng minh đường dây chưa từng nhiễu một bit. Phần rà soát này dùng dữ liệu và firmware đã lưu, không nạp lại bo hay đo thời gian mới.

## 5.4. Tự đối chiếu trên MATLAB, không cần nối bo

Đặt thư mục làm việc MATLAB tại gốc project, nơi có hai thư mục `TTVT` và `KET_QUA_THUC_NGHIEM_MOI`. Đoạn dưới chỉ đọc dữ liệu. Kết quả `filter` ở đây là tham chiếu double.

```matlab
T = readtable(fullfile("KET_QUA_THUC_NGHIEM_MOI","stm32_usb_results.csv"));
B = readtable(fullfile("TTVT","Matlab","simulation_output","ket_qua_goc","fir_coefficients.csv"));
h = B.Coefficient(:);
assert(numel(h)==51 && isequal(T.Sample,(0:7999).'));
ref = filter(h,1,T.Input_xAdc);
e = T.STM32_Output - T.MATLAB_Output;
[peak,idx] = max(abs(e));
fprintf("RMSE = %.10g, max = %.10g, n = %d\n",sqrt(mean(e.^2)),peak,idx-1);
fprintf("Chenhlech tham chieu = %.3g\n",max(abs(ref-T.MATLAB_Output)));
disp(T(abs(e)>5e-5,["Sample","STM32_Output","MATLAB_Output","Difference"]))

n = 100;
k = (0:50).';
samples = T.Input_xAdc(n+1-k);
products = h .* samples;
disp(table(k,samples,h,products))
fprintf("Tong 51 tich = %.12f\n",sum(products));
fprintf("Neu xoa lich su tai n=64: %.9f\n",h(1)*T.Input_xAdc(65));
```

Kỳ vọng RMSE khoảng 2,88029 × 10⁻⁵, MaxAbs ở n = 496, năm dòng vượt nửa bước và tổng 51 tích tại n = 100 gần 0,283397211563. Đoạn mã này không mô phỏng lệnh FMA của chip. Phép đối chiếu float32 được mô tả ở mục 5.3.E. Trong lần rà soát cuối, 125 gói được dựng lại từ CSV, giải mã từng uint16, ghi vào bộ đệm vòng 51 ô và cộng lần lượt từ k = 0 đến 50. Kết quả được đóng thành 125 khung OUT1 rồi đọc lại dưới dạng int32. Toàn bộ 8.000 mẫu sau chia khớp cột STM32_Output. Đây là kiểm tra ngoại tuyến.

## 5.5. Tự kiểm tra trước khi bảo vệ

1. **Có 8.000 mẫu thì mẫu cuối là bao nhiêu?** 7.999 vì bắt đầu từ 0.
2. **Tại sao n = 100 nằm ở vị trí 36 trong gói 1 nhưng ô RAM 49?** Một phép chia lấy dư theo 64 để định vị gói, một phép theo 51 để định vị lịch sử.
3. **Mẫu nào giúp phát hiện lỗi reset qua gói?** n = 64. Nếu xóa nhầm, đầu ra đổi từ +0,4971 thành −0,0002.
4. **Vì sao không dịch trước 25 mẫu khi tính RMSE?** Hai kết quả cùng có trễ nhóm. Chỉ dịch để so dạng sóng với tín hiệu sạch.
5. **Vì sao 8.000 kết quả khớp mô phỏng mà RMSE vẫn khác 0?** Phép kiểm tra thứ nhất so hai kết quả đã đóng gói cùng quy tắc. RMSE lại so số sau truyền với tham chiếu double chưa đóng gói.
6. **Có thể nói đã chứng minh ADC phần cứng hoạt động đúng chưa?** Chưa. Tín hiệu vào là mã ADC mô phỏng và được phát lại qua UART.

**Cách tóm tắt trước hội đồng.** Em dùng cùng 8.000 mã ADC để đối chiếu bộ lọc FIR trên STM32 và MATLAB. Em kiểm tra cả lúc khởi động, ranh giới gói và trạng thái đủ lịch sử. RMSE đo từ dữ liệu đã lưu khoảng 2,88 × 10⁻⁵, thấp hơn ngưỡng 10⁻⁴. Mô phỏng lại theo phép tính float32 của firmware cho cùng 8.000 số nguyên đầu ra. Phép thử xác nhận phần tính toán trên bản ghi này, còn thu ADC liên tục ở 8 kHz cần kiểm chứng riêng.

[Chương 1](01_Toan_canh_he_thong.md) · [Chương 2](02_Ban_chat_FIR.md) · [Chương 3](03_Phan_cung_va_UART.md) · [Chương 4](04_Firmware_va_thoi_gian_thuc.md)
