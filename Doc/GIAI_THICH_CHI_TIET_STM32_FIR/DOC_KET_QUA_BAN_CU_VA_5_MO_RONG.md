# Đọc đồ thị và giải thích kết quả FIR trên MATLAB và STM32

**Đọc theo thứ tự** [Bản cũ](#goc) · [1. Chọn bộ lọc](#mr1) · [2. Monte Carlo](#mr2) · [3. Doppler](#mr3) · [4. DWT](#mr4) · [5. BPSK](#mr5) · [Tự kiểm tra trước khi báo cáo](#chot)

Tài liệu này dùng khi đã có đồ thị và muốn hiểu từng con số. Để chạy chương trình, xem [hướng dẫn thực hành bản cũ](THUC_HANH_TU_NAP_CODE_DEN_5_MO_RONG.md) và [hướng dẫn 5 bài mở rộng](../THUC_HANH_MO_RONG/README.md). Trong VS Code, nhấn **Ctrl + Shift + V** để xem ảnh và bảng. Các hình được liên kết tương đối với project nên hãy giữ tệp này trong thư mục hiện tại.

<a id="goc"></a>

# Phần I. Đọc kết quả phiên bản cũ

## 1. Ba câu hỏi cần trả lời

| Câu hỏi | Mở hình nào trước? | Kết quả của bản ghi ngày 23/12/2026 |
|---|---|---|
| Bộ lọc giữ tín hiệu và giảm nhiễu đến mức nào? | 02, 03, 05 rồi 08, 09 | SNR từ 4,5378 lên khoảng 20,5448 dB |
| STM32 có tính đúng như MATLAB? | 06, khung dưới 10 và 11 | RMSE trên 8.000 mẫu bằng 0,000028803, dưới ngưỡng 0,0001 |
| Có thể suy ra đặc tính bộ lọc từ dữ liệu bo trả về không? | 12, 13 | Ước lượng được một mô hình FIR 51 hệ số và kiểm tra trên 2.000 mẫu cuối |

**Phạm vi thực nghiệm.** MATLAB tạo tín hiệu sạch gồm hai sóng 250 và 600 Hz, cộng nhiễu sin 2.000 Hz và nhiễu trắng, sau đó mô phỏng ADC 12 bit. STM32 thực sự nhận mã ADC qua UART, thực hiện FIR và gửi kết quả về. Các hình kiểm chứng xử lý số trên chip. Dự án chưa đo điện áp ở chân ADC hay truyền tín hiệu qua kênh vô tuyến thật.

Hai tệp dùng để phân tích là [simulation_results.mat](../TTVT/Matlab/simulation_output/simulation_results.mat) và [stm32_usb_results.csv](../TTVT/Matlab/simulation_output/stm32_usb_results.csv). Dùng đúng cặp của cùng phép thử. Bảng số dưới đây phản ánh dữ liệu tại thời điểm viết. Nếu chạy lại, lấy số mới từ CSV đi kèm hình.

| Bộ hình | Nội dung | Thư mục |
|---|---|---|
| B2 và B3 | 5 hình mô phỏng gốc và hình đối chiếu 06 | [ket_qua_goc](../TTVT/Matlab/simulation_output/ket_qua_goc) |
| B2.1 | 7 hình phân tích MATLAB, có thêm 05a và 05b | [analysis_matlab](../TTVT/Matlab/simulation_output/analysis_matlab) |
| B3.1 | 7 hình 07–13. Đọc khung trên của STM32 trước, khung dưới để đối chiếu | [analysis_stm32](../TTVT/Matlab/simulation_output/analysis_stm32) |

Các số 01–05 lặp lại vì B2.1 vẽ lại dữ liệu B2 theo bố cục chi tiết hơn. Với B2.1 và B3.1, đường xanh dương thường là đầu ra MATLAB, cam là STM32, xanh lá là tín hiệu sạch, xám là đầu vào ADC. Riêng hình 06 và các bài mở rộng, đọc chú giải ngay trong hình.

## 2. B2 và B2.1 · Bộ lọc trên MATLAB làm được gì?

### 2.1. Hình 01 · Tín hiệu có bám theo dạng sóng sạch?

[Hình 01 gốc](../TTVT/Matlab/simulation_output/ket_qua_goc/01_tin_hieu_thoi_gian.png) chồng các đường lên nhau. Bản chi tiết bên dưới tách chúng thành ba khung.

![Hình 01 MATLAB, tín hiệu sạch, đầu vào ADC và đầu ra sau bù trễ](../TTVT/Matlab/simulation_output/analysis_matlab/01_tin_hieu.png)

1. **Khung trên** là dạng sóng muốn thu lại. Nó không có dạng sin đơn vì chứa hai tần số. Một chu kỳ 250 Hz kéo dài 4 ms, còn 600 Hz khoảng 1,67 ms.
2. **Khung giữa** là đầu vào ADC. Tìm các gợn nhanh trên đường bao. Riêng thành phần 2.000 Hz lặp sau 0,5 ms, tức 4 mẫu ở 8 kHz.
3. **Khung dưới** chồng đầu ra sau lọc lên tín hiệu sạch. Quan sát các đỉnh, đáy và vị trí qua mức 0. Đường ra bám sát hơn nhưng còn dao động nhỏ vì một phần nhiễu trắng nằm trong dải thông.

Trục ngang chỉ hiển thị **40 ms đầu** của bản ghi 1 giây. Trục đứng dùng đơn vị tín hiệu sau quy đổi. Giá trị âm ở đây hoàn toàn phù hợp với ADC mô phỏng 0–3,3 V vì MATLAB đã trừ mức giữa 1,65 V và chia cho hệ số quy đổi.

**Vì sao phải bù trễ?** FIR đối xứng bậc 50 có trễ nhóm 50/2 = 25 mẫu. Mỗi mẫu cách nhau 1/8.000 giây nên trễ bằng 3,125 ms. Để so với tín hiệu sạch tại n, lấy đầu ra tại n + 25. Phép căn chỉnh chỉ phục vụ phân tích. Bộ lọc trên bo vẫn có độ trễ này.

### 2.2. Hình 02 · Tần số nào đi qua, tần số nào bị giảm?

[Hình 02 gốc](../TTVT/Matlab/simulation_output/ket_qua_goc/02_dap_ung_tan_so.png) · [Bảng chỉ số thiết kế](../TTVT/Matlab/simulation_output/ket_qua_goc/simulation_metrics.csv)

![Hình 02, độ lớn tuyến tính, độ lợi dB và pha](../TTVT/Matlab/simulation_output/analysis_matlab/02_dap_ung_tan_so.png)

- **Trên, độ lớn tuyến tính**. Giá trị 1 nghĩa là giữ biên độ, 0,5 nghĩa là còn một nửa.
- **Giữa, độ lợi dB**. Đọc tại tần số quan tâm. Công thức là 20 log₁₀ của tỷ số biên độ ra/vào. Độ lợi âm biểu thị suy giảm.
- **Dưới, pha**. Đoạn pha gần đường thẳng trong dải thông phù hợp với trễ nhóm gần như không đổi. Các bước nhảy pha ở điểm biên độ rất nhỏ trong dải chắn ít có ý nghĩa đối với tín hiệu được giữ lại.

| Tần số | Độ lợi theo B2.1 | Diễn giải |
|---|---:|---|
| 250 Hz | +0,0078 dB | Thành phần hữu ích thứ nhất gần như giữ nguyên |
| 600 Hz | +0,0122 dB | Thành phần hữu ích thứ hai cũng gần như giữ nguyên |
| 1.000 Hz | −6,0052 dB | Biên độ còn khoảng 50%, công suất còn khoảng 25% |
| 2.000 Hz | −60,9510 dB | Biên độ còn khoảng 0,09% so với đầu vào của riêng thành phần này |

**Mốc 1 kHz không phải ranh giới đóng mở tức thì.** Dự án đo dải thông từ 0 đến 800 Hz, dải chắn từ 1.200 đến 4.000 Hz. Khoảng giữa là vùng chuyển tiếp dùng để đánh giá thiết kế này. Một tín hiệu 999 Hz vẫn có thể bị giảm đáng kể.

**Gợn đỉnh–đỉnh 0,3135 dB lấy từ đâu?** Trong dải 0–800 Hz, lấy độ lợi dB lớn nhất trừ độ lợi dB nhỏ nhất. Đây là kết quả đo từ đáp ứng của bộ hệ số đã thiết kế, không phải biên độ nhiễu do người dùng đặt. Suy hao tối thiểu 29,759 dB được lấy tại điểm lọc yếu nhất trong toàn dải chắn. Con số 60,951 dB chỉ áp dụng tại 2 kHz.

### 2.3. Hình 03 · Nhìn phổ để kiểm tra đúng thành phần bị loại

[Hình 03 gốc](../TTVT/Matlab/simulation_output/ket_qua_goc/03_pho_tin_hieu.png)

![Hình 03, phổ một phía của ba tín hiệu](../TTVT/Matlab/simulation_output/analysis_matlab/03_pho_fft.png)

Đọc thẳng từ trên xuống tại cùng một tần số. Ở 250 và 600 Hz, hai đỉnh xuất hiện từ tín hiệu sạch đến đầu ra. Ở 2.000 Hz, đỉnh lớn xuất hiện khi thêm nhiễu rồi hạ mạnh sau lọc. Nền phổ ở vùng thấp vẫn còn vì bộ lọc thông thấp cho cả nhiễu trong dải đi qua.

FFT dùng 8.000 mẫu ở 8.000 Hz, nên khoảng cách hai vạch tần số là 1 Hz. Phổ một phía kết thúc tại 4.000 Hz. Hình 03 và 08 dùng cùng quy ước chuẩn hóa, không nhân cửa sổ bổ sung trước FFT. Cửa sổ Hamming ở bước thiết kế FIR là một thao tác khác.

**Phân biệt hình 02 và 03.** Hình 02 mô tả bộ lọc sẽ tác động thế nào lên từng tần số. Hình 03 mô tả những gì thực sự có trong bản ghi. Chênh lệch đỉnh FFT ở 2 kHz có thể khác 60,951 dB do quá độ đầu bản ghi, nhiễu và độ dài quan sát.

### 2.4. Hình 04 · Đọc 51 hệ số và giải thích độ trễ

[Hình 04 gốc](../TTVT/Matlab/simulation_output/ket_qua_goc/04_he_so_FIR.png) · [Bảng hệ số](../TTVT/Matlab/simulation_output/ket_qua_goc/fir_coefficients.csv) · [Header C](../TTVT/Matlab/simulation_output/ket_qua_goc/fir_coefficients.h)

![Hình 04, hệ số FIR theo chỉ số k](../TTVT/Matlab/simulation_output/analysis_matlab/04_he_so_fir.png)

Trục ngang là chỉ số hệ số k từ 0 đến 50. Đếm cả hai đầu được 51 hệ số. Hai khung vẽ cùng dữ liệu dưới dạng que và cột. Tại tâm, h[25] ≈ 0,25020. Hai bên có h[24] = h[26] ≈ 0,22444. Tổng quát, h[k] = h[50−k]. Chính tính đối xứng này tạo pha tuyến tính và trễ nhóm 25 mẫu.

Bắt đầu một bản ghi mới, firmware xóa lịch sử mẫu trước đó để khớp điều kiện đầu bằng 0 của MATLAB. Các hệ số h[k] được giữ nguyên. Không reset lịch sử ở mỗi gói 64 mẫu vì các gói trong một bản ghi phải nối tiếp nhau.

### 2.5. Hình 05 · SNR tăng bao nhiêu?

[Hình 05 gốc](../TTVT/Matlab/simulation_output/ket_qua_goc/05_so_sanh_SNR.png) · [Bảng chỉ số MATLAB](../TTVT/Matlab/simulation_output/analysis_matlab/metrics.csv)

![Hình 05, SNR trước và sau lọc](../TTVT/Matlab/simulation_output/analysis_matlab/05_snr.png)

SNR = 10 log₁₀(công suất tín hiệu hữu ích / công suất nhiễu). Bỏ 51 mẫu đầu. Ở đầu vào lấy tín hiệu sạch làm chuẩn. Ở đầu ra lấy tín hiệu sạch đã đi qua chính bộ lọc làm chuẩn. Nhờ vậy phần tín hiệu bị bộ lọc thay đổi được tách khỏi phần nhiễu còn dư.

- Trước lọc đạt 4,5378 dB. Sau lọc đạt 20,5448 dB.
- Mức tăng là **16,0069 dB**, tương ứng tỷ số công suất tín hiệu trên nhiễu được cải thiện khoảng 39,9 lần.
- Mức giảm công suất nhiễu toàn bản ghi trên miền đánh giá là 16,0033 dB. Nó khác mức giảm riêng tại 2 kHz vì nhiễu trắng trải trên nhiều tần số.

### 2.6. Hình 05a và 05b · Còn lệch bao nhiêu so với tín hiệu sạch?

[Hình 05a theo thời gian](../TTVT/Matlab/simulation_output/analysis_matlab/05a_sai_so.png) · [Hình 05b phân bố sai lệch](../TTVT/Matlab/simulation_output/analysis_matlab/05b_histogram.png)

Hình 05a vẽ `yMATLAB[n+25] − s[n]`. Trục ngang giúp tìm lúc sai lệch lớn. Hình 05b gom chính các sai lệch này vào 50 khoảng. Trục đứng là số mẫu trong mỗi khoảng. Một cột cao gần 0 cho thấy nhiều mẫu có sai lệch nhỏ. Quan sát cả độ rộng và hai đuôi để tránh bỏ sót mẫu lệch lớn.

Dùng 7.950 mẫu, từ n = 25 đến 7.974 theo chỉ số bắt đầu từ 0. RMS so với tín hiệu sạch là **0,04756**, trung bình khoảng −0,0000745. Trung bình gần 0 có thể do sai lệch dương và âm bù nhau. RMS vẫn phản ánh độ lớn của sai lệch. Ngưỡng 0,0001 của B3 chỉ áp dụng cho chênh lệch giữa hai cách triển khai FIR.

## 3. B3 và B3.1 · Đọc kết quả thực nghiệm STM32

### 3.1. Hình 06 · Hai đầu ra có khớp nhau?

![Hình 06, tín hiệu ADC và hai đầu ra FIR cùng chỉ số](../TTVT/Matlab/simulation_output/ket_qua_goc/06_doi_chieu_MATLAB_STM32.png)

> **Lưu ý chọn ảnh cho báo cáo:** Có 2 bản `06_doi_chieu_MATLAB_STM32.png`. Nên chèn bản [KET_QUA_THUC_NGHIEM_MOI/06_doi_chieu_MATLAB_STM32.png](../KET_QUA_THUC_NGHIEM_MOI/06_doi_chieu_MATLAB_STM32.png) (~190 KB, 2 subplot có kèm đồ thị sai số) thay vì bản trong `ket_qua_goc/` (~141 KB, chỉ 1 subplot).

Đường xám là đầu vào ADC, đường xanh và đen nét đứt là hai đầu ra. Nếu chỉ nhìn thấy một đường đầu ra ở nhiều đoạn, hãy phóng to hoặc chuyển sang hình 10. Hai bộ lọc có cùng độ trễ nên so trực tiếp tại n, không dịch riêng bên nào.

Ví dụ lấy từ [CSV thực nghiệm](../TTVT/Matlab/simulation_output/stm32_usb_results.csv), tại **n = 496** (dòng dữ liệu MATLAB thứ 497), STM32 trả −0,3318, MATLAB cho −0,3317499136. Lấy STM32 trừ MATLAB được khoảng −0,0000500864. Đây là mẫu có sai số tuyệt đối lớn nhất, nằm ngoài phạm vi 40 ms đầu của hình 06 vì 496/8.000 = 62 ms.

| Chỉ số trong [metrics.csv của STM32](../TTVT/Matlab/simulation_output/analysis_stm32/metrics.csv) | Kết quả | Cách kết luận |
|---|---:|---|
| Samples | 8.000 | Kiểm tra thêm cột Sample liên tục 0–7.999 |
| RMSE | 2,88029 × 10⁻⁵ | Căn trung bình bình phương sai số, đạt ngưỡng dưới 10⁻⁴ |
| MaxAbs và PeakSample | 5,00864 × 10⁻⁵ tại n = 496 | Độ lệch lớn nhất và vị trí |
| MeanError | −3,02057 × 10⁻⁷ | Sai lệch trung bình rất nhỏ trong lượt này |
| PassRMSE | 1 | Đạt tiêu chí RMSE của dự án |

8.000 mẫu tương ứng 125 gói × 64 mẫu. Chương trình kiểm tra tiêu đề, thứ tự và số mẫu khi truyền. CSV chỉ lưu dữ liệu từng mẫu nên cần nhật ký chạy nếu muốn chứng minh chi tiết trạng thái từng gói.

### 3.2. Đọc lần lượt 7 hình STM32

| Hình | Khung trên · Đọc riêng STM32 | Khung dưới · Đối chiếu MATLAB |
|---|---|---|
| [07 · Dạng sóng](../TTVT/Matlab/simulation_output/analysis_stm32/07_tin_hieu.png) | So đường cam với tín hiệu sạch và đầu vào có nhiễu | Cùng bù 25 mẫu cho hai đầu ra. Kiểm tra đỉnh và điểm qua 0 |
| [08 · Phổ FFT](../TTVT/Matlab/simulation_output/analysis_stm32/08_pho_fft.png) | Quan sát đỉnh 2 kHz hạ xuống và hai đỉnh hữu ích còn lại | So phổ ở cùng tần số. Vùng biên độ rất nhỏ có thể lộ khác biệt do làm tròn |
| [09 · SNR](../TTVT/Matlab/simulation_output/analysis_stm32/09_snr.png) | Từ 4,5378 lên 20,544766 dB | MATLAB đạt 20,544758 dB. Chênh khoảng 0,0000085 dB, quá nhỏ để thấy bằng chiều cao cột |
| [10 · Sai số](../TTVT/Matlab/simulation_output/analysis_stm32/10_sai_so.png) | Đầu ra STM32 bù trễ trừ tín hiệu sạch, gồm nhiễu dư và biến dạng | STM32 trừ MATLAB tại cùng n. Vòng tròn đánh dấu n = 496 |
| [11 · Histogram](../TTVT/Matlab/simulation_output/analysis_stm32/11_histogram.png) | Phân bố 7.950 sai lệch so với tín hiệu sạch | Phân bố 8.000 sai số triển khai. Đọc lại thang ngang trước khi so độ rộng |
| [12 · Đáp ứng biên độ](../TTVT/Matlab/simulation_output/analysis_stm32/12_dap_ung_tan_so.png) | Tìm vùng gần 0 dB, vùng chuyển tiếp và dải chắn của mô hình ước lượng | Đối chiếu với hình 02. Đáy suy hao rất sâu nhạy với sai số ước lượng |
| [13 · Hệ số FIR](../TTVT/Matlab/simulation_output/analysis_stm32/13_he_so_fir.png) | Xem hình dạng và đối xứng quanh k = 25 | So các que với vòng tròn thiết kế, đọc độ lệch lớn nhất trên tiêu đề |

**Vì sao sai số hình 10 dưới chỉ cỡ 10⁻⁵?** Firmware nhân kết quả với 10.000 rồi làm tròn để truyền số nguyên. Bước biểu diễn sau khi chia lại là 0,0001. Nửa bước là 0,00005. Số học float trên chip cũng có thể làm sai số nhỉnh hơn nửa bước khi so với MATLAB. Nếu sai số đột ngột lớn ở ranh giới 64 mẫu, kiểm tra việc giữ lịch sử FIR giữa các gói.

**Hình 12–13 được tạo thế nào?** [Hàm phân tích](../TTVT/Matlab/analyze_stm32_results.m) giả sử FIR nhân quả có 51 hệ số. Với mỗi mẫu, lập một hàng gồm đầu vào hiện tại và 50 đầu vào trước đó. Trong 6.000 mẫu đầu, bỏ 50 mẫu chưa đủ lịch sử rồi tìm 51 hệ số làm tổng bình phương sai lệch nhỏ nhất. Giữ 2.000 mẫu cuối để kiểm tra dự đoán. Kết quả là mô hình suy ra từ dữ liệu vào/ra. Không thể dùng nó để khẳng định đã đọc trực tiếp hệ số trong Flash hoặc đã đo bằng xung đơn vị.

**Kết luận bản cũ có thể dùng khi trình bày**

> Trên bản ghi 8.000 mẫu, FIR Hamming bậc 50 cải thiện SNR khoảng 16,01 dB. Đầu ra STM32 bám sát mô phỏng với RMSE 2,88 × 10⁻⁵. Kết quả xác nhận độ chính xác xử lý trên bộ dữ liệu này. Để đánh giá các tín hiệu khác và khả năng xử lý đúng hạn, cần xem thêm Monte Carlo và phép đo chu kỳ.

# Phần II. Đọc kết quả 5 hướng mở rộng

Thư mục làm việc là [THUC_HANH_MO_RONG/Matlab](../THUC_HANH_MO_RONG/Matlab). Đường dẫn ngắn bên dưới tính từ [simulation_output/extensions](../THUC_HANH_MO_RONG/Matlab/simulation_output/extensions). Một số hàm tạo Figure ẩn, lưu PNG rồi đóng. Không thấy cửa sổ bật lên thì mở thư mục tương ứng và kiểm tra ngày sửa tệp.

| Bài | Nguồn số trong tài liệu | Kết quả cần có sau khi làm bài |
|---|---|---|
| 1 | CSV và PNG trong thư mục làm việc | 7 dòng thiết kế và 3 hình |
| 2 | Mốc mô phỏng trong [README](../THUC_HANH_MO_RONG/README.md#mr2) | 300 lượt mô phỏng, 15 lượt HIL được chọn, hình thống kê |
| 3 | Bộ mô phỏng tham khảo Doppler | 11 mức dịch tần cho mỗi chế độ sim và hil |
| 4 | Công thức, ví dụ giả định | 125 khối mỗi bản hard và soft, bảng tổng hợp, kiểm tra khôi phục |
| 5 | Bộ mô phỏng tham khảo BPSK | 7 mức Eb/N0, 992 bit được chấm mỗi mức |

**Quy tắc phân biệt số liệu & phạm vi báo cáo.** Toàn bộ dữ liệu thực nghiệm cho cả 5 hướng mở rộng (Compare, Monte Carlo 300 sim + 15 HIL, Doppler sim + HIL, DWT hard/soft, BPSK sim + HIL) hiện **đã có sẵn** trong [simulation_output/extensions](../THUC_HANH_MO_RONG/Matlab/simulation_output/extensions) (chỉ riêng phần `ADC1 + TIM3 + DMA` thật là chưa đo trên bo). Khi chọn nội dung đưa vào báo cáo chính (**Phương án 1**), khuyến nghị giữ **Bài gốc + 1. So sánh 7 thiết kế + 2. Monte Carlo + 4. DWT (Hard vs Soft)** vì đây là 4 phần khép kín và sạch về mô hình; **bỏ qua 3. Doppler và 5. BPSK** khỏi báo cáo chính do các giới hạn của mô hình băng gốc đơn giản. Giá trị `NaN` ở cột phần cứng trong bảng mô phỏng có nghĩa là chưa đo. Trong bảng HIL cần kiểm tra các dòng còn `NaN` trước khi kết luận.

<a id="mr1"></a>

## 1. So sánh 7 thiết kế · Vì sao chọn Hamming bậc 50?

Mở [bảng so sánh đã chạy](../THUC_HANH_MO_RONG/Matlab/simulation_output/extensions/compare/filter_comparison_metrics.csv) và [mã tính](../THUC_HANH_MO_RONG/Matlab/compare_filters.m). Bài này chạy trên MATLAB, giữ cùng tín hiệu đầu vào. Đọc theo ba cặp câu hỏi để tránh thay nhiều yếu tố cùng lúc.

### 1.1. Giữ bậc 50, thay cửa sổ

![So sánh đáp ứng bốn cửa sổ ở cùng bậc 50](../THUC_HANH_MO_RONG/Matlab/simulation_output/extensions/compare/compare_windows.png)

Trục ngang là tần số. Trục đứng là độ lợi dB. Ở dải thông, muốn đường gần 0 dB và ít dao động. Ở dải chắn, muốn cả các đỉnh cao nhất của đường đáp ứng cũng nằm thấp. Nhìn riêng đáy sâu nhất có thể dẫn đến chọn sai cửa sổ.

| Cửa sổ | Ripple_dB ↓ | StopMin_dB ↑ | Tone2000_dB ↑ | SNRout_dB ↑ |
|---|---:|---:|---:|---:|
| Rectangular | 0,883 | 23,32 | 37,48 | 20,308 |
| Hann | 0,420 | 27,71 | 75,29 | 20,545 |
| Hamming | **0,314** | **29,76** | 60,95 | 20,532 |
| Blackman | 0,796 | 21,17 | **85,63** | 20,620 |

- `Ripple_dB` là gợn đỉnh–đỉnh ở 0–800 Hz. Càng nhỏ thì độ lợi càng đều.
- `StopMin_dB` là mức suy hao nhỏ nhất từ 1.200 Hz trở lên. Tìm điểm có độ lợi cao nhất trong dải chắn rồi đổi dấu. Đồ thị −29,76 dB tương ứng bảng +29,76 dB suy hao.
- `Tone2000_dB` chỉ xét đúng 2 kHz. Blackman thắng ở điểm này. Nếu nhiễu dịch khỏi 2 kHz, thứ tự có thể thay đổi.
- **Lưu ý khi đọc `StopMin_dB`:** Cột này đo cố định từ `f ≥ 1.200 Hz`, khiến `Blackman50` (`21,17 dB`) bị chấm thấp hơn `Rect50` (`23,32 dB`) do dải chuyển tiếp rộng hơn (chưa xuống hết tại `1.200 Hz`), dù tại `2.000 Hz` Blackman suy hao tới **`85,63 dB`** (so với `37,48 dB` của `Rect50`).
- `SNRout_dB` phụ thuộc bản ghi cụ thể. Với mục tiêu ưu tiên gợn nhỏ và suy hao tối thiểu trên cả dải chắn, Hamming phù hợp nhất trong bốn cửa sổ đang so.

**Sao cùng Hamming50 mà SNR ở đây là 20,5322 dB, còn B2 là 20,5448 dB?** B2 tính từ mẫu MATLAB thứ 52. Bài 1 tính từ mẫu thứ 102 để mọi thiết kế, kể cả FIR bậc 100, cùng được đánh giá sau quá độ. Đổi đoạn lấy trung bình làm con số lệch nhẹ. Khi so thiết kế, dùng các dòng trong cùng bảng.

### 1.2. Giữ Hamming, thay bậc

![So sánh Hamming bậc 20, 50 và 100](../THUC_HANH_MO_RONG/Matlab/simulation_output/extensions/compare/compare_orders.png)

Quan sát vùng quanh 1.000 Hz trước. Đường nào đi từ gần 0 dB xuống sâu trong khoảng tần số ngắn hơn thì có vùng chuyển tiếp hẹp hơn. Sau đó so lại chi phí ở bảng.

| Bậc | Hệ số / MAC mỗi mẫu theo cách tính trực tiếp | Trễ nhóm | Gợn (dB) | Suy hao tối thiểu (dB) | SNR đầu ra (dB) |
|---:|---:|---:|---:|---:|---:|
| 20 | 21 | 1,250 ms | 2,468 | 12,28 | 20,894 |
| 50 | 51 | 3,125 ms | 0,314 | 29,76 | 20,532 |
| 100 | 101 | 6,250 ms | 0,020 | 56,18 | 20,394 |

Ở 8 kHz, 51 × 8.000 = 408.000 phép nhân tích lũy mỗi giây với FIR trực tiếp. Bậc 100 cần 808.000. MAC là phép tính, số chu kỳ CPU thực tế cần đo ở bài 4.

**Vì sao bậc 20 có SNR cao nhất mà vẫn chọn bậc 50?** SNR này được tính với thành phần hữu ích đã qua từng bộ lọc, trên một hỗn hợp tần số cụ thể. Bậc 20 có gợn 2,468 dB và chỉ đảm bảo khoảng 12,28 dB tại điểm yếu nhất dải chắn đã xét. Nếu ưu tiên bảo toàn nhiều tần số trong dải thông và chịu được thay đổi tần số nhiễu, cần xét cả hai chỉ số đó. Bậc 100 lọc chọn lọc hơn nhưng trễ gấp đôi bậc 50.

### 1.3. FIR và IIR · Vì sao có lúc chỉ thấy đường cam?

![Trễ nhóm FIR Hamming và IIR Butterworth, đường xanh nằm ngang tại 25 mẫu](../THUC_HANH_MO_RONG/Matlab/simulation_output/extensions/compare/compare_fir_vs_iir_groupdelay.png)

1. Đọc nhãn trục. Hình chỉ xét 0–800 Hz. Trục đứng là **số mẫu trễ nhóm**, không phải dB hay thời gian CPU.
2. Đường xanh Hamming50 nằm ngang tại 25. Nếu giới hạn trên của trục tung đúng bằng 25, đường xanh sẽ trùng mép trên. Hình hiện tại dùng `ylim([0 30])` nên phía trên đường xanh còn khoảng trống.
3. Đường cam Butter6 cong lên. Kẻ tưởng tượng hai đường dọc tại 250 và 600 Hz để so giá trị.

| Bộ lọc | Delay250_samples | Delay600_samples | Thời gian tương ứng |
|---|---:|---:|---|
| Hamming50 | 25 | 25 | 3,125 ms ở cả hai mốc |
| Butter6 | 4,8109 | 5,7743 | Khoảng 0,601 và 0,722 ms |

IIR có trễ nhóm thấp hơn tại hai mốc nhưng thay đổi theo tần số. FIR có pha tuyến tính trong dải thông nên có thể căn chỉnh chung bằng 25 mẫu. Các ô `NaN` của `FIR_MACs` và `FIR_delay_ms` ở dòng Butter6 cho biết công thức dành cho FIR không áp dụng ở đây. Lưu ý thêm rằng `fir1` định nghĩa `fc = 1.000 Hz` tại **`−6 dB`**, trong khi `butter` định nghĩa `fc = 1.000 Hz` tại **`−3 dB`**.

**Câu trả lời khi bảo vệ.** Hamming bậc 50 là phương án cân bằng theo các tiêu chí đã xét. Blackman giảm riêng nhiễu 2 kHz mạnh hơn, FIR bậc 100 có dải chuyển tiếp hẹp hơn, còn Butterworth bậc 6 trễ nhóm thấp hơn ở hai tần số hữu ích.

<a id="mr2"></a>

## 2. Monte Carlo · Đổi tín hiệu và nhiễu ngẫu nhiên thì còn lọc tốt không?

Đọc [mô phỏng](../THUC_HANH_MO_RONG/Matlab/practice_monte_carlo.m) và [cách chọn lượt HIL](../THUC_HANH_MO_RONG/Matlab/practice_monte_carlo_hil.m). Trong `monte_carlo/`, dùng `sim.csv` để đọc 300 lượt, `inputs.mat` để phát lại đúng dữ liệu, `monte_carlo.png` để xem phân bố và `hil.csv` để kiểm chứng trên chip. Hình hộp được tạo bằng khối vẽ sau script ở mục 2.2 của README.

### 2.1. Đọc một dòng rồi mới xem trung bình

Mỗi lượt dùng 8.000 mẫu, 1–5 thành phần hữu ích, 1–3 thành phần nhiễu sin và nhiễu trắng. Pha, biên độ, tần số và mức nhiễu thay đổi theo hạt giống `Seed`. Cùng bộ seed tạo lại cùng phép thử. FIR giữ nguyên 51 hệ số.

| Cột | Cách hiểu |
|---|---|
| Group, Seed | Nhóm điều kiện và mã để lặp lại lượt thử |
| Sigma | Độ lệch chuẩn của nhiễu trắng trước khi quy đổi sang điện áp |
| Clipped | Số mẫu vượt 0–3,3 V trước khi chặn biên. Nếu lớn hơn 0, tách riêng khi đánh giá |
| SNRin, SNRout | SNR trước và sau lọc, đơn vị dB |
| Gain_dB | SNRout − SNRin. Dương là SNR tăng, âm là SNR giảm |
| Loss_dB | 10 log₁₀ của công suất hữu ích trước lọc chia cho sau lọc. Dương là mất công suất, gần 0 là gần như giữ nguyên |

| Nhóm | Tần số hữu ích | Nhiễu sin | Tăng SNR trung bình | Tổn hao trung bình |
|---|---|---|---:|---:|
| A | 100–800 Hz | 1.200–3.500 Hz | 17,7844 dB | 0,0005 dB |
| B | 800–999 Hz | 1.200–3.500 Hz | 15,2449 dB | 2,3619 dB |
| C | 100–800 Hz | 100–1.000 Hz | 0,9070 dB | Xấp xỉ 0 dB |

Đây là **mốc mô phỏng trong README**, 100 lượt mỗi nhóm. Với B, mức tổn hao 2,3619 dB tương ứng tỷ lệ công suất khoảng 58% nếu quy đổi con số dB này. Đừng hiểu đó là trung bình số học của 100 tỷ lệ công suất. Ví dụ này giải thích tại sao vẫn cần xem tổn hao khi SNR tăng.

### 2.2. Đọc hai biểu đồ hộp

- Khung trên là `Gain_dB`, khung dưới là `Loss_dB`. Với mỗi nhóm, mong muốn hộp trên cao và hộp dưới gần 0.
- Vạch giữa hộp là **trung vị**, khác với trung bình trong bảng. Hai mép hộp là phân vị 25% và 75%. Hộp cao biểu thị 50% giá trị giữa trải rộng. Điểm ngoài râu cần xem lại seed và điều kiện, chưa đủ để kết luận dữ liệu sai.
- A cho thấy lợi ích của khoảng cách giữa tín hiệu và nhiễu. B cho thấy rủi ro khi tín hiệu áp sát 1 kHz. C cho thấy giới hạn của lọc theo tần số khi hai dải chồng nhau. Nhiễu trắng ngoài dải vẫn có thể giảm ở nhóm C.
- Nếu có clipping, bảng thống kê trong script đã loại các lượt đó, còn lệnh vẽ toàn bộ `R` có thể vẫn chứa chúng. Dùng cùng tập dòng khi so trung vị và trung bình.

### 2.3. Đọc 15 lượt trên bo

Trong từng nhóm, chương trình loại trường hợp clipping rồi sắp theo `Gain_dB`. Năm lượt đại diện nằm gần mức thấp nhất, các phân vị 25%, 50%, 75% và cao nhất. `Column` trỏ đến cột dữ liệu trong `codes`. Dùng `Seed` để tra ngược về `sim.csv`. `RMSE` đánh giá cả bản ghi, `MaxAbs` là chênh lệch tuyệt đối lớn nhất.

**Tiêu chí** cần đủ 15 dòng, 5 dòng mỗi nhóm, tất cả RMSE hữu hạn và dưới 0,0001. Nếu có dòng `NaN`, phép đo chưa đầy đủ. 15 lượt được chọn có chủ đích nên không thể dùng để khẳng định cả 300 lượt đều đã qua bo. Nhóm C có thể vừa cải thiện SNR rất ít vừa đạt RMSE vì chip thực hiện đúng một bộ lọc vốn không tách được nhiễu cùng dải.

<a id="mr3"></a>

## 3. Doppler · Điều gì xảy ra khi các tần số dịch chuyển?

[Mã mô phỏng](../THUC_HANH_MO_RONG/Matlab/test_doppler_impact.m) · [Bảng 11 mốc tham khảo](../THUC_HANH_MO_RONG/ket_qua_tham_khao/doppler/sim/doppler_impact_metrics.csv)

Mô hình cộng cùng độ lệch fD vào các sóng 250, 600 và 2.000 Hz. Bộ lọc vẫn cắt danh định ở 1.000 Hz. Đây là phép thử dịch tần số học trên tín hiệu số. Cột `Radial_kmh` chỉ dùng quy đổi giả định trong code, không phải vận tốc đã đo. Với sóng sin thực, tần số âm xuất hiện tại trị tuyệt đối trên phổ một phía và có thể đổi pha.

![Hình tham khảo, SNR đầu ra và tổn hao theo độ dịch tần](../THUC_HANH_MO_RONG/ket_qua_tham_khao/doppler/sim/07_tac_dong_doppler_SNR.png)

**Đọc khung trên và dưới tại cùng hoành độ.** Trên là SNR đầu ra, dưới là tổn hao tổng công suất hữu ích tính theo mô hình MATLAB. Đừng kết luận chỉ từ đường SNR.

| fD (Hz) | SNR ra MATLAB (dB) | Loss (dB) | Hiện tượng đáng chú ý |
|---:|---:|---:|---|
| −1.000 | 10,562 | 0,038 | Nhiễu 2.000 Hz về 1.000 Hz, lọc kém hơn rõ rệt |
| −800 | 20,392 | −0,012 | Nhiễu về 1.200 Hz, ngay đầu dải chắn đánh giá |
| −600 | 19,704 | −0,001 | Sóng 600 Hz pha 0 trở thành sin(0), biến mất ngay khi tạo tín hiệu |
| −400 | 20,571 | −0,021 | Hai tần số hữu ích có độ lớn 150 và 200 Hz |
| −200 | 20,553 | −0,018 | Hai thành phần về 50 và 400 Hz |
| 0 | 20,545 | −0,004 | Mốc đối chiếu phải tái tạo mã ADC gốc |
| +100 | 20,546 | −0,006 | Hai thành phần lên 350 và 700 Hz |
| +200 | 20,498 | 0,042 | Sóng 600 Hz lên 800 Hz |
| +300 | 20,271 | 0,269 | Sóng thứ hai lên 900 Hz, trong vùng chuyển tiếp |
| +400 | 19,951 | 0,590 | Sóng thứ hai lên 1.000 Hz |
| +500 | 19,693 | 0,846 | Sóng thứ hai lên 1.100 Hz và bị giảm mạnh hơn |

Giá trị tổn hao âm rất nhỏ xuất hiện khi độ lợi ở một số tần số nhỉnh hơn 1. Tại +400 Hz, riêng thành phần 600 Hz dịch đến tần số cắt mất khoảng 6 dB. Tổn hao **tổng** chỉ khoảng 0,59 dB vì thành phần 250 Hz có biên độ lớn hơn và sau dịch vẫn ở 650 Hz.

![Phổ đầu ra MATLAB ở 0, +400 và −800 Hz](../THUC_HANH_MO_RONG/ket_qua_tham_khao/doppler/sim/08_pho_tin_hieu_co_doppler.png)

Hình phổ chỉ chọn ba mốc. Tìm các cặp đỉnh hữu ích 250/600 Hz, 650/1.000 Hz và 550/200 Hz. Nhiễu tương ứng nằm ở 2.000, 2.400 và 1.200 Hz trước lọc. Đỉnh nhiễu sau lọc có thể rất thấp. Theo code hiện tại, hình phổ 08 dùng đầu ra MATLAB kể cả khi chạy HIL.

**Đọc HIL.** Mở `doppler/hil/doppler_impact_metrics.csv` và so với `doppler/sim/`. Kiểm tra đủ 11 mốc, `Clipped = 0`, hai cột SNR đầu ra sát nhau và `RMSE_STM32_vs_MATLAB` hữu hạn dưới 0,0001 ở từng mốc. Trên hình 07 HIL, dấu nhân STM32 có thể nằm đúng trên đường MATLAB. Nếu cả hai cùng giảm SNR ở −1.000 Hz nhưng RMSE vẫn nhỏ, bộ lọc đã phản ứng nhất quán với nhiễu dịch tần.

<a id="mr4"></a>

## 4. DWT · STM32 mất bao lâu để xử lý một khối?

[Quy trình tạo và đo hai firmware](../THUC_HANH_MO_RONG/README.md#mr4) · [Hàm nhận dữ liệu và số chu kỳ](../THUC_HANH_MO_RONG/Matlab/fir_extension_run.m)

### 4.1. Trước khi đọc số

Mở `bench/bench_hard.csv`, `bench/bench_soft.csv` và `bench/summary.csv`. Mỗi bản phải có 125 khối, `Sequence` liên tục từ 0 đến 124, mỗi khối 64 mẫu. Kiểm tra cùng đầu vào, cùng hệ số, xung nhịp 96 MHz, cùng tối ưu biên dịch và RMSE đều dưới 0,0001. Dùng đúng nhãn hard/soft theo tệp BIN đã nạp.

DWT đếm chu kỳ trong vòng xử lý khối, gồm giải mã ADC, lọc FIR, nhân hệ số tỷ lệ đầu ra, làm tròn và xếp byte. Phép đo loại thời gian chờ UART, truyền phản hồi, dựng tiêu đề và xóa lịch sử. Vì vậy kết quả chỉ áp dụng cho phần xử lý khối đã khoanh trong firmware.

### 4.2. Đọc từng cột

Gọi C là số chu kỳ một khối. Ở 96 MHz, 1 µs có 96 chu kỳ. Với 8.000 mẫu/giây, mỗi mẫu có ngân sách 125 µs tương ứng 12.000 chu kỳ. Khối 64 mẫu có 8 ms, tương ứng 768.000 chu kỳ.

| Cột | Công thức | Bạn đọc được gì? |
|---|---|---|
| Sequence | 0–124 | Thứ tự khối. Khối thứ q chứa mẫu 64q đến 64q+63 |
| Cycles | C | Số chu kỳ đo được cho cả khối |
| CyclesPerSample | C / 64 | Số chu kỳ bình quân mỗi mẫu trong khối |
| usPerSample | C / (64 × 96) | Thời gian bình quân mỗi mẫu trong khối, đơn vị µs |
| Load_pct | 100 × C / 768.000 | Phần trăm ngân sách thời gian khối dùng cho đoạn code đo |

**Ví dụ giả định để tập đọc, không dùng làm kết quả thí nghiệm.** Nếu C = 19.200, mỗi mẫu tốn trung bình 300 chu kỳ, tương đương 3,125 µs, chiếm 2,5% ngân sách. Chú ý 3,125 **µs** này là ví dụ về thời gian tính. Trễ nhóm FIR thực tế là 3,125 **ms**, phát sinh từ cấu trúc bộ lọc.

### 4.3. So hard-float và soft-float

- `MedianCyclesBlock` là trung vị chu kỳ mỗi khối. Tính **hệ số tăng tốc = trung vị soft / trung vị hard**. Ví dụ tỷ số 2 nghĩa là bản soft tốn số chu kỳ gấp đôi theo trung vị.
- `MaxCyclesBlock` cho biết khối chậm nhất đã quan sát. So giá trị này với 768.000. `Median_us` là trung vị thời gian bình quân mỗi mẫu. `PeakLoad_pct` ứng với khối tốn nhiều chu kỳ nhất.
- Nếu trung vị tốt nhưng có khối vượt ngân sách, chưa thể kết luận mọi khối đều đúng hạn. Ngay cả khi cả 125 khối đều đạt, vẫn phải xét thời gian các tác vụ khác nếu xây dựng hệ thống thời gian thực.
- Nếu C bằng 0, kiểm tra bộ đếm. Nếu timeout hoặc sai header ở gói thứ hai, kiểm tra chế độ phản hồi. Firmware đo trả 267 byte và cần đối số thứ tư `true`. Firmware chuẩn trả 263 byte cho khối đủ 64 mẫu.

| Số liệu đo thật (`bench/summary.csv`) | Hard | Soft |
|---|---:|---:|
| Trung vị chu kỳ/khối | `59.816` | `365.903` |
| Lớn nhất chu kỳ/khối | `59.824` | `369.560` |
| Trung vị µs/mẫu | `9,736` | `59,555` |
| Tải đỉnh của đoạn đo (%) | `7,79%` | `48,12%` |
| Hệ số tăng tốc (trung vị soft / hard) | **`6,117×`** | — |

**Ghi chú kỹ thuật khi báo cáo DWT:**
- Trên `bench_soft.csv`, khối 0 chỉ tốn **`321.995` chu kỳ** (thấp hơn ~12% so với mức ổn định `~365.900`) vì `sequence == 0` xóa `firHistory` về `0` nên phép nhân-cộng với `0` trong thư viện soft-float chạy nhanh hơn ở 50 mẫu đầu. Do đó dùng **trung vị** là hợp lý.
- File `bench/summary.csv` hiện có **5 cột** (bản chạy trước khi `analyze_dwt_results.m` bổ sung cột `RunRMSE`); chạy lại `analyze_dwt_results.m` nếu muốn cập nhật đủ 6 cột.
- Firmware đo `main_uart_dwt.c` dùng chung header `'OUT1'` với firmware thường (không gắn cờ phân biệt hard/soft) và chưa tắt ngắt `SysTick` (`HAL_IncTick` mỗi `1 ms`) quanh vùng đo.

Ghi thêm kết quả kiểm tra sau khi nạp lại `TTVT_UART.bin`. Chỉ chuyển sang HIL chuẩn khi phép kiểm tra 8.000 mẫu không có đối số `true` đạt RMSE dưới 0,0001.

<a id="mr5"></a>

## 5. BPSK · Lọc nhiễu có giúp máy thu đọc bit đúng hơn?

[Mã BPSK](../THUC_HANH_MO_RONG/Matlab/test_bpsk_ber_stm32.m) · [CSV mô phỏng tham khảo](../THUC_HANH_MO_RONG/ket_qua_tham_khao/bpsk/sim/bpsk_ber.csv)

### 5.1. Hiểu phép thử trước khi nhìn đường BER

Chuỗi 1.000 bit được ánh xạ thành −0,16 và +0,16. Mỗi bit dùng 8 mẫu, tương ứng 1.000 bit/s. Chương trình cộng nhiễu trắng và sóng nhiễu 2.000 Hz biên độ 0,40. Máy thu quyết định bit 1 nếu mẫu được chọn không âm, ngược lại là bit 0.

Với bit thứ k theo chỉ số MATLAB, lấy mẫu `(k−1) × 8 + 5` trước lọc và cộng thêm 25 mẫu sau lọc. Chỉ chấm từ bit 5 đến 996 để tránh quá độ đầu và thiếu mẫu cuối. Vì vậy mẫu số là **992 bit**, không phải 1.000 bit hay 8.000 mẫu.

### 5.2. Đọc đồ thị và bảng số

![Đường BER trước và sau lọc trên mô phỏng BPSK tham khảo](../THUC_HANH_MO_RONG/ket_qua_tham_khao/bpsk/sim/09_bpsk_ber.png)

Trục ngang là Eb/N0 theo dB, tỷ số năng lượng mỗi bit trên mật độ phổ công suất nhiễu của mô hình. Trục đứng là BER trên thang logarit. Đi xuống một bậc từ 10⁻¹ đến 10⁻² nghĩa là tỷ lệ lỗi giảm 10 lần. Đọc hai đường tại cùng một hoành độ.

| Eb/N0 (dB) | ErrRaw | ErrMATLAB | BER trước lọc | BER sau MATLAB |
|---:|---:|---:|---:|---:|
| 0 | 343 | 90 | 34,58% | 9,07% |
| 2 | 326 | 54 | 32,86% | 5,44% |
| 4 | 297 | 25 | 29,94% | 2,52% |
| 6 | 288 | 8 | 29,03% | 0,81% |
| 8 | 284 | 1 | 28,63% | 0,10% |
| 10 | 287 | 0 | 28,93% | 0% quan sát |
| 12 | 291 | 0 | 29,33% | 0% quan sát |

**Thử tính tại 6 dB.** BER trước lọc = 288/992 ≈ 29,03%. Sau MATLAB = 8/992 ≈ 0,806%. Trên đúng chuỗi này, số lỗi giảm 36 lần. Khi chuyển sang kết quả HIL, thay 8 bằng `ErrSTM32` của dòng 6 dB để tính BER thực nghiệm.

**Vì sao đường Raw không về 0 khi tăng Eb/N0?** Chương trình giảm mức nhiễu Gaussian nhưng vẫn giữ sóng nhiễu 2 kHz. Sóng này có thể đảo dấu mẫu quyết định ngay cả khi nhiễu trắng đã nhỏ. Đường sau lọc giảm mạnh vì FIR làm suy yếu thành phần 2 kHz.

**Tại sao đồ thị còn điểm cao hơn 0 khi CSV ghi 0 lỗi?** Thang logarit không biểu diễn được 0. Code đặt tạm điểm tại 0,5/992 ≈ 0,000504 để hiển thị. Báo cáo ghi “không quan sát lỗi trong 992 bit” và giữ số đếm gốc. Đây là một mô phỏng băng gốc với nhiễu sin và quyết định một mẫu mỗi bit, nên không dùng đường này như BER lý thuyết của BPSK trong nhiễu trắng thuần túy.

### 5.3. Đọc kết quả từ bo

Mở `bpsk/hil/bpsk_ber.csv` và so với `bpsk/sim/bpsk_ber.csv`. Kiểm tra 7 mức 0, 2, 4, 6, 8, 10, 12 dB. Mỗi dòng cần `BitsScored = 992`, `Clipped = 0` và RMSE hữu hạn dưới 0,0001. So `ErrRaw`, `ErrMATLAB`, `ErrSTM32` rồi kiểm tra `BERstm32 = ErrSTM32 / BitsScored`.

Nếu hai đường sau lọc gần trùng nhau nhưng lệch một bit, tìm mẫu sát ngưỡng 0. Một sai khác số học rất nhỏ vẫn có thể làm đổi quyết định dấu. Nếu lệch nhiều, kiểm tra bù 25 mẫu, vị trí lấy mẫu và firmware chuẩn. Khi tính RMSE giữa hai đầu ra FIR, vẫn so cùng chỉ số. Nếu lặp nhiều seed, cộng tổng số bit sai rồi chia tổng số bit chấm.

<a id="chot"></a>

# Phần III. Tự kiểm tra trước khi báo cáo

| Nếu gặp hiện tượng | Kiểm tra trước khi kết luận |
|---|---|
| Chỉ thấy đường cam trên hình trễ nhóm | Mở giới hạn trục tới 30 mẫu và đọc dòng Hamming50 tại 25 mẫu |
| Đường STM32 che mất đường MATLAB | Xem số RMSE, phóng to hình 10 hoặc so cột CSV |
| Tín hiệu dưới 1 kHz vẫn suy giảm | Xem đáp ứng 800–1.000 Hz và nhóm B của Monte Carlo |
| SNR tăng mạnh nhưng tín hiệu bị yếu | Kiểm tra thêm Loss_dB hoặc SignalLoss_dB |
| RMSE đạt nhưng BER hoặc SNR kém | Tách độ chính xác triển khai khỏi chất lượng lọc trong điều kiện thử |
| Có NaN hoặc không thấy Figure | Kiểm tra chế độ sim/hil, thời điểm CSV và PNG đã lưu. Đừng tự điền 0 |
| Bản hard chạy nhanh hơn | Đọc thêm khối chậm nhất, điều kiện đo và phạm vi thời gian mà DWT bao phủ |

**Mẫu chốt kết quả cho mỗi bài** — ghi rõ tệp nguồn và ngày đo, điều kiện giữ nguyên, đại lượng thay đổi, con số quan sát được và giới hạn của kết luận. Ví dụ, “Trong bốn cửa sổ FIR bậc 50 ở 8 kHz, Hamming có gợn 0,314 dB và suy hao tối thiểu 29,76 dB trên dải chắn đánh giá. Nếu chỉ cần triệt nhiễu 2 kHz, Blackman cho suy hao cao hơn tại tần số đó.”

- [ ] Bản cũ có đủ cặp MAT–CSV, 8.000 mẫu, chỉ số SNR và RMSE, hình 01–06 cùng hai bộ phân tích.
- [ ] Bài 1 có 7 thiết kế, 3 hình và lý do chọn bộ lọc theo nhiều tiêu chí.
- [ ] Bài 2 phân biệt số lượt mô phỏng, số lượt không clipping và số lượt đo thật.
- [ ] Bài 3 đối chiếu đủ 11 mốc, ghi riêng mốc 0 Hz và các trường hợp tới biên dải.
- [ ] Bài 4 có hai bảng 125 khối, bảng tổng hợp và xác nhận khôi phục firmware.
- [ ] Bài 5 ghi số lỗi cùng mẫu số ở từng mức Eb/N0 và phân biệt kết quả mô phỏng với HIL.
