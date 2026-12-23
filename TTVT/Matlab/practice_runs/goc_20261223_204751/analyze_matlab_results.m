function analyze_matlab_results()
% B2.1. Đọc duy nhất bản mô phỏng B2, không tạo lại tín hiệu hay mở COM.
root = fullfile(fileparts(mfilename('fullpath')),"simulation_output");
src = fullfile(root,"simulation_results.mat");
assert(isfile(src),"Chạy Thongtinvotuyen.m ở B2 trước.")
S = load(src,"fs","fc","desired","xAdc","b","y","snrInDb","snrOutDb");
fs = S.fs;
x = S.xAdc(:);
d = S.desired(:);
y = S.y(:);
b = S.b(:);
N = numel(x);
L = numel(b);
delay = (L-1)/2;
assert(fs==8000 && S.fc==1000 && N==8000 && L==51 && numel(y)==N && numel(d)==N ...
    && all(isfinite([x;d;y;b])), "Kiểm tra lại bản ghi B2 và cấu hình FIR.")
assert(max(abs(filter(b,1,x)-y))<1e-10 && max(abs(b-flipud(b)))<1e-10, ...
    "Đầu ra hoặc tính đối xứng của FIR không khớp với B2.")

% Đúng quy ước B2 và B3.1. SNR so với thành phần sạch đã lọc.
v = (L+1):N;
clean = filter(b,1,d);
snrDb = @(ref,obs) 10*log10(sum(ref(v).^2)/sum((obs(v)-ref(v)).^2));
snrs = [snrDb(d,x),snrDb(clean,y)];
assert(max(abs(snrs-[S.snrInDb S.snrOutDb]))<1e-8,"SNR không khớp B2.")
% Sai lệch với tín hiệu sạch gốc chỉ xét phần đủ lịch sử sau khi bù trễ.
j = (delay+1):(N-delay);
residual = y(j+delay)-d(j);
rmsClean = sqrt(mean(residual.^2));
out = fullfile(root,"analysis_matlab");
if ~isfolder(out), mkdir(out); end
blue = [0.03 0.29 0.58];
gray = [0.58 0.64 0.70];
green = [0.02 0.46 0.35];
accent = [0.85 0.29 0.06];

% 01. Đặt cả ba khung trên cùng thang biên độ và thời gian.
i = 1:round(0.04*fs)+1;
t = (i-1)*1000/fs;
f = newPlot("01 · Dạng sóng",3);
nexttile
plot(t,d(i),"Color",green,"LineWidth",1.5)
title("Tín hiệu sạch  |  250 Hz và 600 Hz")
nexttile
plot(t,x(i),"Color",gray,"LineWidth",1.3)
title("Đầu vào ADC  |  Có nhiễu 2 kHz và nhiễu trắng")
nexttile
plot(t,y(i+delay),"Color",blue,"LineWidth",1.7); hold on
plot(t,d(i),"--","Color",green,"LineWidth",1.2)
title("MATLAB  |  Sau lọc, đã bù trễ 25 mẫu (3,125 ms)")
legend("MATLAB","Tín hiệu sạch","Location","eastoutside")
xlabel("Thời gian (ms)")
for ax = reshape(findall(f,"Type","axes"),1,[])
    grid(ax,"on"); ylabel(ax,"Biên độ"); xlim(ax,[0 40]); ylim(ax,[-1.7 1.7])
end
savePlot(f,out,"01_tin_hieu.png")

% 02. Tính trực tiếp độ lợi tại bốn mốc để tránh sai số làm tròn tần số.
[H,hz] = freqz(b,1,8192,fs);
marks = [250 600 S.fc 2000];
gain = 20*log10(abs(freqz(b,1,marks,fs)));
f = newPlot("02 · Đáp ứng tần số",3);
nexttile
plot(hz,abs(H),"Color",blue,"LineWidth",1.3)
title("MATLAB  |  Đáp ứng biên độ FIR Hamming 51 hệ số")
ylabel("|H(f)|")
nexttile
plot(hz,20*log10(max(abs(H),1e-5)),"Color",blue); hold on
plot(marks,gain,"o","MarkerFaceColor",accent,"MarkerEdgeColor","w")
title(strjoin(compose("%d Hz: %+.2f dB",[marks(:) gain(:)]),"     |     "))
ylim([-100 5]); ylabel("Độ lợi (dB)")
nexttile
plot(hz,unwrap(angle(H))*180/pi,"Color",blue)
title("Pha của bộ lọc"); ylabel("Pha (độ)"); xlabel("Tần số (Hz)")
for ax = reshape(findall(f,"Type","axes"),1,[])
    xline(ax,marks,":","Color",accent)
    grid(ax,"on"); xlim(ax,[0 fs/2])
end
savePlot(f,out,"02_dap_ung_tan_so.png")

% 03. Cùng FFT một phía và mốc dB với hình 08, không bù trễ trước FFT.
A = abs(fft([d x y]))/N;
A = A(1:N/2+1,:);
A(2:end-1,:) = 2*A(2:end-1,:);
freq = (0:N/2)'*fs/N;
db = 20*log10(max(A,1e-8));
f = newPlot("03 · Phổ biên độ",3);
colors = [green;gray;blue];
labels = ["Tín hiệu sạch","Đầu vào ADC","MATLAB sau lọc"];
for q = 1:3
    nexttile
    plot(freq,db(:,q),"Color",colors(q,:))
    xline(S.fc,":","1 kHz"); xline(2000,":","2 kHz")
    xlim([0 fs/2]); ylim([-160 5]); grid on
    title(labels(q)); ylabel("Biên độ (dB re 1)")
end
xlabel("Tần số (Hz)")
savePlot(f,out,"03_pho_fft.png")

f = newPlot("04 · Hệ số FIR",2);
nexttile
stem(0:L-1,b,"filled","Color",blue,"MarkerSize",4)
title("MATLAB  |  Đáp ứng xung FIR")
nexttile
bar(0:L-1,b,"FaceColor",blue,"EdgeColor","none")
title(sprintf("Hệ số đối xứng quanh k = %d  |  h[%d] = %.6f",delay,delay,b(delay+1)))
xlabel("Chỉ số k")
for ax = reshape(findall(f,"Type","axes"),1,[])
    xline(ax,delay,"--","k = 25","Color",accent)
    ylabel(ax,"h[k]"); grid(ax,"on"); xlim(ax,[-1 L])
end
savePlot(f,out,"04_he_so_fir.png")

f = newPlot("05 · Tỷ số tín hiệu trên nhiễu",1);
nexttile
h = bar(snrs,0.48,"FaceColor","flat");
h.CData = [gray;blue];
xticks(1:2); xticklabels(["Đầu vào ADC","Sau lọc MATLAB"])
ylim([min(0,min(snrs))-2 max(0,max(snrs))+4])
text(1:2,snrs,compose("%.5f dB",snrs),"HorizontalAlignment","center", ...
    "VerticalAlignment","bottom","FontWeight","bold")
title(sprintf("MATLAB  |  SNR thay đổi %+.3f dB sau lọc",diff(snrs)))
ylabel("SNR (dB)"); grid on
savePlot(f,out,"05_snr.png")

f = newPlot("05a · Sai lệch từng mẫu",1);
nexttile
plot(j-1,residual,".","Color",blue)
title(sprintf("MATLAB  |  Sai lệch so với tín hiệu sạch sau bù trễ · RMS = %.5f",rmsClean))
ylabel("MATLAB đã bù trễ − sạch"); grid on; xlim([0 N-1])
xlabel("Chỉ số mẫu tín hiệu sạch")
savePlot(f,out,"05a_sai_so.png")

f = newPlot("05b · Phân bố sai lệch",1);
nexttile
histogram(residual,50,"FaceColor",blue,"EdgeColor","white","FaceAlpha",1)
xline(0,"--","Color",[0.2 0.2 0.2]); grid on
xlabel("MATLAB đã bù trễ − tín hiệu sạch"); ylabel("Số mẫu")
title(sprintf("MATLAB  |  Phân bố sai lệch với tín hiệu sạch · %d mẫu",numel(residual)))
savePlot(f,out,"05b_histogram.png")

M = table(N,delay,snrs(1),snrs(2),diff(snrs),numel(residual),rmsClean,mean(residual), ...
    gain(1),gain(2),gain(3),gain(4),'VariableNames', ...
    ["Samples","DelaySamples","SNRin_dB","SNRmatlab_dB","SNRgain_dB","ResidualSamples", ...
    "RMSvsClean","MeanResidual","Gain250_dB","Gain600_dB","Gain1000_dB","Gain2000_dB"]);
writetable(M,fullfile(out,"metrics.csv"))
disp(M)
disp(out)
end

function f = newPlot(label,rows)
f = figure("Name",label,"NumberTitle","off","Color","w","Position",[90 75 1080 720], ...
    "DefaultAxesFontName","Arial","DefaultAxesFontSize",11,"DefaultAxesBox","off");
tiledlayout(f,rows,1,"TileSpacing","compact","Padding","compact");
end

function savePlot(f,out,name)
exportgraphics(f,fullfile(out,name),"Resolution",160,"BackgroundColor","white")
end
