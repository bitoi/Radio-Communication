# Thực hành mở rộng STM32 FIR · 5 bài

**Làm bài cũ trước.** Mở [quy trình gốc](../GIAI_THICH_CHI_TIET_STM32_FIR/THUC_HANH_TU_NAP_CODE_DEN_5_MO_RONG.md#goc) và dừng ở B5. Từ đó dùng tài liệu này để các bài mở rộng được lưu trong `THUC_HANH_MO_RONG`. Bỏ qua bước tạo `THUC_HANH_MO_RONG/mo_rong_...` trong hướng dẫn trước.

| Cần tìm | Vị trí |
|---|---|
| Hai script gốc, chạy theo thứ tự | [Thongtinvotuyen.m](../TTVT/Matlab/Thongtinvotuyen.m) → [run_stm32_fir_usb.m](../TTVT/Matlab/run_stm32_fir_usb.m) |
| Kết quả bài cũ | [TTVT/Matlab/simulation_output](../TTVT/Matlab/simulation_output) |
| Firmware UART gốc | [KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse) |
| Sơ đồ đấu dây và kết quả HIL đã lưu | [KET_QUA_THUC_NGHIEM_MOI](../KET_QUA_THUC_NGHIEM_MOI) |
| Nơi mở MATLAB khi làm bài mới | [Matlab](Matlab) trong thư mục này |
| Firmware chuẩn dự phòng cho bài 4 | [firmware_uart_hse](firmware_uart_hse) |
| Kết quả mẫu có sẵn của bài 1, 3, 5 | [ket_qua_tham_khao](ket_qua_tham_khao) |
| Kết quả mới | `THUC_HANH_MO_RONG/Matlab/simulation_output/extensions` sau khi chạy |

Khi làm bài mới, chỉ mở các bản trong thư mục này. Không dùng **Add to Path** cho cả hai cây thư mục vì có tệp trùng tên. Hai script gốc cũng có bản sao tại đây để đọc hoặc chạy lại nếu cần. Chạy lại sẽ ghi đè dữ liệu đầu vào của bản mở rộng.

## PHẦN II · Bổ sung và thực hành 5 hướng mở rộng sau khi đã có kết quả gốc

### M0.1. Phân biệt những gì giữ lại và những gì bổ sung

| Thứ tự | Việc làm | Firmware trên bo | Dấu hiệu hoàn thành |
|---|---|---|---|
| [1](#mr1) | So sánh cửa sổ, bậc và FIR/IIR | Không dùng bo | 7 dòng, 3 hình |
| [2](#mr2) | Monte Carlo ngẫu nhiên | Chuẩn khi đối chiếu | 300 lượt mô phỏng, 15 lượt HIL đề xuất |
| [3](#mr3) | Quét dịch tần Doppler | Chuẩn khi đối chiếu | 11 mốc, kiểm tra SNR và tổn hao |
| [4](#mr4) | Đo chu kỳ CPU, so FPU hard và soft | Hard → soft → **nạp lại chuẩn** | 125 khối mỗi bản, kiểm tra lại bài gốc |
| [5](#mr5) | Đếm lỗi bit BPSK | Chuẩn khi đối chiếu | 7 mức Eb/N0, mỗi mức chấm 992 bit |
| [C](#c) | Lưu kết quả, đóng COM và tháo bo | Giữ bản chuẩn | Có bộ kết quả riêng cho lần thực hành |

Số 1–5 theo bảng ưu tiên trong [ghi chú mở rộng](../GIAI_THICH_CHI_TIET_STM32_FIR/Ghi_chu_mo_rong_FIR_va_Monte_Carlo.md). Trong [file đề xuất trước](../DE_XUAT_CAI_THIEN_VA_MO_RONG.md), so sánh thiết kế ở Mục 2, DWT ở Mục 3, Doppler ở Mục 4 và BPSK ở Mục 5. Monte Carlo được bổ sung từ ghi chú. Hướng dẫn này kết thúc sau BPSK và lưu kết quả.

**Giữ lại** firmware UART chuẩn cho các lượt HIL của bài 2, 3 và 5, cùng bộ hệ số, thang ADC và bản ghi MATLAB ở B4. Các hàm và script đã có sẵn trong thư mục mới. Riêng bài 4 biên dịch hai bản đo tạm rồi nạp lại firmware chuẩn.

| Tệp bổ sung | Vai trò |
|---|---|
| [compare_filters.m](Matlab/compare_filters.m) | So sánh các thiết kế trên PC |
| [practice_monte_carlo.m](Matlab/practice_monte_carlo.m) | Mô phỏng 300 lượt |
| [practice_monte_carlo_hil.m](Matlab/practice_monte_carlo_hil.m) | Phát lại 15 lượt trên bo chuẩn |
| [fir_extension_run.m](Matlab/fir_extension_run.m) | Hàm dùng chung để xử lý dữ liệu và truyền nhận, không bấm Run riêng |
| [test_doppler_impact.m](Matlab/test_doppler_impact.m) | Tạo và kiểm tra 11 mức dịch tần |
| [test_bpsk_ber_stm32.m](Matlab/test_bpsk_ber_stm32.m) | Thử BPSK và đếm lỗi bit |

### M0.2. Mở thư mục mới và kiểm tra dữ liệu

1. Trong MATLAB, chuyển đến thư mục bên dưới. Đã có bản sao 11 tệp kết quả gốc. Nếu dùng bộ có sẵn, bỏ qua bước 2 và làm bước 3.

```matlab
cd('E:\Project\Thông tin vô tuyến\THUC_HANH_MO_RONG\Matlab')
pwd
which compare_filters
which fir_extension_run
which practice_monte_carlo
which practice_monte_carlo_hil
which test_doppler_impact
which test_bpsk_ber_stm32
```

2. **Chỉ khi muốn dùng đúng lượt vừa lưu ở B4**, chạy đoạn sau trước bài 1. Chọn thư mục `goc_...` chứa `kiem_tra_goc.mat`. Đoạn này giữ bản hiện có ở thư mục dự phòng rồi thay dữ liệu trong bản mới. Nếu đã có kết quả mở rộng, lưu chúng theo C1 trước khi đổi dữ liệu. Các bài yêu cầu cùng bộ lọc và thang ADC chuẩn.

```matlab
assert(endsWith(string(pwd),"\THUC_HANH_MO_RONG\Matlab"))
chosen = uigetdir('E:\Project\Thông tin vô tuyến\TTVT\Matlab\practice_runs','Chon goc_... o B4');
assert(ischar(chosen) && isfile(fullfile(chosen,"kiem_tra_goc.mat")))
src = fullfile(chosen,"simulation_output");
aux = src;
if isfolder(fullfile(src,"ket_qua_goc"))
    aux = fullfile(src,"ket_qua_goc");
    if ~isfile(fullfile(src,"simulation_results.mat")) && ~isfile(fullfile(src,"stm32_usb_results.csv"))
        src = aux;  % Ban luu cu co ca 11 tep trong ket_qua_goc
    end
end
T0 = readtable(fullfile(src,"stm32_usb_results.csv"));
assert(isequal(T0.Sample,(0:7999)'))
assert(sqrt(mean((T0.STM32_Output-T0.MATLAB_Output).^2))<1e-4)
S = load(fullfile(src,"simulation_results.mat"));
assert(S.fs==8000 && S.fc==1000 && numel(S.b)==51)
assert(abs(S.voltsPerSignalUnit-0.777941577874)<1e-10)
assert(isequal(double(S.adcCode(:)),double(T0.ADC_Code)))
assert(max(abs(S.y(:)-T0.MATLAB_Output))<1e-10)
backup = fullfile(fileparts(pwd),"du_phong_"+string(datetime("now","Format","yyyyMMdd_HHmmss")));
assert(~isfolder(backup))
[ok,msg] = copyfile("simulation_output",backup);
assert(ok,"%s",msg)
destData = "simulation_output";
if ~isfolder(destData), mkdir(destData); end
for file = ["simulation_results.mat","stm32_usb_results.csv","fir_coefficients.h", ...
        "fir_coefficients.csv","simulation_metrics.csv","01_tin_hieu_thoi_gian.png", ...
        "02_dap_ung_tan_so.png","03_pho_tin_hieu.png","04_he_so_FIR.png", ...
        "05_so_sanh_SNR.png","06_doi_chieu_MATLAB_STM32.png"]
    origin = aux;
    if ismember(file,["simulation_results.mat","stm32_usb_results.csv"]), origin = src; end
    [ok,msg] = copyfile(fullfile(origin,file),fullfile(destData,file));
    assert(ok,"%s",msg)
end
disp(backup)
```

3. Kiểm tra bộ dữ liệu đang dùng. Các lệnh `which` ở bước 1 phải trỏ vào `THUC_HANH_MO_RONG\Matlab`. Khi mở lại MATLAB, chỉ cần làm bước 1 và 3. Khi thay đầu vào, chạy lại từng bài trước khi dùng số liệu.

```matlab
src = fullfile(pwd,"simulation_output");
T0 = readtable(fullfile(src,"stm32_usb_results.csv"));
assert(isequal(T0.Sample,(0:7999)'))
assert(sqrt(mean((T0.STM32_Output-T0.MATLAB_Output).^2))<1e-4)
S = load(fullfile(src,"simulation_results.mat"));
assert(S.fs==8000 && S.fc==1000 && numel(S.b)==51)
assert(abs(S.voltsPerSignalUnit-0.777941577874)<1e-10)
assert(isequal(double(S.adcCode(:)),double(T0.ADC_Code)))
assert(max(abs(S.y(:)-T0.MATLAB_Output))<1e-10)
disp(sqrt(mean((T0.STM32_Output-T0.MATLAB_Output).^2)))
```

Kỳ vọng 8.000 mẫu, RMSE khoảng 2,88 × 10⁻⁵. Để mở kết quả sau bài 1, gõ `winopen(fullfile(pwd,"simulation_output","extensions"))`.

### M0.3. Kiểm tra lại bo trước lượt HIL đầu tiên

Có thể làm bài 1 và các bước mô phỏng khi chưa cắm bo. Khi muốn chạy HIL, nối dây theo A2, kiểm tra lại COM theo A3 rồi thực hiện A5. Nếu Flash vẫn giữ chương trình chuẩn ở B5, không cần nạp lại. Nếu bo đã chạy firmware khác, làm A4 và A5. Khi quay lại MATLAB, giữ thư mục `THUC_HANH_MO_RONG/Matlab`.

```matlab
port = "COM4";   % thay bang cong thuc te
S = load("simulation_output/simulation_results.mat");
disp(serialportlist("available"))
assert(any(serialportlist("available")==port))
[ref,z] = fir_extension_run(S.adcCode,S.b,port);
assert(numel(z)==8000 && all(isfinite(z)))
assert(sqrt(mean((z-ref).^2))<1e-4)
```

Các hàm mở rộng tự đóng cổng khi hàm kết thúc. Không truyền tên cổng khi chỉ mô phỏng. NaN ở cột STM32 trong bảng mô phỏng nghĩa là chưa đo. Nếu chưa đạt ở đây, kiểm tra firmware và COM trước khi quét nhiều lượt.

<a id="mr1"></a>

## Mở rộng 1 · So sánh bảy thiết kế trên MATLAB

**Câu hỏi thực hành** Hamming bậc 50 được chọn dựa trên tiêu chí nào?

1. Mở [compare_filters.m](Matlab/compare_filters.m). Không thay hệ số trong firmware. Chạy các lệnh dưới đây.

```matlab
T = compare_filters();
assert(height(T)==7)
disp(T(1:4,["Design","Ripple_dB","StopMin_dB","Tone2000_dB"]))
disp(T([5 3 6],["Design","FIR_MACs","FIR_delay_ms","StopMin_dB"]))
disp(T([3 7],["Design","Delay250_samples","Delay600_samples"]))
```

2. Mở `simulation_output/extensions/compare` trong thư mục làm việc mới. Đọc `filter_comparison_metrics.csv` và ba hình theo bảng sau.

| Hình | Cần quan sát | Mốc để đối chiếu |
|---|---|---|
| compare_windows.png | Giữ bậc 50, đổi 4 cửa sổ | Hamming đạt 29,76 dB ở điểm yếu nhất dải chắn. Blackman đạt 85,63 dB riêng tại 2.000 Hz |
| compare_orders.png | Giữ Hamming, đổi bậc 20/50/100 | 21/51/101 tap, trễ 1,25/3,125/6,25 ms |
| compare_fir_vs_iir_groupdelay.png | So trễ tại 250 và 600 Hz | FIR đều 25 mẫu. Butterworth bậc 6 khoảng 4,81 và 5,77 mẫu |

3. Ví dụ thử áp điều kiện trễ ≤ 4 ms, gợn ≤ 0,5 dB và suy hao tối thiểu ≥ 25 dB. Tự lọc các dòng Hamming rồi nêu lý do bậc 50 đạt cả ba. Đây là tiêu chí khảo sát. Hàm bỏ 101 mẫu đầu cho mọi thiết kế nên SNR của nó có thể khác đôi chút so với bài gốc bỏ 51 mẫu.

<a id="mr2"></a>

## Mở rộng 2 · Monte Carlo với tín hiệu và nhiễu ngẫu nhiên

**Câu hỏi thực hành** Khi thay đổi dữ liệu nhưng giữ nguyên bộ lọc thì hiệu quả lọc và độ chính xác trên bo thay đổi thế nào?

### 2.1. Chuẩn bị ba nhóm

| Nhóm | Sóng hữu ích | Tone nhiễu | Câu hỏi |
|---|---|---|---|
| A | 100–800 Hz | 1.200–3.500 Hz | Hai dải tách biệt thì SNR cải thiện bao nhiêu? |
| B | 800–999 Hz | 1.200–3.500 Hz | Khi tới gần 1 kHz, tín hiệu hữu ích mất bao nhiêu? |
| C | 100–800 Hz | 100–1.000 Hz | Nhiễu trong dải thông còn lại bao nhiêu? |

Mỗi lượt có 1–5 sóng hữu ích, 1–3 tone nhiễu, pha và biên độ ngẫu nhiên, thêm nhiễu trắng. Giữ hệ số quy đổi ADC đúng firmware. Seed 7000+r cho phép tạo lại lượt r với cùng mã và cấu hình.

### 2.2. Chạy mô phỏng trước

Chạy `practice_monte_carlo` tại thư mục MATLAB mới. Khối dưới là nội dung để đối chiếu, chỉ chạy một lần. N = 100 nghĩa là 100 lượt mỗi nhóm. Nếu muốn chạy thử ngắn hãy đặt N = 5 rồi trả về 100 trước khi lấy số báo cáo.

```matlab
S = load("simulation_output/simulation_results.mat");
assert(S.fs==8000 && S.fc==1000 && numel(S.b)==51)
g = 0.777941577874;
assert(abs(S.voltsPerSignalUnit-g)<1e-10)
t = (0:7999)'/S.fs;
N = 100;             % so luot moi nhom
bands = [100 800 1200 3500; 800 999 1200 3500; 100 800 100 1000];
labels = ["A","B","C"];
group = repelem(labels(:),N);
codes = zeros(8000,3*N,'uint16');
cleanFiltered = zeros(size(codes));
M = nan(3*N,7);
P = @(u) mean(u(52:end).^2);
for r = 1:3*N
    j = ceil(r/N);
    L = bands(j,:);
    seed = 7000+r;
    rs = RandStream('mt19937ar','Seed',seed);
    k = randi(rs,5); m = randi(rs,3);
    f = randperm(rs,L(2)-L(1)+1,k)+L(1)-1;
    q = randperm(rs,L(4)-L(3)+1,m)+L(3)-1;
    a = 0.2+0.8*rand(rs,k,1); a = 0.9*a/sum(a);
    c = 0.2+0.8*rand(rs,m,1); c = 0.5*c/sum(c);
    d = sin(2*pi*t*f + 2*pi*rand(rs,1,k))*a;
    tone = sin(2*pi*t*q + 2*pi*rand(rs,1,m))*c;
    sigma = 0.02+0.13*rand(rs);
    v = 1.65 + g*(d+tone+sigma*randn(rs,8000,1));
    clip = nnz(v<0 | v>3.3);
    codes(:,r) = uint16(round(min(3.3,max(0,v))*4095/3.3));
    x = (double(codes(:,r))*3.3/4095-1.65)/g;
    yd = filter(S.b,1,d);
    cleanFiltered(:,r) = yd;
    y = filter(S.b,1,x);
    si = 10*log10(P(d)/P(x-d));
    so = 10*log10(P(yd)/P(y-yd));
    M(r,:) = [seed sigma clip si so so-si -10*log10(P(yd)/P(d))];
end
R = array2table(M,'VariableNames',["Seed","Sigma","Clipped","SNRin", ...
    "SNRout","Gain_dB","Loss_dB"]);
R.Group = group;
out = fullfile("simulation_output","extensions","monte_carlo");
if ~isfolder(out), mkdir(out); end
writetable(R,fullfile(out,"sim.csv"))
save(fullfile(out,"inputs.mat"),"R","codes","bands","N","S","cleanFiltered")
for name = labels
    rows = R.Group==name & R.Clipped==0;
    gain = R.Gain_dB(rows);
    assert(~isempty(gain))
    disp(name)
    disp([nnz(rows) min(gain) mean(gain) max(gain) std(gain) mean(R.Loss_dB(rows))])
end
```

Các cột in sau mỗi tên nhóm lần lượt là số lượt không clipping, min/trung bình/max/độ lệch chuẩn của mức tăng SNR và tổn hao hữu ích trung bình, các mức tính bằng dB. Tổn hao dương nghĩa là mất công suất. Không suy ra tín hiệu được giữ tốt chỉ từ SNR. Kiểm tra riêng các lượt bị cắt đỉnh.

**Sau khi script chạy xong**, chạy thêm khối dưới trong Command Window để kiểm tra kích thước và lưu hình Monte Carlo.

```matlab
assert(height(R)==3*N && isequal(size(codes),[8000 3*N]))
disp(R(R.Clipped>0,:))
figure
subplot(2,1,1); boxchart(categorical(R.Group),R.Gain_dB); ylabel("SNR gain (dB)")
subplot(2,1,2); boxchart(categorical(R.Group),R.Loss_dB); ylabel("Signal loss (dB)")
exportgraphics(gcf,fullfile(out,"monte_carlo.png"))
```

### 2.3. Phát lại 15 lượt trên chip chuẩn

Nếu dùng `inputs.mat` cũ, chạy lại `practice_monte_carlo` một lần để lưu tín hiệu sạch sau lọc. Chạy M0.3 để chọn cổng nếu chưa có biến `port`. Sau đó chạy [practice_monte_carlo_hil.m](Matlab/practice_monte_carlo_hil.m).

```matlab
practice_monte_carlo_hil
disp(H(:,["Group","Seed","SNRin","SNRout","SNRout_STM32_dB","DeltaSNR_dB","RMSE"]))
winopen(fullfile(pwd,"simulation_output","extensions","monte_carlo"))
```

Script chọn 5 lượt không cắt đỉnh mỗi nhóm theo mức tăng SNR mô phỏng từ thấp đến cao, gần các phân vị 0%, 25%, 50%, 75% và 100%. Các nhãn A1–A5, B1–B5, C1–C5 theo thứ tự này. Kết quả của 15 lượt không đại diện cho tỷ lệ đạt của cả 300 lượt.

Mỗi lượt tự mở COM và bắt đầu từ sequence 0. Không reset chip giữa các gói. Nếu gián đoạn sau khi đã đo một số lượt, xem `hil_partial.csv`. Khi hoàn tất, script cập nhật `hil.csv`, lưu 15 cột đầu ra STM32 trong `hil_outputs.mat` và xuất hai ảnh.

- `hil_errors.png` thể hiện RMSE và MaxAbs trên 8.000 mẫu. Ngưỡng 10⁻⁴ chỉ áp dụng cho RMSE.
- `hil_snr.png` so sánh SNR đầu vào, SNR đầu ra, mức tăng và chênh lệch SNR đầu ra (STM32 trừ MATLAB). Cả hai dùng mẫu 52–8.000 và cùng tín hiệu sạch đã lọc `yd`. Với đầu ra `z`, SNR bằng `10*log10(P(yd)/P(z-yd))`. Độ trễ FIR đã có trong `yd`.

Chạy [plot_monte_carlo_hil](Matlab/plot_monte_carlo_hil.m) để xuất lại từ CSV mà không mở COM. CSV cũ chỉ đủ để vẽ đồ thị sai số.

**Mốc kiểm tra mô phỏng MATLAB R2025a** với đoạn mã ở trên, N = 100, không có mẫu bị cắt đỉnh. Đây là kết quả chạy trên PC, chưa phải kết quả STM32.

| Nhóm | Số lượt | Tăng SNR trung bình (dB) | Tổn hao hữu ích trung bình (dB) |
|---|---:|---:|---:|
| A | 100 | 17,7844 | 0,0005 |
| B | 100 | 15,2449 | 2,3619 |
| C | 100 | 0,9070 | ≈ 0 |

Nhóm B cho thấy SNR vẫn tăng dù bộ lọc đã làm giảm cả tín hiệu hữu ích. Nhóm C cho thấy nhiễu cùng dải rất khó tách chỉ bằng thông thấp.

<a id="mr3"></a>

## Mở rộng 3 · Tác động của dịch tần Doppler

1. Giữ bản UART chuẩn. Mở [test_doppler_impact.m](Matlab/test_doppler_impact.m). Chạy **không đối số** để mô phỏng trước. Hàm tái sử dụng chuỗi nhiễu trắng của bài gốc, giữ thang ADC và kiểm tra mã tại fd = 0.

```matlab
D = test_doppler_impact();
assert(height(D)==11 && all(D.Clipped==0))
disp(D(ismember(D.Doppler_Hz,[-1000 -800 0 400 500]),:))
disp(D(D.SNRout_MATLAB_dB<15,["Doppler_Hz","SNRout_MATLAB_dB"]))
```

2. Trong `simulation_output/extensions/doppler/sim` mở `doppler_impact_metrics.csv`, hình 07 và 08. Tại 0 Hz, SNR đầu ra khoảng 20,54 dB. Tại −1.000 Hz, nhiễu dịch từ 2.000 xuống 1.000 Hz và SNR còn khoảng 10,56 dB. Ở +500 Hz, sóng 600 Hz lên 1.100 Hz, tổng tổn hao hữu ích khoảng 0,85 dB. Tại −600 Hz, sóng 600 Hz pha đầu 0 trở thành sin(0) ngay trong mô hình. Không quy toàn bộ thay đổi ở mốc đó cho bộ lọc.
3. Chạy M0.3 nếu chưa có biến `port`. Chạy có đối số để MATLAB gửi 11 bản ghi xuống bo, mỗi lượt tự bắt đầu từ sequence 0. Không mở cổng bằng ứng dụng khác trong khi chờ.

```matlab
Dhw = test_doppler_impact(port);
assert(height(Dhw)==11 && all(Dhw.Clipped==0))
assert(all(isfinite(Dhw.RMSE_STM32_vs_MATLAB)) && all(Dhw.RMSE_STM32_vs_MATLAB<1e-4))
disp(Dhw(:,["Doppler_Hz","SNRout_MATLAB_dB","SNRout_STM32_dB","RMSE_STM32_vs_MATLAB"]))
disp(max(Dhw.RMSE_STM32_vs_MATLAB))
```

4. Giữ cả `extensions/doppler/sim` và `extensions/doppler/hil`. So hai đường trên hình 07. Hình 08 là phổ tham chiếu MATLAB tại 0, +400 và −800 Hz. Mốc 15 dB chỉ là ngưỡng khảo sát. Giải thích vì sao phải theo dõi cả tổn hao và SNR. Đây là mô hình dịch tone băng gốc, chưa mô phỏng toàn bộ kênh đa đường.

<a id="mr4"></a>

## Mở rộng 4 · Đếm chu kỳ bằng DWT và so hard-float với soft-float

### Cách nhanh với CubeProgrammer và MATLAB F5

Đặt **Current Folder** tại `THUC_HANH_MO_RONG/Matlab`. Nếu đã có cả `bench_hard.csv` và `bench_soft.csv`, **chạy thẳng bước 5** để phân tích ngoại tuyến. Chỉ cần nạp lại khi muốn đo mới hoặc khi cần khôi phục bản chuẩn. Có sẵn [mã C có DWT](firmware_dwt/main_uart_dwt.c) và [hệ số dùng khi biên dịch](firmware_dwt/fir_coefficients.h).

| Bước | Thao tác | Kiểm tra |
|---|---|---|
| 1 | Dùng CubeProgrammer nạp [bench_hard.bin](firmware_dwt/hard_float/bench_hard.bin) | Verify thành công, Disconnect, thả BOOT0 và nhấn NRST |
| 2 | Mở [measure_dwt_hard.m](Matlab/measure_dwt_hard.m), nhấn F5, chọn COM của CP2102 | Đủ 125 khối và có `bench_hard.csv` mới |
| 3 | Nạp [bench_soft.bin](firmware_dwt/soft_float/bench_soft.bin) như bước 1 | Verify, Disconnect và reset như trên |
| 4 | Mở [measure_dwt_soft.m](Matlab/measure_dwt_soft.m), nhấn F5 và chọn COM | Đủ 125 khối và có `bench_soft.csv` mới |
| 5 | Mở [analyze_dwt_results.m](Matlab/analyze_dwt_results.m) và nhấn F5 | Kiểm tra ngày của hai CSV, bảng, tỷ số tăng tốc và Figure 4 ô |
| 6 | Nếu bo đang chạy bản đo, nạp lại [TTVT_UART.bin](firmware_uart_hse/TTVT_UART.bin) | Verify, Disconnect, thả BOOT0 và nhấn NRST. Chạy kiểm tra bên dưới |

**Mỗi lần nạp sẽ ghi đè chương trình trên bo.** Dùng đúng Black Pill và sơ đồ 5 dây ở A2. Chỉ cấp nguồn từ Micro-USB của DevKit khi nối VIN–5V. Chọn UART, đúng COM, 115200, Even, 8 bit dữ liệu, 1 bit dừng. Giữ BOOT0, nhấn thả NRST, thả BOOT0, nhấn Connect. Xác nhận đúng chip trước khi chọn Erasing & Programming, duyệt tới BIN tương ứng, đặt `0x08000000`, bật Verify after programming và nhấn Start Programming. Đóng CubeProgrammer trước khi chạy MATLAB.

**Chọn đúng bản khi đo.** Hard và soft đều trả 267 byte mỗi khối, không gửi tên firmware. Hai file F5 gán nhãn theo lựa chọn của bạn, không tự nhận dạng được bản đang chạy. Cửa sổ chọn COM có thể hủy bằng Cancel. Khi gặp lỗi khung, kiểm tra firmware, COM và reset trước khi thử lại.

Kết quả nằm trong `Matlab/simulation_output/extensions/bench`. Hai lượt đo kiểm tra RMSE dưới 0,0001 rồi mới ghi CSV. Cột `RunRMSE` là sai số của cả lượt 8.000 mẫu, lặp lại cho 125 dòng. CSV cũ thiếu cột đó vẫn đọc được và bảng tổng hợp ghi NaN cho RMSE chưa lưu. Khi chạy phân tích, xem thời điểm hai tệp để tránh ghép nhầm lượt. Mỗi lần chạy, tệp sắp bị thay được sao lưu trong `bench/history/<thời điểm>`. Hình mới là `benchmark_dwt.png`, bảng mới là `summary.csv`. Sau khi đo lại, cần chạy bước 5 để cập nhật cả hai.

**Kiểm tra khôi phục trong Command Window**. Đổi COM4 thành cổng thực tế. Lượt này dùng giao thức chuẩn 263 byte.

```matlab
port = "COM4";
S = load("simulation_output/simulation_results.mat");
[y,z] = fir_extension_run(S.adcCode,S.b,port);
restoreRMSE = sqrt(mean((y-z).^2))
assert(numel(z)==8000 && all(isfinite(z)) && restoreRMSE<1e-4)
```

Sau khi đạt, có thể chuyển thẳng sang [bài 5](#mr5). Các bước thủ công dưới đây dành cho trường hợp cần biên dịch lại hoặc tìm hiểu cách đo.

**Phạm vi đo.** Bắt đầu sau khi dựng tiêu đề trả lời và kết thúc ngay sau vòng xử lý count mẫu. Số chu kỳ bao gồm giải mã ADC, FIR, nhân 10.000, làm tròn và xếp byte kết quả. Không tính chờ UART, gửi phản hồi, reset lịch sử hay dựng header. Đặt tên phép đo là “xử lý một khối 64 mẫu”. Muốn đo riêng FIR, tách sẵn 64 mã ra mảng đầu vào, chỉ đặt bộ đếm quanh vòng gọi `FIR_ProcessSample` và lưu kết quả vào mảng được dùng để đóng gói sau đó.

### Cách thủ công khi cần biên dịch lại

#### Bước 1. Tạo bản sao ASCII

Mở **PowerShell tại gốc dự án**, giữ nguyên cửa sổ này cho cả ba khối lệnh. Trong MATLAB, gõ `pwd` rồi sao chép đường dẫn tuyệt đối của thư mục `THUC_HANH_MO_RONG/Matlab` để nhập khi PowerShell hỏi. Mỗi lần chạy bước 1 tạo thư mục tạm riêng. Không sửa CubeMX, firmware UART gốc hay các hệ số gốc.

```powershell
$ErrorActionPreference = 'Stop'
$root = 'E:\Project\Thông tin vô tuyến'
Set-Location -LiteralPath $root
$work = Join-Path $env:TEMP ("TTVT_bench_" + [guid]::NewGuid().ToString('N'))
if ($work -match '[^\x00-\x7F]') { throw 'Chon TEMP chi co ky tu ASCII' }
New-Item -ItemType Directory -Path $work | Out-Null
$base = Join-Path $root 'stm32/stm32cubemx/TTVT'
foreach ($item in 'Core','Drivers','STM32F411CEUX_FLASH.ld') {
    Copy-Item -LiteralPath (Join-Path $base $item) -Destination $work -Recurse
}
Copy-Item 'THUC_HANH_MO_RONG/firmware_uart_hse/main_uart.c' $work
$matlabDir = (Read-Host 'Dan duong dan THUC_HANH_MO_RONG/Matlab tu pwd MATLAB, khong kem dau nhay').Trim()
$header = Join-Path $matlabDir 'simulation_output/fir_coefficients.h'
Copy-Item -LiteralPath $header -Destination "$work/Core/Inc/fir_coefficients.h" -Force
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
foreach ($marker in 'FIR_MAX_RESPONSE_SIZE + 4U','uint32_t t0 =','uint32_t delta =','delta >> shift') {
    if (!$c.Contains($marker)) { throw "Thieu $marker. Dung lai va kiem tra ban sao." }
}
Set-Content -Encoding ascii -LiteralPath main_uart.c -Value $c
```

Chạy `Select-String -Path main_uart.c -Pattern 'CYCCNT|FIR_MAX_RESPONSE_SIZE \+ 4U|delta >>'`. Phải thấy các vị trí bật, đọc đầu/cuối và ghi kết quả. Nếu file nguồn đã thay đổi làm phép thay chuỗi không khớp, dừng để đối chiếu [main_uart.c](firmware_uart_hse/main_uart.c) trước khi build.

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

**Thao tác này xóa sector 0 và 1 rồi ghi Flash.** Chỉ dùng trên đúng Black Pill của dự án khi đã lưu chương trình cần giữ. Đảm bảo có [BIN chuẩn để khôi phục](firmware_uart_hse/TTVT_UART.bin). Đóng mọi kết nối COM. Giữ BOOT0, nhấn rồi thả NRST, thả BOOT0. Điền cổng thật và chọn đúng một bản mỗi lượt.

```powershell
$port = 'COM4'
$image = 'bench_hard.bin'
if (!(Test-Path $cli) -or !(Test-Path $image)) { throw 'Kiem tra CLI va BIN' }
& $cli -c "port=$port" br=115200 -e 0 1 -w $image 0x08000000 -v -s 0x08000000
if ($LASTEXITCODE -ne 0) { throw 'Kiem tra ket noi va verify' }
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


#### Bước 6. So sánh hai bảng vừa đo

Sau khi đã nạp lần lượt hard và soft, kiểm tra cả hai CSV được tạo trong lần thực hành này. Nếu muốn chạy lại nhiều lần, lưu bản sao trước khi ghi lại cùng tên.

```matlab
folder = fullfile("simulation_output","extensions","bench");
hard = readtable(fullfile(folder,"bench_hard.csv"));
soft = readtable(fullfile(folder,"bench_soft.csv"));
assert(height(hard)==125 && height(soft)==125)
assert(isequal(hard.Sequence,(0:124)') && isequal(soft.Sequence,hard.Sequence))
speedup = median(soft.Cycles)/median(hard.Cycles)
summaryBench = table(["hard";"soft"], ...
    [median(hard.Cycles);median(soft.Cycles)], ...
    [max(hard.Cycles);max(soft.Cycles)], ...
    [median(hard.usPerSample);median(soft.usPerSample)], ...
    [max(hard.Load_pct);max(soft.Load_pct)], ...
    'VariableNames',["ABI","MedianCyclesBlock","MaxCyclesBlock","Median_us","PeakLoad_pct"]);
disp(summaryBench)
writetable(summaryBench,fullfile(folder,"summary.csv"))
```

`speedup` lớn hơn 1 cho biết bản hard nhanh hơn theo trung vị. Nếu đạt 2 thì một khối trên bản soft tốn gấp đôi số chu kỳ bản hard. Không ghi con số ví dụ thành kết quả đo.

#### Bước 7. Khôi phục bản UART chuẩn trước khi sang bài 5

1. Đóng mọi chương trình giữ COM. Trong PowerShell ở thư mục tạm chạy `Set-Location -LiteralPath $root`, rồi chạy khối chuẩn bị trong **Phương án PowerShell ở cuối A4** để xác nhận đường dẫn BIN chuẩn và COM. Để dùng bản sao chuẩn, đặt `$standard = Join-Path $root 'THUC_HANH_MO_RONG/firmware_uart_hse/TTVT_UART.bin'` sau khối chuẩn bị.
2. Vào bootloader theo bước 2 của A4 và chạy khối PowerShell thứ hai ở cuối A4, sau đó thực hiện **A5**. Phải verify thành công. Nếu dừng buổi thực hành ngay sau bài 4, vẫn nên khôi phục ở bước này.
3. Trong MATLAB, giữ thư mục `THUC_HANH_MO_RONG/Matlab` và cổng `port` của M0.3. Chạy khối kiểm tra bên dưới. Lần này không có đối số thứ tư `true`.

```matlab
[y,z] = fir_extension_run(S.adcCode,S.b,port);
assert(numel(z)==8000 && all(isfinite(z)))
restoreRMSE = sqrt(mean((y-z).^2))
assert(restoreRMSE<1e-4)
```

Nếu sai header từ gói thứ hai, kiểm tra đã nạp đúng `TTVT_UART.bin`. Không tiếp tục bài 5 khi chưa phục hồi được giao thức 263 byte.

<a id="mr5"></a>

## Mở rộng 5 · BPSK và tỷ lệ lỗi bit BER

1. Mở [test_bpsk_ber_stm32.m](Matlab/test_bpsk_ber_stm32.m). Chạy mô phỏng trước. Script tạo 1.000 bit × 8 mẫu, ánh xạ ±0,16, thêm tone 2.000 Hz và nhiễu Gaussian rồi lượng tử hóa. Tại bit MATLAB thứ k, lấy mẫu `i = (k-1)*8 + 5` trước lọc và `i+25` sau lọc. Chỉ chấm bit 5–996 để tránh quá độ đầu và thiếu mẫu cuối.

```matlab
B = test_bpsk_ber_stm32();
assert(height(B)==7 && all(B.BitsScored==992) && all(B.Clipped==0))
disp(B(:,["EbN0_dB","ErrRaw","ErrMATLAB","BERraw","BERmatlab"]))
```

2. Mở `simulation_output/extensions/bpsk/sim` xem `bpsk_ber.csv` và `09_bpsk_ber.png`. Mốc MATLAB ở 6 dB là 288 lỗi trước lọc và 8 lỗi sau lọc trên 992 bit. Tại 10 và 12 dB, bản ghi mô phỏng gốc có 0 lỗi quan sát được. Điểm 0 trên hình log được hiển thị tạm tại 0,5/992. Dùng số đếm trong CSV để báo cáo.
3. Với bo đang chạy bản chuẩn, dùng biến `port` ở M0.3. Đợi đủ 7 lượt.

```matlab
Bhw = test_bpsk_ber_stm32(port);
assert(height(Bhw)==7 && all(Bhw.BitsScored==992) && all(Bhw.Clipped==0))
assert(all(isfinite(Bhw.RMSE)) && all(Bhw.RMSE<1e-4))
disp(Bhw(:,["EbN0_dB","ErrRaw","ErrMATLAB","ErrSTM32","BERstm32","RMSE"]))
disp(Bhw(Bhw.ErrMATLAB~=Bhw.ErrSTM32,:))
```

4. Mở `simulation_output/extensions/bpsk/hil`. So sánh ba cột số lỗi cùng mẫu số 992. Nếu lệch ít bit dù RMSE tốt, xét các mẫu gần ngưỡng 0 vì đầu ra STM32 chỉ giữ bước 0,0001. Nếu sai nhiều, kiểm tra bù 25 mẫu và thứ tự bit. Không dịch riêng một bên khi tính RMSE giữa hai đầu ra FIR.
5. Khi viết báo cáo, nêu rõ phép thử quyết định từ một mẫu mỗi bit và có tone nhiễu cố định. Nếu nhiều lượt ở nhiều seed, cộng số lỗi rồi chia tổng số bit chấm. Không suy rộng kết quả một bản ghi thành BER lý thuyết.

<a id="c"></a>

## C. Thu kết quả, kết thúc buổi thực hành

### C1. Kiểm kê và lưu bản riêng

Trong MATLAB, kiểm tra ngày sửa các file để tránh dùng lại CSV của lượt cũ. Các bài mô phỏng và HIL lưu ở hai thư mục khác nhau. Chỉ đánh dấu một bài HIL hoàn thành khi đã chạy xong lệnh kiểm tra của bài đó.

```matlab
files = dir(fullfile("simulation_output","**","*.csv"));
inventory = struct2table(files);
disp(inventory(:,["folder","name","date","bytes"]))
```

Khi đã xác nhận đúng lượt, tạo một thư mục cuối buổi. Khối sao chép này không thay đổi bản kết quả chuẩn trong `KET_QUA_THUC_NGHIEM_MOI`.

```matlab
assert(endsWith(string(pwd),"\THUC_HANH_MO_RONG\Matlab"),"Mo lai thu muc THUC_HANH_MO_RONG/Matlab o M0.2")
dest = fullfile(fileparts(pwd),"hoan_tat_"+string(datetime("now","Format","yyyyMMdd_HHmmss")));
assert(~isfolder(dest))
[ok,msg] = copyfile(pwd,dest);
assert(ok,"%s",msg)
disp(dest)
```

Ghi kèm tên COM, ngày, phiên bản MATLAB, clock, firmware từng phần và các bài chưa chạy. Bản `hoan_tat_...` nằm trong `THUC_HANH_MO_RONG`, cạnh thư mục `Matlab`. Không điền NaN thành 0.

### C2. Phiếu hoàn thành

- [ ] Bài gốc có hình 01–06, `simulation_results.mat`, hệ số, CSV 8.000 mẫu và RMSE đạt.
- [ ] Bài 1 có `filter_comparison_metrics.csv` và 3 hình, đã ghi lý do chọn bậc 50.
- [ ] Bài 2 có các seed, dữ liệu phát lại, biểu đồ, số lượt mô phỏng và số lượt HIL thực sự chạy.
- [ ] Bài 3 có 11 mốc, SNR và tổn hao, không nhầm dữ liệu sim với hil.
- [ ] Bài 4 có số đo của hai bản, bảng so sánh và xác nhận đã nạp lại firmware chuẩn.
- [ ] Bài 5 có BER và số bit sai trước lọc, sau MATLAB và sau STM32 tại 7 mức.
- [ ] Đã lưu bản cuối buổi. Đã đóng cổng COM rồi mới tháo nguồn.

### C3. Đóng cổng và tháo thiết bị

Đợi lượt truyền kết thúc, chạy `clear cleanupSerial serial` trong MATLAB nếu còn biến của bài gốc. Đóng CubeProgrammer, Serial Monitor hoặc ứng dụng khác đang giữ COM. Rút Micro-USB khỏi DevKit trước khi tháo dây. Không cần xóa Flash hay kết nối USB-C của Black Pill.

## Tra nhanh khi gặp lỗi

| Hiện tượng | Kiểm tra theo thứ tự |
|---|---|
| Không thấy COM | Cáp dữ liệu → driver CP210x → cổng USB → Device Manager |
| Có COM nhưng không mở được | Đóng CubeProgrammer → giải phóng biến serial → kiểm tra lại `serialportlist("available")` |
| CLI báo không kích hoạt được | Đúng cổng và bo → EN–GND, GND chung, hai đường UART → vào lại BOOT0/NRST |
| MATLAB timeout gói đầu | BOOT0 thấp và reset → đợi LED → kiểm tra đúng firmware và 263/267 byte |
| Gói đầu qua nhưng gói sau sai header | Kiểm tra còn 4 byte DWT chưa đọc → dùng đúng chế độ → reset và chạy từ đầu |
| RMSE cao ngay từ đầu | Đối chiếu MAT, b, g, số nguyên có dấu, chia 10.000 và khởi tạo từ seq = 0 |
| Sai lặp lại mỗi 64 mẫu | Kiểm tra lịch sử có bị xóa ở ranh giới gói hay không |
| Máy báo không có biến port hoặc S | Mở lại thư mục `THUC_HANH_MO_RONG/Matlab` ở M0.2 rồi chạy M0.3 với firmware chuẩn |
| Thấy NaN ở cột chip | Hàm vừa chạy không có đối số COM hoặc bảng HIL chưa chạy đủ |
| Chỉ có máy tính, chưa cắm bo | Ở Phần I chỉ có thể làm B1–B2 trên PC. Sau khi đã có bản gốc đạt, có thể làm riêng phần mô phỏng 1, 2, 3, 5 ở Phần II |

