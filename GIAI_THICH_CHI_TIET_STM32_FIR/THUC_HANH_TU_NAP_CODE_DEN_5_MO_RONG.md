# Thực hành STM32 FIR · Hoàn thành phiên bản cũ trước, mở rộng sau

**Lần đầu chỉ làm [Phần I](#goc).** Bạn sẽ nạp chương trình UART chuẩn, chạy hai script MATLAB gốc, kiểm tra 8.000 mẫu, lưu kết quả rồi tháo bo. Đến cuối B5 là hoàn thành toàn bộ bài cũ. Khi muốn phát triển tiếp, mở [Phần II](#moi) trong một buổi riêng.

**Thiết bị** · Black Pill STM32F411CEU6, ESP32 DevKit dùng IC CP2102, cáp Micro-USB có dây dữ liệu, 5 dây nối, máy Windows có MATLAB R2025a và Signal Processing Toolbox. Dùng ADC mô phỏng 12-bit, không cần lắp mạch analog. Tất cả lệnh bên dưới dành cho dự án tại `E:\Project\Thông tin vô tuyến`.

**Cách đọc.** Phần I dùng giao diện STM32CubeProgrammer để nạp và MATLAB Editor để chạy. Các khối `matlab` dùng trong Command Window của MATLAB. Chỉ cần khối `powershell` nếu chọn cách nạp bằng lệnh. Chạy từng khối theo thứ tự, không dán tất cả một lần. Nếu lệnh `assert` báo lỗi, kiểm tra ngay bước vừa chạy. Các số minh họa là mốc đối chiếu, khi viết báo cáo dùng số đo mới của chính lượt chạy.

<a id="goc"></a>

## PHẦN I · Thực hành trọn vẹn phiên bản cũ

Phiên bản cũ ở đây là bộ FIR Hamming 51 tap đã chạy thành công trên Black Pill với CP2102. Tên script còn chữ USB vì PC kết nối USB tới CP2102. Phía STM32 nhận và trả dữ liệu bằng USART1.

| Bước | Việc làm | Dấu hiệu hoàn thành |
|---|---|---|
| [A1–A3](#a) | Kiểm tra tệp, nối 5 dây, xác định COM | PC nhận đúng CP2102 |
| A4–A5 | Nạp BIN chuẩn, chuyển sang chế độ chạy | Verify thành công, PC13 nháy hai lần |
| [B1–B2](#b) | Chạy mô phỏng MATLAB gốc | Có 5 hình, hệ số FIR và MAT |
| [B2.1](#matlabplots) | Đọc lại MAT, phân tích riêng trên MATLAB | 7 hình đối chiếu được với B3.1 và bảng chỉ số |
| B3 | Gửi mẫu xuống STM32 và đọc kết quả | 8.000 mẫu, không lỗi khung và RMSE dưới 10⁻⁴ |
| [B3.1](#phantich) | Phân tích lại dữ liệu đã lưu, không cần bo | 7 hình 07–13 và bảng chỉ số |
| [B4–B5](#luugoc) | Đọc hình, lưu riêng kết quả, đóng COM và tháo bo | Có bản ghi hoàn chỉnh để nộp hoặc so sánh về sau |

<a id="a"></a>

## A. Đấu nối và nạp chương trình chuẩn

### A1. Mở đúng thư mục và chọn cách thực hành

Trong File Explorer, dán `E:\Project\Thông tin vô tuyến\TTVT\Matlab` vào thanh địa chỉ. Đây cũng là **Current Folder** cho toàn bộ phần B.

| Bạn muốn làm gì? | Bắt đầu từ đâu? |
|---|---|
| Xem tín hiệu, phổ và hệ số khi chỉ có máy tính hoặc đang cắm USB-C trực tiếp | Làm B1–B2.1 ngay. Có thể để bo rút khỏi máy. |
| Chạy 8.000 mẫu trên bo đã có firmware UART chuẩn | Làm A2–A3, bỏ qua A4, làm A5 rồi B1–B5. |
| Nạp lại firmware chuẩn, sau đó chạy cả bài | Làm lần lượt A2–A5 bằng giao diện rồi B1–B5. |

**Nếu đang cắm USB-C trực tiếp vào Black Pill**, rút cáp đó trước khi đấu A2. Firmware này giao tiếp qua PA9/PA10. Nếu Windows nhận USB DFU khi vào bootloader thì đó là chế độ nạp. MATLAB ở B3 vẫn cần cổng COM của CP2102. Không chọn COM1 chỉ vì đây là cổng duy nhất hiện ra.

**Về STM32CubeIDE.** Có thể dùng IDE để xem mã C hoặc debug với ST-LINK và cấu hình đúng cho bản UART. Project `stm32/stm32cubemx/TTVT` trong kho là bản USB CDC. Bấm Build/Run ở project đó có thể nạp nhầm chương trình. Với BIN đã có, dùng CubeProgrammer ở A4 để giữ đúng bản UART. Hai script MATLAB hiện tại chỉ mô phỏng và trao đổi dữ liệu, không nạp Flash.

| Tệp | Dùng lúc nào? |
|---|---|
| [TTVT_UART.bin](../TTVT/Matlab/TTVT_UART.bin) | File máy đã biên dịch. Nạp trực tiếp vào Flash của STM32 |
| [TTVT_UART.elf](../TTVT/Matlab/TTVT_UART.elf) | Tệp phục vụ phân tích và debug. Khi đã chọn BIN ở A4, không nạp thêm ELF |
| [main_uart.c](../KET_QUA_THUC_NGHIEM_MOI/firmware_uart_hse/main_uart.c) | Mã nguồn để đọc hiểu, không cần sửa hay biên dịch lại khi dùng BIN có sẵn |
| [Thongtinvotuyen.m](../TTVT/Matlab/Thongtinvotuyen.m) | Tạo hệ số, tín hiệu và đáp án MATLAB |
| [run_stm32_fir_usb.m](../TTVT/Matlab/run_stm32_fir_usb.m) | Gửi bộ mẫu gốc qua cổng COM và lưu CSV |
| [analyze_matlab_results.m](../TTVT/Matlab/analyze_matlab_results.m) | Phân tích riêng mô phỏng B2 từ tệp MAT, không cần bo |
| [analyze_stm32_results.m](../TTVT/Matlab/analyze_stm32_results.m) | Phân tích bản ghi sau B3 và xuất hình 07–13 |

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
3. Trong MATLAB, có thể gõ `serialportlist("available")` để kiểm tra cổng đang rảnh. Nếu chưa nhận CP210x, có thể làm đến B2.1. Để nạp tiếp, đóng Serial Monitor và mọi ứng dụng giữ COM. Nếu MATLAB đã chạy B3, gõ `clear cleanupSerial serial`.
4. Nếu cần nạp, mở [STM32CubeProgrammer.exe](../stm32/instalcubeprog/bin/STM32CubeProgrammer.exe) bằng File Explorer. Đường dẫn đầy đủ là `E:\Project\Thông tin vô tuyến\stm32\instalcubeprog\bin\STM32CubeProgrammer.exe`. Nếu dùng PowerShell, bỏ qua bước mở ứng dụng và xem phương án cuối A4.

### A4. Nạp bằng giao diện STM32CubeProgrammer

**Ghi Flash sẽ thay chương trình trên bo.** Chỉ ghi khi đã xác định đúng bo và đã lưu chương trình cần giữ. Nếu chưa muốn ghi, có thể dừng sau bước 3 và chọn **Disconnect**.

1. Trong danh sách giao tiếp ở góc trên bên phải, chọn **UART**. Chọn **Port** đúng tên CP210x vừa tìm ở A3. Đặt **Baudrate 115200**, **Parity Even**, **Data bits 8**, **Stop bits 1**, **Flow control None** nếu có. Đây là cấu hình bootloader. Giữ nguyên cấu hình trong script MATLAB khi chạy ứng dụng.
2. Trên Black Pill, giữ **BOOT0**, nhấn rồi thả **NRST**, đợi khoảng một giây rồi thả **BOOT0**. Không reset thêm ở bước này.
3. Bấm **Connect**. Kiểm tra phần thông tin chip nhận đúng dòng STM32F411 và dung lượng Flash phù hợp với bo. Nếu kết nối thất bại, kiểm tra COM có bị chiếm, EN–GND, PA9/PA10 rồi lặp lại bước 2. Không ghi khi chưa nhận đúng chip.
4. Chọn **Erasing & Programming** ở thanh bên trái. Bấm **Browse** ở mục **File path** rồi chọn `E:\Project\Thông tin vô tuyến\TTVT\Matlab\TTVT_UART.bin` (5.548 byte).
5. Đặt **Start address** bằng `0x08000000`. Bật **Verify after programming**. Để trống **Skip flash memory erase before programming** và **Run after programming**. Không bấm **Full chip erase**. Sẽ reset thủ công ở A5.
6. Nhấn **Start Programming** một lần. Chờ log xác nhận cả ghi và kiểm tra dữ liệu thành công. Nếu verify lỗi, dừng tại đây và kiểm tra tệp, cáp và địa chỉ. Khi thành công, nhấn **Disconnect**, đóng CubeProgrammer rồi sang **A5**.

Tham khảo hướng dẫn ST về [cấu hình UART](https://www.st.com/resource/en/user_manual/dm00403500.pdf#page=29) và [ghi, kiểm tra Flash](https://www.st.com/resource/en/user_manual/dm00403500.pdf#page=37).

#### Phương án PowerShell thay cho giao diện A3–A4

**Bỏ qua toàn bộ mục này nếu đã nạp bằng giao diện.** Nếu chọn dòng lệnh, đóng CubeProgrammer, thay COM4 bằng cổng ở A3 rồi chạy khối chuẩn bị dưới đây.

```powershell
$root = 'E:\Project\Thông tin vô tuyến'
Set-Location -LiteralPath $root
$port = 'COM4'
$cli = Join-Path $root 'stm32/instalcubeprog/bin/STM32_Programmer_CLI.exe'
$standard = Join-Path $root 'TTVT/Matlab/TTVT_UART.bin'
Get-Item -LiteralPath $cli,$standard -ErrorAction Stop | Select-Object FullName,Length
[System.IO.Ports.SerialPort]::GetPortNames()
```

Kiểm tra đúng đường dẫn và kích thước BIN. Vào bootloader theo bước 2 của A4. Khối tiếp theo xóa sector 0 và 1, nạp rồi kiểm tra Flash. Chỉ chạy trên bo được phép ghi đè.

```powershell
if (!(Test-Path -LiteralPath $cli) -or !(Test-Path -LiteralPath $standard)) {
    throw 'Kiem tra lai buoc A3'
}
& $cli -c "port=$port" br=115200 -e 0 1 -w $standard 0x08000000 -v -s 0x08000000
if ($LASTEXITCODE -ne 0) { throw 'Nap hoac verify that bai' }
```

Khi log báo ghi và verify thành công, sang A5. Nếu thấy `Activating device: KO`, kiểm tra COM và thao tác vào bootloader ở bước 2.

### A5. Chuyển về chạy ứng dụng

Để BOOT0 thấp, bấm thả NRST một lần. PC13 nháy hai lần khi chương trình chuẩn khởi động. Đợi khoảng một giây. Nếu dùng CubeProgrammer GUI, Disconnect rồi đóng ứng dụng. Từ đây MATLAB cần quyền sử dụng cổng COM. Không giữ BOOT0 khi chạy bình thường.

<a id="b"></a>

## B. Chạy bài gốc và chốt mốc đối chiếu

### B1. Kiểm tra MATLAB, đường dẫn và kết quả cũ

Mở MATLAB R2025a. Dán `E:\Project\Thông tin vô tuyến\TTVT\Matlab` vào thanh **Current Folder** rồi nhấn Enter. Kiểm tra thấy bốn tệp `.m`, BIN, ELF và `simulation_output`. Lưu công việc đang làm vì hai script gốc có lệnh `clear`, trong đó script thiết kế còn đóng hình đang mở. Trong Command Window chạy:

```matlab
cd('E:\Project\Thông tin vô tuyến\TTVT\Matlab')
pwd
ver
which fir1
which Thongtinvotuyen
which run_stm32_fir_usb
which analyze_matlab_results
which analyze_stm32_results
serialportlist("available")
```

Nếu thiếu `fir1`, kiểm tra Signal Processing Toolbox. Bốn lệnh `which` cho tệp MATLAB phải trỏ tới đúng thư mục `TTVT/Matlab`. Nếu có nhiều bản trùng tên, dùng `which Thongtinvotuyen -all` để kiểm tra.

Hai tệp đang dùng nằm trực tiếp trong `simulation_output`. B2 tạo [simulation_results.mat](../TTVT/Matlab/simulation_output/simulation_results.mat) và B3 tạo [stm32_usb_results.csv](../TTVT/Matlab/simulation_output/stm32_usb_results.csv). Giữ hai tệp của cùng một lượt để phân tích. [ket_qua_goc](../TTVT/Matlab/simulation_output/ket_qua_goc) chứa 6 PNG, 2 CSV và 1 header của B2–B3, [analysis_matlab](../TTVT/Matlab/simulation_output/analysis_matlab) chứa hình B2.1 và [analysis_stm32](../TTVT/Matlab/simulation_output/analysis_stm32) chứa hình B3.1. Giữ nguyên tên thư mục để các hàm tìm đúng dữ liệu.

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

Trong Current Folder, nháy đúp **Thongtinvotuyen.m** rồi bấm **Run** (F5) trong Editor. Hoặc gõ lệnh dưới đây trong Command Window. Chỉ cần chạy một lần.

```matlab
Thongtinvotuyen
```

Xem 5 hình và bảng in trong Command Window. Tìm `simulation_results.mat` ngay trong `simulation_output`. Mở [ket_qua_goc](../TTVT/Matlab/simulation_output/ket_qua_goc) để tìm `fir_coefficients.h`, `fir_coefficients.csv`, `simulation_metrics.csv` và các hình 01–05. Kiểm tra bằng lệnh sau.

```matlab
S = load("simulation_output/simulation_results.mat");
assert(S.fs==8000 && S.fc==1000 && S.filterOrder==50 && numel(S.b)==51)
assert(numel(S.adcCode)==8000 && all(S.adcCode(:)>=0 & S.adcCode(:)<=4095))
assert(abs(S.voltsPerSignalUnit-0.777941577874)<1e-10)
disp(readtable("simulation_output/ket_qua_goc/simulation_metrics.csv"))
```

Mốc gốc là trễ 25 mẫu, gợn 0,314 dB, suy hao tại 2.000 Hz khoảng 60,95 dB và SNR từ 4,54 lên 20,54 dB. Nếu khác nhiều, kiểm tra `rng(7,"twister")` và tham số gốc. Việc MATLAB tạo lại header không tự thay đổi firmware đã nạp. Trong hướng dẫn này giữ nguyên bộ hệ số của bo.

<a id="matlabplots"></a>

### B2.1. Phân tích riêng phía MATLAB để đối chiếu với STM32

1. Sau B2, mở [analyze_matlab_results.m](../TTVT/Matlab/analyze_matlab_results.m) và nhấn **F5**. Nếu đã có `simulation_output/simulation_results.mat` của lần đo muốn phân tích, chạy thẳng B2.1 để giữ nguyên đầu vào. Bước này không cần cổng COM hay CSV của STM32.
2. Mở `simulation_output/analysis_matlab` để xem 7 PNG và `metrics.csv`. Lần chạy sau cập nhật các tệp cùng tên ở đây. Năm hình gốc do B2 tạo nằm trong `simulation_output/ket_qua_goc`.
3. Khi đã có kết quả B3.1, đặt hình MATLAB cạnh **khung trên** của hình STM32 tương ứng. Khung dưới của B3.1 cho biết hai phương pháp lệch nhau thế nào. Màu xanh dương là MATLAB, cam là STM32 khi biểu diễn đầu ra, xanh lá là tín hiệu sạch và xám là đầu vào ADC.

| MATLAB | STM32 | Cách đọc |
|---|---|---|
| 01 · Dạng sóng | 07 | Xem lần lượt tín hiệu sạch, tín hiệu có nhiễu và đầu ra đã bù trễ 25 mẫu trong 40 ms đầu. |
| 02 · Đáp ứng tần số | 12 | Đọc độ lợi tại 250, 600, 1.000 và 2.000 Hz ở khung dB. Độ lợi −60,95 dB tương ứng mức suy hao 60,95 dB. |
| 03 · Phổ FFT | 08 | Đối chiếu phổ đầu vào và đầu ra ở cùng thang −160 đến 5 dB, FFT một phía trên 8.000 mẫu. |
| 04 · Hệ số FIR | 13 | Kiểm tra tính đối xứng quanh k = 25. Hình 04 dùng hệ số thiết kế, hình 13 dùng hệ số ước lượng từ bản ghi. |
| 05 · SNR | 09 | Đọc SNR trước và sau lọc. Cả hai phía bỏ 51 mẫu đầu, dùng thành phần sạch đã lọc làm chuẩn đầu ra. |
| 05a · Sai lệch từng mẫu | 10 | Trừ tín hiệu sạch gốc khỏi đầu ra đã bù trễ. Giữ 7.950 mẫu có đủ lịch sử lọc và căn chỉnh được. |
| 05b · Histogram | 11 | Xem độ rộng và độ lệch quanh 0 của cùng 7.950 sai lệch, chia thành 50 khoảng. |

**Hai loại sai số.** `RMSvsClean` trong bảng B2.1 đo độ lệch giữa đầu ra và tín hiệu sạch, gồm cả nhiễu còn lại và biến dạng do lọc. Ngưỡng 0,0001 ở B3 chỉ áp dụng cho RMSE giữa STM32 và MATLAB trên đủ 8.000 mẫu. Muốn đối chiếu cùng một lần đo, kiểm tra B3.1 đã xác nhận MAT khớp CSV và chạy lại cả hai hàm phân tích sau khi thay dữ liệu.

### B3. Gửi dữ liệu xuống bo thật

1. Đợi bo chạy ứng dụng và bảo đảm A5 đã xong.
2. Nháy đúp **run_stm32_fir_usb.m** trong Current Folder, bấm **Run** (F5) rồi nhìn vào **Command Window**. Khi xuất hiện `Nhap cong COM cua STM32`, gõ riêng `COM4` hoặc tên thực tế **không có dấu nháy**, nhấn Enter.
3. Theo dõi tiến độ tới `Da xu ly 8000/8000 mau.` và dòng `Sai so RMS so voi MATLAB`. PC gửi 125 yêu cầu FIR1, mỗi yêu cầu 64 mẫu, chờ đủ OUT1 rồi mới gửi tiếp. LED đảo trạng thái theo gói.
4. Sau khi B3 báo đủ 8.000 mẫu, dán cả khối sau vào **Command Window** rồi nhấn Enter. Khối này đọc CSV vừa lưu, kiểm tra sai số rồi **vẽ lại hình 06** trong cửa sổ riêng. Nếu đã đóng hình hoặc thấy Figure trắng, chỉ cần chạy lại khối này tại `TTVT/Matlab`. Không cần kết nối bo. Nếu B3 báo lỗi, kiểm tra thời điểm của CSV vì có thể đó là dữ liệu cũ.

```matlab
clear cleanupSerial serial
csv06 = fullfile(pwd,"simulation_output","stm32_usb_results.csv");
info06 = dir(csv06);
assert(~isempty(info06),"Khong tim thay CSV. Kiem tra Current Folder va B3.")
fprintf("Thoi diem luu CSV: %s\n",info06.date)
T0 = readtable(csv06);
assert(height(T0)==8000 && isequal(T0.Sample,(0:7999)'))
e = T0.STM32_Output - T0.MATLAB_Output;
rmse0 = sqrt(mean(e.^2));
[peak0,idx0] = max(abs(e));
fprintf("RMSE = %.9g | MaxAbs = %.9g | n = %d\n",rmse0,peak0,idx0-1)
assert(all(isfinite(e)) && rmse0<1e-4)
disp(T0([1 65 101],:))
t06 = T0.Sample * (1000/8000);
show06 = t06 <= 40;
fig06 = figure("Name","06 - MATLAB va STM32","Color","w","Position",[100 100 1050 560]);
ax06 = axes("Parent",fig06);
plot(ax06,t06(show06),T0.Input_xAdc(show06),"Color",[0.65 0.65 0.65])
hold(ax06,"on")
plot(ax06,t06(show06),T0.STM32_Output(show06),"b","LineWidth",1.7)
plot(ax06,t06(show06),T0.MATLAB_Output(show06),"k--","LineWidth",1)
grid(ax06,"on")
xlabel(ax06,"Thoi gian (ms)")
ylabel(ax06,"Bien do")
title(ax06,"Doi chieu FIR: MATLAB va STM32")
legend(ax06,"Dau vao ADC","STM32 FIR","MATLAB filter","Location","best")
drawnow
png06 = fullfile(pwd,"simulation_output","ket_qua_goc","06_doi_chieu_MATLAB_STM32.png");
exportgraphics(ax06,png06,"Resolution",180,"BackgroundColor","white")
disp(png06)
```

Bạn sẽ thấy ba đường trong 40 ms đầu. Đường đen nét đứt gần như trùng đường xanh. Nếu muốn xem hình đã lưu, gõ `winopen(png06)`. Việc in `0.0000` ở định dạng ngắn trước đây có thể che mất sai số nhỏ, nên khối này dùng `fprintf`.

Mục tiêu là đủ 8.000/8.000 mẫu, không có lỗi header/sequence/count và RMSE dưới 0,0001. [Bản ghi tham chiếu](../KET_QUA_THUC_NGHIEM_MOI/stm32_usb_results.csv) đạt khoảng 0,0000288029. Ba mẫu n = 0, 64, 100 có đầu ra tương ứng 0,0001, 0,4971 và 0,2834. So sánh hai đầu ra cùng chỉ số. Chỉ bù trễ 25 mẫu khi đối chiếu với tín hiệu sạch.

<a id="phantich"></a>

### B3.1. Vẽ lại kết quả STM32 từ bản ghi đã lưu

1. Nếu vừa đo xong, chạy hết khối cuối B3 để lưu **hình 06** trước khi mở thêm hình. Nếu đã có cặp `simulation_results.mat` và `stm32_usb_results.csv` trong `simulation_output`, có thể làm riêng B3.1 bất cứ lúc nào. Không cần mở COM, nạp firmware hay chạy lại B2.
2. Trong `TTVT/Matlab`, mở [analyze_stm32_results.m](../TTVT/Matlab/analyze_stm32_results.m), nhấn **Run** hoặc **F5**. Cũng có thể gõ `analyze_stm32_results` trong Command Window. Hàm chạy độc lập và giữ các biến B3 để dùng ở B4.
3. Kiểm tra thời điểm lưu CSV in trên màn hình. Nếu CSV cũ hơn MAT, hàm cảnh báo và chỉ tiếp tục khi mã ADC, tín hiệu đầu vào và đầu ra MATLAB khớp. Dữ liệu khớp vẫn có thể là bản ghi của lần đo trước. Muốn lấy số đo mới, chạy B3 rồi B3.1. Nếu hai tệp lệch nhau, khôi phục đúng cặp cùng lần chạy hoặc làm lại B3.
4. Mở `simulation_output/analysis_stm32`. Mỗi lần chạy sẽ thay 7 PNG và `metrics.csv` trong thư mục này. Hình 01–06 và hai tệp đầu vào được giữ nguyên.

**Đọc từ trên xuống trong cùng một Figure.** Khung trên phân tích đầu ra STM32 (cam) trước khi xem kết quả mô phỏng. Khung dưới đưa MATLAB vào đối chiếu. Hai đường gần trùng nhau là bình thường. Muốn thấy độ lệch nhỏ, xem khung dưới của hình 10.

| Hình | Trên · Riêng STM32 | Dưới · Đối chiếu với MATLAB |
|---|---|---|
| 07 · Dạng sóng | Đầu vào ADC, tín hiệu sạch và đầu ra STM32 trong 40 ms đầu | Hai đầu ra cùng bù trễ 25 mẫu để khớp trục thời gian phía trên |
| 08 · Phổ FFT | So phổ trước và sau lọc tại 250, 600 và 2.000 Hz | Phổ hai đầu ra tính cùng cách với hình 03, dùng FFT một phía trên 8.000 mẫu, không nhân cửa sổ Hann |
| 09 · SNR | SNR đầu vào và sau khi qua STM32 | SNR hai đầu ra và độ chênh tính bằng dB |
| 10 · Sai số | Đầu ra STM32 đã bù trễ trừ tín hiệu sạch | STM32 trừ MATLAB cùng chỉ số, khoanh tròn sai số tuyệt đối lớn nhất |
| 11 · Histogram | Phân bố sai lệch với tín hiệu sạch | Phân bố sai số giữa hai cách tính FIR |
| 12 · Đáp ứng tần số | Độ lợi của mô hình FIR ước lượng từ bản ghi | So với đáp ứng biên độ thiết kế ở hình 02 |
| 13 · Hệ số | 51 hệ số ước lượng từ đầu vào và đầu ra của bo | So từng hệ số với hình 04 và ghi độ lệch lớn nhất |

**Cách hiểu số liệu**

- Hình 09 dùng cùng quy ước với B2, bỏ 51 mẫu đầu và dùng tín hiệu sạch đi qua FIR lý tưởng của mô hình làm chuẩn đầu ra. Không cần lấy đầu ra MATLAB có nhiễu để tính SNR của STM32.
- Hình 10–11 phía trên giữ 7.950 mẫu sau khi loại phần quá độ và bù trễ. Sai lệch này gồm cả nhiễu còn lại và biến dạng tín hiệu. Phía dưới so đủ 8.000 mẫu, không dịch trễ. Hai khung có thang sai số khác nhau.
- Hình 12–13 **ước lượng** bằng bình phương tối thiểu, giả sử FIR có 51 hệ số. Hàm dùng dữ liệu vào và ra trong 6.000 mẫu đầu, bỏ 50 mẫu chưa đủ lịch sử và giữ 2.000 mẫu cuối để kiểm tra dự đoán. Xem RMSE dự đoán trong Command Window. Đây là mô hình suy ra từ bản ghi, không phải hệ số đọc từ Flash hay phép đo bằng xung thử. Làm tròn đầu ra có thể ảnh hưởng rõ ở các điểm suy hao sâu.

Trong `metrics.csv`, kiểm tra `Samples = 8000` và `PassRMSE = 1` khi RMSE dưới 0,0001. `CSVModified` là ngày sửa tệp CSV. Nếu chỉ phân tích ngoại tuyến, có thể dừng tại đây. B4 cần các biến được tạo khi thực hiện B3.

<a id="luugoc"></a>

### B4. Đọc sáu hình gốc và lưu kết quả phiên bản cũ

1. Mở các hình theo thứ tự bên dưới. Ghi lại số liệu từ lần chạy của bạn. Nếu hình 06 trắng, chạy lại toàn bộ khối ở B3 bước 4.
2. Đối chiếu tín hiệu sạch với tín hiệu sau lọc đã bù trễ ở hình 01. Ở hình 06, so hai đầu ra FIR cùng chỉ số. Zoom vào đoạn đầu để thấy thời gian khởi động. Xem thêm [giải thích từng hình](02_Ban_chat_FIR.md) và [truy vết từng mẫu](05_Truy_vet_mau_thuc_nghiem.md).

| Hình | Câu hỏi cần trả lời khi trình bày |
|---|---|
| 01 · Miền thời gian | Sau khi bù 25 mẫu, dạng sóng có bám sát tín hiệu sạch hơn không? |
| 02 · Đáp ứng tần số | Bộ lọc giữ 250 và 600 Hz, giảm 2.000 Hz bao nhiêu? |
| 03 · Phổ | Đỉnh nhiễu 2.000 Hz trong bản ghi thay đổi thế nào? |
| 04 · Hệ số | Có 51 hệ số đối xứng quanh k = 25 không? |
| 05 · SNR | SNR trước và sau lọc là bao nhiêu? |
| 06 · Thực nghiệm | Đường STM32 có trùng sát đường MATLAB và RMSE có đạt không? |

3. Chạy khối dưới tại `TTVT/Matlab` sau khi B3 hoàn tất. MATLAB tạo thư mục `practice_runs/goc_yyyyMMdd_HHmmss`. Bản lưu giữ nguyên cấu trúc của 11 tệp. MAT và CSV thực nghiệm nằm ngay trong `simulation_output`, còn 9 tệp phụ ở `simulation_output/ket_qua_goc`. Hai script gốc, hai hàm phân tích và thông tin lần chạy được lưu ở cấp trên. Để lưu cả hình 07–13, chạy B3.1 ngay sau B3 và làm bước 6 bên dưới. Nếu máy đã có các kết quả thí nghiệm khác từ trước, chúng không được sao chép vào bản gốc này.

```matlab
src = fullfile(pwd,"simulation_output","ket_qua_goc");
base = fullfile(pwd,"practice_runs","goc_"+string(datetime("now","Format","yyyyMMdd_HHmmss")));
assert(~isfolder(base))
target = fullfile(base,"simulation_output","ket_qua_goc");
mkdir(target)
names = ["01_tin_hieu_thoi_gian.png","02_dap_ung_tan_so.png", ...
    "03_pho_tin_hieu.png","04_he_so_FIR.png","05_so_sanh_SNR.png", ...
    "06_doi_chieu_MATLAB_STM32.png","fir_coefficients.csv", ...
    "simulation_metrics.csv","fir_coefficients.h"];
for file = ["simulation_results.mat","stm32_usb_results.csv"]
    [ok,msg] = copyfile(fullfile(fileparts(src),file),fullfile(fileparts(target),file));
    assert(ok,"%s",msg)
end
assert(all(isfile(fullfile(src,names))))
for file = names
    [ok,msg] = copyfile(fullfile(src,file),fullfile(target,file));
    assert(ok,"%s",msg)
end
assert(all(isfile(fullfile(target,names))))
copyfile("Thongtinvotuyen.m",base)
copyfile("run_stm32_fir_usb.m",base)
copyfile("analyze_matlab_results.m",base)
copyfile("analyze_stm32_results.m",base)
save(fullfile(base,"kiem_tra_goc.mat"),"rmse0","peak0","idx0","portName")
disp(base)
```

4. Mở đường dẫn vừa in trong File Explorer. Ghi lại tên thư mục `goc_...`. Nếu muốn nộp riêng phiên bản cũ, dùng chính bản lưu này. Vị trí lỗi lớn nhất lưu trong `idx0` theo chỉ số MATLAB, trừ 1 để ra số mẫu n.

5. Nếu đã chạy B2.1 cho đúng lượt này, sao lưu bộ hình MATLAB. Bỏ qua nếu chưa chạy.

```matlab
[ok,msg] = copyfile(fullfile(fileparts(src),"analysis_matlab"),fullfile(fileparts(target),"analysis_matlab"));
assert(ok,"%s",msg)
```

6. Nếu vừa chạy B3.1 cho lượt này, sao lưu riêng 7 hình và bảng chỉ số trong `simulation_output/analysis_stm32` của bản lưu. Bỏ qua nếu chưa chạy B3.1 để tránh lấy nhầm hình của lượt trước.

```matlab
[ok,msg] = copyfile(fullfile(fileparts(src),"analysis_stm32"),fullfile(fileparts(target),"analysis_stm32"));
assert(ok,"%s",msg)
```

### B5. Kiểm tra lần cuối và kết thúc buổi thực hành cũ

- [ ] Bo chạy `TTVT_UART.bin`, MATLAB nhận 125/125 gói, không báo sai header, sequence hoặc count.
- [ ] Đã xác nhận 8.000 dòng với Sample từ 0 đến 7.999, RMSE dưới 0,0001.
- [ ] Đã lưu 11 tệp kết quả, hai script gốc và `kiem_tra_goc.mat` vào đúng thư mục có ngày giờ.
- [ ] Đã chạy `clear cleanupSerial serial` trong MATLAB, đóng phần mềm giữ COM và rút Micro-USB khỏi DevKit trước khi tháo dây. Firmware vẫn nằm trong Flash.

> **Dừng tại đây nếu bạn đang thực hành phiên bản cũ.** Bài gốc đã hoàn thành. Không cần chạy bất kỳ lệnh nào ở Phần II để có kết quả của phiên bản này.

---

<a id="moi"></a>

## PHẦN II · Bổ sung và thực hành 5 hướng mở rộng sau khi đã có kết quả gốc

> **Đã có [thư mục mở rộng chuẩn bị sẵn](../THUC_HANH_MO_RONG/README.md).** Sau B5, hãy mở hướng dẫn đó để dùng ngay. Các bước bên dưới dành cho trường hợp muốn tạo thêm một bản làm việc riêng.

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
| [compare_filters.m](../THUC_HANH_MO_RONG/Matlab/compare_filters.m) | So sánh các thiết kế trên PC |
| [fir_extension_run.m](../THUC_HANH_MO_RONG/Matlab/fir_extension_run.m) | Hàm dùng chung để xử lý dữ liệu và truyền nhận, không bấm Run riêng |
| [test_doppler_impact.m](../THUC_HANH_MO_RONG/Matlab/test_doppler_impact.m) | Tạo và kiểm tra 11 mức dịch tần |
| [test_bpsk_ber_stm32.m](../THUC_HANH_MO_RONG/Matlab/test_bpsk_ber_stm32.m) | Thử BPSK và đếm lỗi bit |

### M0.2. Mở buổi mới và tạo bản làm việc riêng

1. Mở MATLAB. Chạy khối dưới **một lần khi bắt đầu đợt mở rộng**. Trong hộp chọn thư mục, chọn đúng thư mục `goc_...` đã ghi ở B4, không chọn thư mục con `simulation_output`.
2. Lệnh kiểm tra lại kết quả gốc trước khi tạo `THUC_HANH_MO_RONG/mo_rong_...`. Thư mục gốc được giữ nguyên. Mọi tệp mới của các bài 1–5 sẽ nằm trong bản làm việc mới.

```matlab
project = "E:\Project\Thông tin vô tuyến\TTVT\Matlab";
cd(project)
chosen = uigetdir(fullfile(project,"practice_runs"),'Chon thu muc goc_... da luu tai B4');
assert(~isequal(chosen,0),"Chua chon ban goc")
base = string(chosen);
src = fullfile(base,"simulation_output");
aux = src;
if isfolder(fullfile(src,"ket_qua_goc"))
    aux = fullfile(src,"ket_qua_goc");
    if ~isfile(fullfile(src,"simulation_results.mat")) && ~isfile(fullfile(src,"stm32_usb_results.csv"))
        src = aux;  % Ban luu cu co ca 11 tep trong ket_qua_goc
    end
end
assert(isfile(fullfile(base,"kiem_tra_goc.mat")))
T0 = readtable(fullfile(src,"stm32_usb_results.csv"));
assert(isequal(T0.Sample,(0:7999)'))
assert(sqrt(mean((T0.STM32_Output-T0.MATLAB_Output).^2))<1e-4)
S = load(fullfile(src,"simulation_results.mat"));
assert(S.fs==8000 && S.fc==1000 && numel(S.b)==51)
assert(abs(S.voltsPerSignalUnit-0.777941577874)<1e-10)
assert(isequal(double(S.adcCode(:)),double(T0.ADC_Code)))
assert(max(abs(S.y(:)-T0.MATLAB_Output))<1e-10)
work = fullfile(fileparts(fileparts(project)),"THUC_HANH_MO_RONG","mo_rong_"+string(datetime("now","Format","yyyyMMdd_HHmmss")));
assert(~isfolder(work))
mkdir(work)
destData = fullfile(work,"simulation_output");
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
for file = ["compare_filters.m","fir_extension_run.m","test_doppler_impact.m","test_bpsk_ber_stm32.m"]
    [ok,msg] = copyfile(fullfile(fileparts(fileparts(project)),"THUC_HANH_MO_RONG","Matlab",file),fullfile(work,file));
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

Có thể làm bài 1 và các bước mô phỏng khi chưa cắm bo. Khi muốn chạy HIL, nối dây theo A2, kiểm tra lại COM theo A3 rồi thực hiện A5. Nếu Flash vẫn giữ chương trình chuẩn ở B5, không cần nạp lại. Nếu bo đã chạy firmware khác, làm A4 và A5. Khi quay lại MATLAB, giữ thư mục `mo_rong_...`.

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

1. Mở [compare_filters.m](../THUC_HANH_MO_RONG/Matlab/compare_filters.m). Không thay hệ số trong firmware. Chạy các lệnh dưới đây.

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

1. Giữ bản UART chuẩn. Mở [test_doppler_impact.m](../THUC_HANH_MO_RONG/Matlab/test_doppler_impact.m). Chạy **không đối số** để mô phỏng trước. Hàm tái sử dụng chuỗi nhiễu trắng của bài gốc, giữ thang ADC và kiểm tra mã tại fd = 0.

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

1. Đóng mọi chương trình giữ COM. Trong PowerShell ở thư mục tạm chạy `Set-Location -LiteralPath $root`, rồi chạy khối chuẩn bị trong **Phương án PowerShell ở cuối A4** để xác nhận đường dẫn BIN chuẩn và COM. Bước này dùng lại file gốc, không dùng `bench_soft.bin`.
2. Vào bootloader theo bước 2 của A4 và chạy khối PowerShell thứ hai ở cuối A4, sau đó thực hiện **A5**. Phải verify thành công. Nếu dừng buổi thực hành ngay sau bài 4, vẫn nên khôi phục ở bước này.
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

1. Mở [test_bpsk_ber_stm32.m](../THUC_HANH_MO_RONG/Matlab/test_bpsk_ber_stm32.m). Chạy mô phỏng trước. Script tạo 1.000 bit × 8 mẫu, ánh xạ ±0,16, thêm tone 2.000 Hz và nhiễu Gaussian rồi lượng tử hóa. Tại bit MATLAB thứ k, lấy mẫu `i = (k-1)*8 + 5` trước lọc và `i+25` sau lọc. Chỉ chấm bit 5–996 để tránh quá độ đầu và thiếu mẫu cuối.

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
disp(dest)
```

Ghi kèm tên COM, ngày, phiên bản MATLAB, clock, firmware từng phần và các bài chưa chạy. Bản `hoan_tat_...` nằm cạnh `mo_rong_...`, gồm cả script Monte Carlo nếu bạn đã lưu nó vào thư mục làm việc. Không điền NaN thành 0.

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
| Chỉ có máy tính, chưa cắm bo | Ở Phần I có thể làm B1–B2.1 trên PC và B3.1 nếu đã có bản ghi tương ứng. Sau khi đã có bản gốc đạt, có thể làm riêng phần mô phỏng 1, 2, 3, 5 ở Phần II |

