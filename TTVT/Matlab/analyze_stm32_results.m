function analyze_stm32_results()
% B3.1. Phân tích ngoại tuyến bản ghi B3, không mở COM hay thay đổi workspace.
root = fullfile(fileparts(mfilename('fullpath')), "simulation_output");
matFile = fullfile(root,"simulation_results.mat");
csvFile = fullfile(root,"stm32_usb_results.csv");
assert(isfile(matFile) && isfile(csvFile), "Thiếu MAT hoặc CSV. Kiểm tra B2 và B3.")
S = load(matFile);
T = readtable(csvFile);
assert(all(ismember(["Sample","ADC_Code","Input_xAdc","MATLAB_Output","STM32_Output"], ...
    string(T.Properties.VariableNames))), "CSV không đúng định dạng của B3.")
N = 8000;
fs = S.fs;
b = S.b(:);
x = S.xAdc(:);
d = S.desired(:);
y = S.y(:);
z = T.STM32_Output;
assert(fs==8000 && numel(b)==51 && numel(d)==N && isequal(T.Sample,(0:N-1)') ...
    && all(isfinite([d;b;z])), "Cần đủ 8.000 mẫu hợp lệ theo thứ tự và FIR 51 tap.")
assert(isequal(double(S.adcCode(:)),double(T.ADC_Code)) && ...
    max(abs(x-T.Input_xAdc))<1e-10 && max(abs(y-T.MATLAB_Output))<1e-10, ...
    "Dữ liệu B2 và B3 không khớp. Chạy lại B3 hoặc khôi phục đúng cặp MAT và CSV.")
matInfo = dir(matFile);
csvInfo = dir(csvFile);
if csvInfo.datenum < matInfo.datenum
    warning("CSV có trước MAT. Dữ liệu khớp nhưng đây là bản ghi STM32 cũ.")
end
fprintf("Bản ghi STM32: %s (%s)\n",csvFile,csvInfo.date)

% Dùng đúng miền đánh giá và tín hiệu sạch đã lọc như B2.
v = (numel(b)+1):N;
clean = filter(b,1,d);
snrDb = @(ref,obs) 10*log10(sum(ref(v).^2)/sum((obs(v)-ref(v)).^2));
snrs = [snrDb(d,x),snrDb(clean,y),snrDb(clean,z)];
assert(max(abs(snrs(1:2)-[S.snrInDb S.snrOutDb]))<1e-8,"Kiểm tra lại SNR của B2.")
e = z-y;
rmse = sqrt(mean(e.^2));
[peak,k] = max(abs(e));
out = fullfile(root,"analysis_stm32");
if ~isfolder(out), mkdir(out); end
blue = [0.03 0.29 0.58];
orange = [0.85 0.29 0.06];
gray = [0.58 0.64 0.70];
green = [0.02 0.46 0.35];

% 07. Cùng mốc thời gian với hình 01. Không dịch riêng một đầu ra.
delay = (numel(b)-1)/2;
i = 1:round(0.04*fs)+1;
t = (i-1)*1000/fs;
f = newPlot("07 · Dạng sóng");
nexttile
plot(t,x(i),"Color",gray); hold on
plot(t,d(i),"--","Color",green,"LineWidth",1.3)
plot(t,z(i+delay),"Color",orange,"LineWidth",1.5)
legend("Đầu vào ADC","Tín hiệu sạch","STM32","Location","eastoutside")
title("STM32  |  Trước và sau lọc, đã bù trễ 25 mẫu")
ylabel("Biên độ"); grid on
nexttile
compareLines(t,z(i+delay),y(i+delay),orange,blue)
title("Đối chiếu  |  Hai đầu ra sau khi cùng bù trễ 3,125 ms")
xlabel("Thời gian (ms)"); ylabel("Biên độ")
linkaxes(findall(f,"Type","axes"),"xy")
savePlot(f,out,"07_tin_hieu.png")

% 08. Cùng FFT một phía trên toàn bản ghi như B2.
A = abs(fft([x y z]))/N;
A = A(1:N/2+1,:);
A(2:end-1,:) = 2*A(2:end-1,:);
freq = (0:N/2)'*fs/N;
db = 20*log10(max(A,1e-8));
f = newPlot("08 · Phổ biên độ");
nexttile
plot(freq,db(:,1),"Color",gray); hold on
plot(freq,db(:,3),"Color",orange)
legend("Đầu vào ADC","STM32","Location","eastoutside")
title("STM32  |  Phổ trước và sau lọc")
nexttile
compareLines(freq,db(:,3),db(:,2),orange,blue)
title("Đối chiếu  |  Phổ hai đầu ra trên cùng 8.000 mẫu")
xlabel("Tần số (Hz)")
for ax = reshape(findall(f,"Type","axes"),1,[])
    xline(ax,S.fc,":","1 kHz","HandleVisibility","off")
    xline(ax,2000,":","2 kHz","HandleVisibility","off")
    xlim(ax,[0 fs/2]); ylim(ax,[-160 5]); grid(ax,"on")
    ylabel(ax,"Biên độ (dB re 1)")
end
savePlot(f,out,"08_pho_fft.png")

f = newPlot("09 · Tỷ số tín hiệu trên nhiễu");
nexttile
snrBars(snrs([1 3]),[gray;orange],["Đầu vào ADC","Sau lọc STM32"],snrs)
title(sprintf("STM32  |  SNR thay đổi %+.3f dB sau lọc",snrs(3)-snrs(1)))
nexttile
snrBars(snrs([3 2]),[orange;blue],["STM32","MATLAB"],snrs)
title(sprintf("Đối chiếu  |  SNR đầu ra chênh %+.6f dB (STM32 − MATLAB)",snrs(3)-snrs(2)))
savePlot(f,out,"09_snr.png")

% Phân biệt sai lệch so với tín hiệu sạch và sai số triển khai.
% Chỉ giữ các mẫu có đủ lịch sử lọc và có thể bù trễ.
j = (delay+1):(N-delay);
residual = z(j+delay)-d(j);
f = newPlot("10 · Sai số từng mẫu");
nexttile
plot(j-1,residual,".","Color",orange)
title(sprintf("STM32  |  Sai lệch so với tín hiệu sạch sau bù trễ · RMS = %.5f",sqrt(mean(residual.^2))))
ylabel("STM32 đã bù trễ − sạch"); grid on; xlim([0 N-1])
xlabel("Chỉ số mẫu tín hiệu sạch")
nexttile
plot(T.Sample,e,".","Color",blue); hold on
plot(k-1,e(k),"o","Color",orange,"LineWidth",2,"MarkerSize",9)
yline(0,":"); grid on; xlim([0 N-1])
xlabel("Chỉ số mẫu đầu ra"); ylabel("STM32 − MATLAB")
title(sprintf("Đối chiếu  |  RMSE = %.6g · Sai số lớn nhất %.6g tại n = %d",rmse,peak,k-1))
savePlot(f,out,"10_sai_so.png")

f = newPlot("11 · Phân bố sai số");
nexttile
errorHistogram(residual,orange,"STM32 đã bù trễ − tín hiệu sạch")
title(sprintf("STM32  |  Phân bố sai lệch với tín hiệu sạch · %d mẫu",numel(residual)))
nexttile
errorHistogram(e,blue,"STM32 − MATLAB")
title(sprintf("Đối chiếu  |  Sai số trên %d mẫu · Trung bình = %.6g",N,mean(e)))
savePlot(f,out,"11_histogram.png")

% Ước lượng FIR nhân quả từ CSV. Không dùng giá trị b hay y để khớp mô hình.
% Lấy 6.000 mẫu đầu để khớp, giữ 2.000 mẫu cuối để kiểm tra.
L = 51;
u = T.Input_xAdc;
X = toeplitz(u,[u(1) zeros(1,L-1)]);
train = L:6000;
test = 6001:N;
assert(rank(X(train,:))==L,"Đầu vào không đủ thông tin để ước lượng 51 hệ số.")
hEst = X(train,:) \ z(train);
fitError = sqrt(mean((X(test,:)*hEst-z(test)).^2));
fprintf("RMSE dự đoán STM32 trên 2.000 mẫu cuối: %.6g\n",fitError)
[Hest,hz] = freqz(hEst,1,8192,fs);
Href = freqz(b,1,8192);
mag = @(H) 20*log10(max(abs(H),1e-5));
f = newPlot("12 · Đáp ứng biên độ");
nexttile
plot(hz,mag(Hest),"Color",orange,"LineWidth",1.3)
title("STM32  |  Đáp ứng biên độ ước lượng từ dữ liệu vào và ra")
nexttile
compareLines(hz,mag(Hest),mag(Href),orange,blue)
title("Đối chiếu  |  FIR ước lượng và bộ lọc thiết kế")
xlabel("Tần số (Hz)")
for ax = reshape(findall(f,"Type","axes"),1,[])
    xline(ax,S.fc,":","1 kHz","HandleVisibility","off")
    xlim(ax,[0 fs/2]); ylim(ax,[-100 5]); grid(ax,"on")
    ylabel(ax,"Độ lợi (dB)")
end
savePlot(f,out,"12_dap_ung_tan_so.png")

f = newPlot("13 · Hệ số FIR");
nexttile
stem(0:L-1,hEst,"filled","Color",orange,"MarkerSize",4)
title("STM32  |  Ước lượng 51 hệ số FIR từ bản ghi")
grid on; ylabel("Hệ số ước lượng"); xlim([-1 L])
nexttile
stem(0:L-1,hEst,"filled","Color",orange,"MarkerSize",5); hold on
plot(0:L-1,b,"o","Color",blue,"MarkerSize",8)
legend("STM32 ước lượng","MATLAB","Location","eastoutside")
title(sprintf("Đối chiếu  |  Độ lệch hệ số lớn nhất = %.3g",max(abs(hEst-b))))
xlabel("Chỉ số k"); ylabel("Hệ số FIR"); grid on; xlim([-1 L])
savePlot(f,out,"13_he_so_fir.png")

summary = table(string(csvInfo.date),N,snrs(1),snrs(2),snrs(3),rmse,peak,k-1,mean(e),rmse<1e-4, ...
    'VariableNames',["CSVModified","Samples","SNRin_dB","SNRmatlab_dB","SNRstm32_dB", ...
    "RMSE","MaxAbs","PeakSample","MeanError","PassRMSE"]);
writetable(summary,fullfile(out,"metrics.csv"))
disp(summary)
fprintf("Đã lưu hình 07–13 và bảng chỉ số tại %s\n",out)
if rmse>=1e-4, warning("RMSE không đạt ngưỡng của B3."), end
end

function f = newPlot(label)
f = figure("Name",label,"NumberTitle","off","Color","w","Position",[90 75 1080 720], ...
    "DefaultAxesFontName","Arial","DefaultAxesFontSize",11,"DefaultAxesBox","off");
tiledlayout(f,2,1,"TileSpacing","compact","Padding","compact");
end

function compareLines(axisValues,stm,ref,orange,blue)
plot(axisValues,stm,"Color",orange,"LineWidth",1.7); hold on
plot(axisValues,ref,"--","Color",blue,"LineWidth",1)
legend("STM32","MATLAB","Location","eastoutside")
grid on
end

function snrBars(values,colors,labels,allValues)
h = bar(values,0.48,"FaceColor","flat");
h.CData = colors;
xticks(1:2); xticklabels(labels)
ylim([min(0,min(allValues))-2 max(0,max(allValues))+4])
text(1:2,values,compose("%.5f dB",values),"HorizontalAlignment","center", ...
    "VerticalAlignment","bottom","FontWeight","bold")
ylabel("SNR (dB)"); grid on
end

function errorHistogram(values,color,label)
histogram(values,50,"FaceColor",color,"EdgeColor","white","FaceAlpha",1)
xline(0,"--","Color",[0.2 0.2 0.2]); grid on
xlabel(label); ylabel("Số mẫu")
end

function savePlot(f,out,name)
exportgraphics(f,fullfile(out,name),"Resolution",160,"BackgroundColor","white")
end
