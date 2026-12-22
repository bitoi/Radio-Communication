# Thực hành STM32 FIR · Hoàn thành phiên bản cũ trước, mở rộng sau

**Lần đầu chỉ làm [Phần I](#goc).** Bạn sẽ nạp chương trình UART chuẩn, chạy hai script MATLAB gốc, kiểm tra 8.000 mẫu, lưu kết quả rồi tháo bo. Đến cuối B5 là hoàn thành toàn bộ bài cũ. Khi muốn phát triển tiếp, mở [Phần II](#moi) trong một buổi riêng.

**Thiết bị** · Black Pill STM32F411CEU6, ESP32 DevKit dùng IC CP2102, cáp Micro-USB có dây dữ liệu, 5 dây nối, máy Windows có MATLAB R2025a và Signal Processing Toolbox. Dùng ADC mô phỏng 12-bit, không cần lắp mạch analog. Tất cả lệnh bên dưới dành cho dự án tại `E:\Project\Thông tin vô tuyến`.

**Cách đọc.** Dán các khối `powershell` vào Windows PowerShell và các khối `matlab` vào MATLAB Command Window. Chạy từng khối theo thứ tự, không dán tất cả một lần. Nếu lệnh `assert` báo lỗi, kiểm tra ngay bước vừa chạy. Các số minh họa là mốc đối chiếu, khi viết báo cáo dùng số đo mới của chính lượt chạy.

<a id="goc"></a>

## PHẦN I · Thực hành trọn vẹn phiên bản cũ

Phiên bản cũ ở đây là bộ FIR Hamming 51 tap đã chạy thành công trên Black Pill với CP2102. Tên script còn chữ USB vì PC kết nối USB tới CP2102. Phía STM32 nhận và trả dữ liệu bằng USART1.

| Bước | Việc làm | Dấu hiệu hoàn thành |
|---|---|---|
| [A1–A3](#a) | Kiểm tra tệp, nối 5 dây, xác định COM | PC nhận đúng CP2102 |
| A4–A5 | Nạp BIN chuẩn, chuyển sang chế độ chạy | Verify thành công, PC13 nháy hai lần |
| [B1–B2](#b) | Chạy mô phỏng MATLAB gốc | Có 5 hình, hệ số FIR và MAT |
| B3 | Gửi mẫu xuống STM32 và đọc kết quả | 8.000 mẫu, không lỗi khung và RMSE dưới 10⁻⁴ |
| [B4–B5](#luugoc) | Đọc hình, lưu riêng kết quả, đóng COM và tháo bo | Có bản ghi hoàn chỉnh để nộp hoặc so sánh về sau |

<a id="a"></a>

## A. Đấu nối và nạp chương trình chuẩn

### A1. Xác định đúng file

| Tệp | Dùng lúc nào? |
|---|---|
| [TTVT_UART.bin](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/TTVT_UART.bin) | File máy đã biên dịch. Nạp trực tiếp vào Flash của STM32 |
| [main_uart.c](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c) | Mã nguồn để đọc hiểu, không cần sửa hay biên dịch lại khi dùng BIN có sẵn |
| [Thongtinvotuyen.m](../TTVT/Matlab/Thongtinvotuyen.m) | Tạo hệ số, tín hiệu và đáp án MATLAB |
| [run_stm32_fir_usb.m](../TTVT/Matlab/run_stm32_fir_usb.m) | Gửi bộ mẫu gốc qua cổng COM và lưu CSV |

Nếu bo đã có đúng firmware chuẩn và bạn chỉ muốn chạy lại, làm A2, A3 rồi chuyển thẳng sang A5 và B. Nếu dùng bo mới hoặc không chắc đang chạy phiên bản nào, thực hiện đủ A4–A5 sau khi xác nhận có thể ghi đè Flash. Bài gốc dùng BIN sẵn nên không cần mở CubeIDE để biên dịch lại.

### A2. Nối 5 dây khi hai bo đã ngắt nguồn

![Nối DevKit CP2102 với Black Pill](../KET_QUA_THUC_NGHIEM_MOI/so_do_noi_5_day.png)

| Dây | Đầu thứ nhất | Đầu thứ hai | Mục đích |
|---|---|---|---|
| 1 | EN trên DevKit | GND trên chính DevKit | Giữ ESP32 reset |
| 2 | GND DevKit | GND Black Pill | Chung mốc điện áp |
| 3 | VIN DevKit | 5V Black Pill | Cấp nguồn theo đúng cấu hình hai bo của dự án |
| 4 | TX0 DevKit | PA9 / A9 Black Pill | STM32 phát về CP2102 |
| 5 | RX0 DevKit | PA10 / A10 Black Pill | STM32 nhận từ CP2102 |

Kiểm tra lại nhãn chân trước khi cắm cáp. **Chỉ cấp nguồn qua Micro-USB của DevKit. Không cắm USB-C của Black Pill đồng thời với dây VIN–5V.** TX0 và RX0 là nhãn theo phía ESP32 trên bo này. Nếu dùng module chuyển đổi khác, xem lại sơ đồ của đúng module.

### A3. Tìm COM và kiểm tra công cụ

1. Nhấn Windows + X → Device Manager → Ports (COM & LPT). Cắm Micro-USB vào DevKit. Ghi lại số cổng mới có tên Silicon Labs CP210x. Ví dụ dưới dùng COM4. Nếu máy hiện COM7, thay COM4 bằng COM7 ở **cả hai cửa sổ**.
2. Không thấy cổng thì kiểm tra cáp có truyền dữ liệu và [driver CP210x của Silicon Labs](https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers). Có COM mới chỉ xác nhận PC nhận CP2102.
3. Mở PowerShell và chạy khối chuẩn bị. Khối này chưa ghi Flash.

```powershell
$root = 'E:\Project\Thông tin vô tuyến'
Set-Location -LiteralPath $root
$port = 'COM4'
$cli = Join-Path $root 'stm32/instalcubeprog/bin/STM32_Programmer_CLI.exe'
$standard = Join-Path $root 'KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/TTVT_UART.bin'
Get-Item -LiteralPath $cli,$standard -ErrorAction Stop | Select-Object FullName,Length
[System.IO.Ports.SerialPort]::GetPortNames()
```

Phải thấy cả CLI và BIN, BIN chuẩn trong dự án hiện có 5.548 byte. Nếu đóng PowerShell rồi mở lại, chạy lại A3 để tạo lại các biến.

### A4. Vào bootloader rồi ghi Flash

**Lệnh dưới xóa sector 0 và 1 trên bo được chọn.** Chỉ tiếp tục khi đúng cổng, đúng Black Pill và đã lưu chương trình cũ cần giữ. Đóng Serial Monitor, PuTTY và mọi kết nối CubeProgrammer. Trong MATLAB nếu đã chạy bài gốc, dùng `clear cleanupSerial serial` để nhả COM.

1. Nhấn **giữ BOOT0** trên STM32.
2. Trong lúc vẫn giữ BOOT0, bấm rồi thả **NRST**.
3. Đợi khoảng một giây và thả BOOT0. Không bấm NRST thêm trước khi chạy lệnh.
4. Quay lại PowerShell, chạy lệnh nạp sau.

```powershell
if (!(Test-Path -LiteralPath $cli) -or !(Test-Path -LiteralPath $standard)) {
    throw 'Kiem tra lai buoc A3'
}
& $cli -c "port=$port" br=115200 -e 0 1 -w $standard 0x08000000 -v -s 0x08000000
if ($LASTEXITCODE -ne 0) { throw 'Nap hoac verify that bai' }
```

5. Kiểm tra log xác nhận ghi và verify thành công. Nếu thấy `Activating device: KO`, đừng đổi địa chỉ Flash. Đối chiếu COM, EN–GND, PA9/PA10 rồi lặp đúng thao tác BOOT0 và NRST.

### A5. Chuyển về chạy ứng dụng

Để BOOT0 thấp, bấm thả NRST một lần. PC13 nháy hai lần khi chương trình chuẩn khởi động. Đợi khoảng một giây. Nếu dùng CubeProgrammer GUI, Disconnect rồi đóng ứng dụng. Từ đây MATLAB cần quyền sử dụng cổng COM. Không giữ BOOT0 khi chạy bình thường.

<a id="b"></a>

## B. Chạy bài gốc và chốt mốc đối chiếu

### B1. Kiểm tra MATLAB, đường dẫn và kết quả cũ

Mở MATLAB R2025a. Lưu công việc đang làm vì hai script gốc có lệnh `clear`, trong đó script thiết kế còn đóng hình đang mở. Trong Command Window chạy:

```matlab
cd('E:\Project\Thông tin vô tuyến\TTVT\Matlab')
pwd
ver
which fir1
which Thongtinvotuyen
which run_stm32_fir_usb
serialportlist("available")
```

Nếu thiếu `fir1`, kiểm tra Signal Processing Toolbox. Hai lệnh `which` cho script phải trỏ tới đúng thư mục `TTVT/Matlab`. Nếu có nhiều bản trùng tên, dùng `which Thongtinvotuyen -all` để kiểm tra.

Các script ghi vào `simulation_output`, có thể thay file cùng tên. Tạo bản lưu trước lần thực hành nếu cần giữ kết quả vừa có. Bản lưu nằm ngoài thư mục được sao chép.

```matlab
if isfolder("simulation_output")
    old = fullfile("practice_runs","before_"+string(datetime("now","Format","yyyyMMdd_HHmmss")));
    if ~isfolder("practice_runs"), mkdir("practice_runs"); end
    assert(~isfolder(old))
    [ok,msg] = copyfile("simulation_output",old);
    assert(ok,"%s",msg)
end
```

### B2. Tạo tín hiệu và bộ lọc trên PC

Chạy riêng lệnh này. Có thể mở file trong Editor rồi nhấn F5.

```matlab
Thongtinvotuyen
```

Xem 5 hình và bảng in trong Command Window. Mở [thư mục kết quả](../TTVT/Matlab/simulation_output) để tìm `simulation_results.mat`, `fir_coefficients.h`, `fir_coefficients.csv`, `simulation_metrics.csv` và các hình 01–05. Kiểm tra bằng lệnh sau.

```matlab
S = load("simulation_output/simulation_results.mat");
assert(S.fs==8000 && S.fc==1000 && S.filterOrder==50 && numel(S.b)==51)
assert(numel(S.adcCode)==8000 && all(S.adcCode(:)>=0 & S.adcCode(:)<=4095))
assert(abs(S.voltsPerSignalUnit-0.777941577874)<1e-10)
disp(readtable("simulation_output/simulation_metrics.csv"))
```

Mốc gốc là trễ 25 mẫu, gợn 0,314 dB, suy hao tại 2.000 Hz khoảng 60,95 dB và SNR từ 4,54 lên 20,54 dB. Nếu khác nhiều, kiểm tra `rng(7,"twister")` và tham số gốc. Việc MATLAB tạo lại header không tự thay đổi firmware đã nạp. Trong hướng dẫn này giữ nguyên bộ hệ số của bo.

### B3. Gửi dữ liệu xuống bo thật

1. Đợi bo chạy ứng dụng và bảo đảm A5 đã xong.
2. Chạy `run_stm32_fir_usb` trong Command Window. Khi xuất hiện `Nhap cong COM cua STM32`, gõ riêng `COM4` hoặc tên thực tế **không có dấu nháy**, nhấn Enter.
3. Theo dõi tiến độ tới `Da xu ly 8000/8000 mau.` và dòng `Sai so RMS so voi MATLAB`. PC gửi 125 yêu cầu FIR1, mỗi yêu cầu 64 mẫu, chờ đủ OUT1 rồi mới gửi tiếp. LED đảo trạng thái theo gói.
4. Chỉ khi script kết thúc thành công, lưu hình đang hiển thị và chạy kiểm tra dưới đây. Nếu có lỗi, không dùng CSV của lần trước để kết luận lần này đạt.

```matlab
clear cleanupSerial serial
exportgraphics(gcf,"simulation_output/06_doi_chieu_MATLAB_STM32.png","Resolution",180)
T0 = readtable("simulation_output/stm32_usb_results.csv");
assert(height(T0)==8000 && isequal(T0.Sample,(0:7999)'))
e = T0.STM32_Output - T0.MATLAB_Output;
rmse0 = sqrt(mean(e.^2));
[peak0,idx0] = max(abs(e));
disp([rmse0 peak0 idx0-1])
assert(all(isfinite(e)) && rmse0<1e-4)
disp(T0([1 65 101],:))
```

Mục tiêu là đủ 8.000/8.000 mẫu, không có lỗi header/sequence/count và RMSE dưới 0,0001. [Bản ghi tham chiếu](../KET_QUA_THUC_NGHIEM_MOI/stm32_usb_results.csv) đạt khoảng 0,0000288029. Ba mẫu n = 0, 64, 100 có đầu ra tương ứng 0,0001, 0,4971 và 0,2834. So sánh hai đầu ra cùng chỉ số. Chỉ bù trễ 25 mẫu khi đối chiếu với tín hiệu sạch.

<a id="luugoc"></a>

### B4. Đọc sáu hình và lưu riêng kết quả phiên bản cũ

1. Mở các hình theo thứ tự bên dưới. Ghi lại số liệu từ lần chạy của bạn. Nếu hình 06 không phải đồ thị so sánh, chọn đúng cửa sổ MATLAB có tiêu đề `Doi chieu FIR: MATLAB va STM32` rồi chạy lại dòng `exportgraphics` ở B3.
2. Đối chiếu tín hiệu sạch với tín hiệu sau lọc đã bù trễ ở hình 01. Ở hình 06, so hai đầu ra FIR cùng chỉ số. Zoom vào đoạn đầu để thấy thời gian khởi động. Xem thêm [giải thích từng hình](02_Ban_chat_FIR.md) và [truy vết từng mẫu](05_Truy_vet_mau_thuc_nghiem.md).

| Hình | Câu hỏi cần trả lời khi trình bày |
|---|---|
| 01 · Miền thời gian | Sau khi bù 25 mẫu, dạng sóng có bám sát tín hiệu sạch hơn không? |
| 02 · Đáp ứng tần số | Bộ lọc giữ 250 và 600 Hz, giảm 2.000 Hz bao nhiêu? |
| 03 · Phổ | Đỉnh nhiễu 2.000 Hz trong bản ghi thay đổi thế nào? |
| 04 · Hệ số | Có 51 hệ số đối xứng quanh k = 25 không? |
| 05 · SNR | SNR trước và sau lọc là bao nhiêu? |
| 06 · Thực nghiệm | Đường STM32 có trùng sát đường MATLAB và RMSE có đạt không? |

3. Chạy khối dưới tại `TTVT/Matlab` sau khi B3 hoàn tất. MATLAB tạo thư mục `practice_runs/goc_yyyyMMdd_HHmmss`. Trong đó, thư mục `simulation_output` chỉ chứa **11 tệp kết quả gốc** gồm 6 PNG, 3 CSV, 1 MAT và 1 header. Hai script và thông tin lần chạy được lưu ở cấp trên. Nếu máy đã có các kết quả thí nghiệm khác từ trước, chúng không được sao chép vào bản gốc này.

```matlab
src = fullfile(pwd,"simulation_output");
base = fullfile(pwd,"practice_runs","goc_"+string(datetime("now","Format","yyyyMMdd_HHmmss")));
assert(~isfolder(base))
target = fullfile(base,"simulation_output");
mkdir(target)
names = ["01_tin_hieu_thoi_gian.png","02_dap_ung_tan_so.png", ...
    "03_pho_tin_hieu.png","04_he_so_FIR.png","05_so_sanh_SNR.png", ...
    "06_doi_chieu_MATLAB_STM32.png","fir_coefficients.csv", ...
    "simulation_metrics.csv","stm32_usb_results.csv", ...
    "simulation_results.mat","fir_coefficients.h"];
assert(all(isfile(fullfile(src,names))))
for file = names
    [ok,msg] = copyfile(fullfile(src,file),fullfile(target,file));
    assert(ok,"%s",msg)
end
assert(all(isfile(fullfile(target,names))))
copyfile("Thongtinvotuyen.m",base)
copyfile("run_stm32_fir_usb.m",base)
save(fullfile(base,"kiem_tra_goc.mat"),"rmse0","peak0","idx0","portName")
disp(base)
```

4. Mở đường dẫn vừa in trong File Explorer. Ghi lại tên thư mục `goc_...`. Nếu muốn nộp riêng phiên bản cũ, dùng chính bản lưu này. Vị trí lỗi lớn nhất lưu trong `idx0` theo chỉ số MATLAB, trừ 1 để ra số mẫu n.

### B5. Kiểm tra lần cuối và kết thúc buổi thực hành cũ

- [ ] Bo chạy `TTVT_UART.bin`, MATLAB nhận 125/125 gói, không báo sai header, sequence hoặc count.
- [ ] Đã xác nhận 8.000 dòng với Sample từ 0 đến 7.999, RMSE dưới 0,0001.
- [ ] Đã lưu 11 tệp kết quả, hai script gốc và `kiem_tra_goc.mat` vào đúng thư mục có ngày giờ.
- [ ] Đã chạy `clear cleanupSerial serial` trong MATLAB, đóng phần mềm giữ COM và rút Micro-USB khỏi DevKit trước khi tháo dây. Firmware vẫn nằm trong Flash.

> **Dừng tại đây nếu bạn đang thực hành phiên bản cũ.** Bài gốc đã hoàn thành. Không cần chạy bất kỳ lệnh nào ở Phần II để có kết quả của phiên bản này.

---

<a id="moi"></a>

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

Số 1–5 theo bảng ưu tiên trong [ghi chú mở rộng](Ghi_chu_mo_rong_FIR_va_Monte_Carlo.md). Trong [file đề xuất trước](../DE_XUAT_CAI_THIEN_VA_MO_RONG.md), so sánh thiết kế ở Mục 2, DWT ở Mục 3, Doppler ở Mục 4 và BPSK ở Mục 5. Monte Carlo được bổ sung từ ghi chú. Hướng dẫn này kết thúc sau BPSK và lưu kết quả.

**Giữ lại** firmware UART chuẩn cho các lượt HIL của bài 2, 3 và 5, cùng bộ hệ số, thang ADC và bản ghi MATLAB ở B4. **Bổ sung** bốn hàm có sẵn trong dự án vào thư mục thực hành mới. Bài 2 có mã để tự tạo script. Riêng bài 4 biên dịch hai bản đo tạm rồi nạp lại firmware chuẩn.

| Tệp bổ sung | Vai trò |
|---|---|
| [compare_filters.m](../TTVT/Matlab/compare_filters.m) | So sánh các thiết kế trên PC |
| [fir_extension_run.m](../TTVT/Matlab/fir_extension_run.m) | Hàm dùng chung để xử lý dữ liệu và truyền nhận, không bấm Run riêng |
| [test_doppler_impact.m](../TTVT/Matlab/test_doppler_impact.m) | Tạo và kiểm tra 11 mức dịch tần |
| [test_bpsk_ber_stm32.m](../TTVT/Matlab/test_bpsk_ber_stm32.m) | Thử BPSK và đếm lỗi bit |

### M0.2. Mở buổi mới và tạo bản làm việc riêng

1. Mở MATLAB. Chạy khối dưới **một lần khi bắt đầu đợt mở rộng**. Trong hộp chọn thư mục, chọn đúng thư mục `goc_...` đã ghi ở B4, không chọn thư mục con `simulation_output`.
2. Lệnh kiểm tra lại kết quả gốc trước khi tạo `practice_runs/mo_rong_...`. Thư mục gốc được giữ nguyên. Mọi tệp mới của các bài 1–5 sẽ nằm trong bản làm việc mới.

```matlab
project = "E:\Project\Thông tin vô tuyến\TTVT\Matlab";
cd(project)
chosen = uigetdir(fullfile(project,"practice_runs"),'Chon thu muc goc_... da luu tai B4');
assert(~isequal(chosen,0),"Chua chon ban goc")
base = string(chosen);
src = fullfile(base,"simulation_output");
assert(isfile(fullfile(base,"kiem_tra_goc.mat")))
T0 = readtable(fullfile(src,"stm32_usb_results.csv"));
assert(isequal(T0.Sample,(0:7999)'))
assert(sqrt(mean((T0.STM32_Output-T0.MATLAB_Output).^2))<1e-4)
S = load(fullfile(src,"simulation_results.mat"));
assert(S.fs==8000 && S.fc==1000 && numel(S.b)==51)
assert(abs(S.voltsPerSignalUnit-0.777941577874)<1e-10)
assert(isequal(double(S.adcCode(:)),double(T0.ADC_Code)))
assert(max(abs(S.y(:)-T0.MATLAB_Output))<1e-10)
work = fullfile(project,"practice_runs","mo_rong_"+string(datetime("now","Format","yyyyMMdd_HHmmss")));
assert(~isfolder(work))
mkdir(work)
[ok,msg] = copyfile(src,fullfile(work,"simulation_output"));
assert(ok,"%s",msg)
for file = ["compare_filters.m","fir_extension_run.m","test_doppler_impact.m","test_bpsk_ber_stm32.m"]
    [ok,msg] = copyfile(fullfile(project,file),fullfile(work,file));
    assert(ok,"%s",msg)
end
save(fullfile(work,"nguon_du_lieu.mat"),"base")
cd(work)
pwd
which grpdelay
which compare_filters
which fir_extension_run
which test_doppler_impact
which test_bpsk_ber_stm32
```

3. Ghi lại đường dẫn `mo_rong_...` do `pwd` in ra. Bốn hàm phải trỏ vào đây. Khi tiếp tục vào hôm khác, dùng **Current Folder** để mở lại đúng thư mục này rồi chạy `pwd` kiểm tra. Không tạo lại thư mục mới ở giữa các bài. Tất cả đường dẫn MATLAB tương đối bên dưới được tính từ thư mục này. Các liên kết tới code và hình trong tài liệu dẫn tới bản mẫu ở dự án chính.
4. Khi tạo script Monte Carlo, lưu trong thư mục `mo_rong_...` cùng bốn hàm. Thư mục `simulation_output/extensions` sẽ xuất hiện sau khi chạy bài đầu tiên. Khi cần mở kết quả **của lần chạy mới**, dùng `winopen(fullfile(pwd,"simulation_output","extensions"))`.

### M0.3. Kiểm tra lại bo trước lượt HIL đầu tiên

Có thể làm bài 1 và các bước mô phỏng khi chưa cắm bo. Khi muốn chạy HIL, nối dây theo A2, kiểm tra lại COM theo A3 rồi thực hiện A5. Nếu Flash vẫn giữ chương trình chuẩn ở B5, không cần nạp lại. Nếu bo đã chạy firmware khác, làm A4 và A5. PowerShell vẫn dùng đường dẫn gốc ở A3, còn MATLAB ở `mo_rong_...`.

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

1. Mở [compare_filters.m](../TTVT/Matlab/compare_filters.m). Không thay hệ số trong firmware. Chạy các lệnh dưới đây.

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

Trong MATLAB chọn **New Script**, dán riêng khối sau, lưu với tên `practice_monte_carlo.m` trong `mo_rong_...` rồi nhấn Run. Có thể dán thẳng vào Command Window. Code nằm trong tài liệu này, không cần tải thêm file. N = 100 nghĩa là 100 lượt mỗi nhóm. Nếu muốn chạy thử ngắn hãy đặt N = 5 rồi trả về 100 trước khi lấy số báo cáo.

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
save(fullfile(out,"inputs.mat"),"R","codes","bands","N","S")
for name = labels
    rows = R.Group==name & R.Clipped==0;
    gain = R.Gain_dB(rows);
    assert(~isempty(gain))
    disp(name)
    disp([nnz(rows) min(gain) mean(gain) max(gain) std(gain) mean(R.Loss_dB(rows))])
end
```

Các cột in sau mỗi tên nhóm lần lượt là số lượt không clipping, min/trung bình/max/độ lệch chuẩn của mức tăng SNR và tổn hao hữu ích trung bình, các mức tính bằng dB. Tổn hao dương nghĩa là mất công suất. Không suy ra tín hiệu được giữ tốt chỉ từ SNR. Kiểm tra riêng các lượt bị cắt đỉnh.

```matlab
assert(height(R)==3*N && isequal(size(codes),[8000 3*N]))
disp(R(R.Clipped>0,:))
figure
subplot(2,1,1); boxchart(categorical(R.Group),R.Gain_dB); ylabel("SNR gain (dB)")
subplot(2,1,2); boxchart(categorical(R.Group),R.Loss_dB); ylabel("Signal loss (dB)")
exportgraphics(gcf,fullfile(out,"monte_carlo.png"))
```

### 2.3. Phát lại 15 lượt trên chip chuẩn

Chạy M0.3 nếu vừa mở MATLAB. Khối dưới chọn 5 lượt không clipping mỗi nhóm theo thứ tự tăng SNR, từ thấp nhất qua các vị trí gần 25%, 50%, 75% đến cao nhất. Mỗi cột của codes chứa đúng một bản ghi 8.000 mẫu. Không sinh nhiễu mới khi đối chiếu. Kết quả chọn có chủ đích này không đại diện cho tỷ lệ đạt của toàn bộ 300 lượt.

```matlab
out = fullfile("simulation_output","extensions","monte_carlo");
load(fullfile(out,"inputs.mat"),"R","codes","S")
pick = [];
for name = ["A","B","C"]
    ids = find(R.Group==name & R.Clipped==0);
    assert(numel(ids)>=5)
    [~,ord] = sort(R.Gain_dB(ids));
    pick = [pick; ids(ord(round(linspace(1,numel(ids),5))'))];
end
H = R(pick,:);
H.Column = pick;
H.RMSE = nan(height(H),1);
H.MaxAbs = nan(height(H),1);
for k = 1:height(H)
    [ref,z] = fir_extension_run(codes(:,pick(k)),S.b,port);
    assert(numel(z)==8000 && all(isfinite(z)))
    H.RMSE(k) = sqrt(mean((z-ref).^2));
    H.MaxAbs(k) = max(abs(z-ref));
    writetable(H,fullfile(out,"hil.csv"))
    fprintf("HIL %d/%d, seed %d, RMSE %.8g\n",k,height(H),H.Seed(k),H.RMSE(k))
end
assert(height(H)==15 && all(isfinite(H.RMSE)) && all(H.RMSE<1e-4))
```

Mỗi lần gọi hàm tự mở COM và bắt đầu sequence 0. Không reset chip bằng tay giữa các gói. Nếu bị gián đoạn, xem các dòng NaN trong `hil.csv` để biết lượt nào chưa đo, sửa lỗi COM rồi chạy lại khối 2.3. Lưu cả `inputs.mat`, `sim.csv`, `hil.csv` và hình trong `simulation_output/extensions/monte_carlo`.

**Mốc kiểm tra mô phỏng MATLAB R2025a** với đoạn mã ở trên, N = 100, không có mẫu bị cắt đỉnh. Đây là kết quả chạy trên PC, chưa phải kết quả STM32.

| Nhóm | Số lượt | Tăng SNR trung bình (dB) | Tổn hao hữu ích trung bình (dB) |
|---|---:|---:|---:|
| A | 100 | 17,7844 | 0,0005 |
| B | 100 | 15,2449 | 2,3619 |
| C | 100 | 0,9070 | ≈ 0 |

Nhóm B cho thấy SNR vẫn tăng dù bộ lọc đã làm giảm cả tín hiệu hữu ích. Nhóm C cho thấy nhiễu cùng dải rất khó tách chỉ bằng thông thấp.

<a id="mr3"></a>

## Mở rộng 3 · Tác động của dịch tần Doppler

1. Giữ bản UART chuẩn. Mở [test_doppler_impact.m](../TTVT/Matlab/test_doppler_impact.m). Chạy **không đối số** để mô phỏng trước. Hàm tái sử dụng chuỗi nhiễu trắng của bài gốc, giữ thang ADC và kiểm tra mã tại fd = 0.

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

**Trình tự bắt buộc để không lẫn hai giao thức:** tạo bản sao → build hai bản → nạp hard và đo → nạp soft và đo → so sánh → nạp lại chuẩn và kiểm tra. Giữ MATLAB tại `mo_rong_...`. PowerShell sẽ tự chuyển sang thư mục build tạm. Chỉ các lệnh có `& $cli` mới nạp chip.

**Phạm vi đo.** Bắt đầu sau khi dựng tiêu đề trả lời và kết thúc ngay sau vòng xử lý count mẫu. Số chu kỳ bao gồm giải mã ADC, FIR, nhân 10.000, làm tròn và xếp byte kết quả. Không tính chờ UART, gửi phản hồi, reset lịch sử hay dựng header. Đặt tên phép đo là “xử lý một khối 64 mẫu”. Muốn đo riêng FIR, tách sẵn 64 mã ra mảng đầu vào, chỉ đặt bộ đếm quanh vòng gọi `FIR_ProcessSample` và lưu kết quả vào mảng được dùng để đóng gói sau đó.

#### Bước 1. Tạo bản sao ASCII

Mở **PowerShell tại gốc dự án**, giữ nguyên cửa sổ này cho cả ba khối lệnh. Trong MATLAB, gõ `pwd` rồi sao chép đường dẫn tuyệt đối của thư mục `mo_rong_...` để nhập khi PowerShell hỏi. Mỗi lần chạy bước 1 tạo thư mục tạm riêng. Không sửa CubeMX, firmware UART gốc hay các hệ số gốc.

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
Copy-Item 'KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c' $work
$matlabDir = (Read-Host 'Dan duong dan mo_rong_... tu pwd MATLAB, khong kem dau nhay').Trim()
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

Chạy `Select-String -Path main_uart.c -Pattern 'CYCCNT|FIR_MAX_RESPONSE_SIZE \+ 4U|delta >>'`. Phải thấy các vị trí bật, đọc đầu/cuối và ghi kết quả. Nếu file nguồn đã thay đổi làm phép thay chuỗi không khớp, dừng để đối chiếu [main_uart.c](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c) trước khi build.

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

**Thao tác này xóa sector 0 và 1 rồi ghi Flash.** Chỉ dùng trên đúng Black Pill của dự án khi đã lưu chương trình cần giữ. Đảm bảo có [BIN chuẩn để khôi phục](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/TTVT_UART.bin). Đóng mọi kết nối COM. Giữ BOOT0, nhấn rồi thả NRST, thả BOOT0. Điền cổng thật và chọn đúng một bản mỗi lượt.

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

1. Đóng mọi chương trình giữ COM. Trong PowerShell ở thư mục tạm chạy `Set-Location -LiteralPath $root`, rồi chạy lại khối **A3** để xác nhận đường dẫn BIN chuẩn và COM. Bước này dùng lại file gốc, không dùng `bench_soft.bin`.
2. Vào bootloader và chạy **A4**, sau đó thực hiện **A5**. Phải verify thành công. Nếu dừng buổi thực hành ngay sau bài 4, vẫn nên khôi phục ở bước này.
3. Trong MATLAB, giữ thư mục `mo_rong_...` và cổng `port` của M0.3. Chạy khối kiểm tra bên dưới. Lần này không có đối số thứ tư `true`.

```matlab
[y,z] = fir_extension_run(S.adcCode,S.b,port);
assert(numel(z)==8000 && all(isfinite(z)))
restoreRMSE = sqrt(mean((y-z).^2))
assert(restoreRMSE<1e-4)
```

Nếu sai header từ gói thứ hai, kiểm tra đã nạp đúng `TTVT_UART.bin`. Không tiếp tục bài 5 khi chưa phục hồi được giao thức 263 byte.

<a id="mr5"></a>

## Mở rộng 5 · BPSK và tỷ lệ lỗi bit BER

1. Mở [test_bpsk_ber_stm32.m](../TTVT/Matlab/test_bpsk_ber_stm32.m). Chạy mô phỏng trước. Script tạo 1.000 bit × 8 mẫu, ánh xạ ±0,16, thêm tone 2.000 Hz và nhiễu Gaussian rồi lượng tử hóa. Tại bit MATLAB thứ k, lấy mẫu `i = (k-1)*8 + 5` trước lọc và `i+25` sau lọc. Chỉ chấm bit 5–996 để tránh quá độ đầu và thiếu mẫu cuối.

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
assert(isfile("nguon_du_lieu.mat"),"Mo lai thu muc mo_rong_... o M0.2")
dest = fullfile(fileparts(pwd),"hoan_tat_"+string(datetime("now","Format","yyyyMMdd_HHmmss")));
assert(~isfolder(dest))
[ok,msg] = copyfile(pwd,dest);
assert(ok,"%s",msg)
disp(fullfile(pwd,dest))
```

Ghi kèm tên COM, ngày, phiên bản MATLAB, clock, firmware từng phần và các bài chưa chạy. Bản `hoan_tat_...` nằm cạnh `goc_...` và `mo_rong_...`, gồm cả script Monte Carlo nếu bạn đã lưu nó vào thư mục làm việc. Không điền NaN thành 0.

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
| Máy báo không có biến port hoặc S | Mở lại thư mục `mo_rong_...` đã tạo ở M0.2 rồi chạy M0.3 với firmware chuẩn |
| Thấy NaN ở cột chip | Hàm vừa chạy không có đối số COM hoặc bảng HIL chưa chạy đủ |
| Chỉ có máy tính, chưa cắm bo | Ở Phần I chỉ có thể làm B1–B2 trên PC. Sau khi đã có bản gốc đạt, có thể làm riêng phần mô phỏng 1, 2, 3, 5 ở Phần II |

