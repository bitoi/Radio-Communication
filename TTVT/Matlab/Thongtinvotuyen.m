%% MO PHONG BO LOC FIR THONG THAP CHO STM32F411CEU6
% MATLAB R2025a/R2025b + Signal Processing Toolbox
% Tao tin hieu, thiet ke FIR, ve do thi, tinh chi so va xuat he so C.
% Cac thong so ben duoi la vi du khoi dau, co the thay theo yeu cau thuc te.

clear; close all; clc;
rng(7, "twister");

%% 1. THONG SO MO PHONG
fs = 8000;                       % Tan so lay mau (Hz)
fc = 1000;                       % Tan so cat danh dinh (Hz)
filterOrder = 50;                % Bac 50 -> 51 he so FIR
numTaps = filterOrder + 1;
duration = 1.0;                  % Thoi gian mo phong (s)
interferenceHz = 2000;           % Tan so nhieu hinh sin (Hz)
t = 0:1/fs:duration-1/fs;

%% 2. TAO TIN HIEU HUU ICH VA NHIEU
% Tin hieu huu ich dai dien cho tin hieu bang goc tan so thap.
desired = 0.65*sin(2*pi*250*t) + 0.30*sin(2*pi*600*t);
interference = 0.40*sin(2*pi*interferenceHz*t + pi/7);
whiteNoise = 0.10*randn(size(t));
noiseIdeal = interference + whiteNoise;
xIdeal = desired + noiseIdeal;

%% 3. MO PHONG ADC 12-BIT, NGO VAO 0..3.3 V
% Tin hieu hai cuc duoc dich muc quanh 1.65 V truoc khi luong tu hoa.
adcVref = 3.3;
adcMidVoltage = adcVref/2;
adcMaxCode = 4095;
inputPeakVoltage = 1.20;
voltsPerSignalUnit = inputPeakVoltage/max(abs(xIdeal));
inputVoltage = adcMidVoltage + voltsPerSignalUnit*xIdeal;
inputVoltage = min(max(inputVoltage, 0), adcVref);
adcCode = round(inputVoltage/adcVref*adcMaxCode);
adcCode = min(max(adcCode, 0), adcMaxCode);
quantizedVoltage = adcCode/adcMaxCode*adcVref;
xAdc = (quantizedVoltage-adcMidVoltage)/voltsPerSignalUnit;

%% 4. THIET KE VA LOC FIR
% FIR pha tuyen tinh, cua so Hamming. fir1 can Signal Processing Toolbox.
b = fir1(filterOrder, fc/(fs/2), "low", hamming(numTaps), "scale");
y = filter(b, 1, xAdc);
groupDelaySamples = filterOrder/2;
groupDelayMs = 1000*groupDelaySamples/fs;

% Bu tre chi de chong do thi voi tin hieu goc; dau ra MCU van co tre nay.
yAligned = nan(size(y));
yAligned(1:end-groupDelaySamples) = y(groupDelaySamples+1:end);

%% 5. CHI SO DANH GIA
% Tach thanh phan huu ich/nhieu sau ADC, bo qua qua do khoi dong.
noiseAdc = xAdc-desired;
desiredOut = filter(b, 1, desired);
noiseOut = filter(b, 1, noiseAdc);
valid = (numTaps+1):numel(t);
snrInDb = 10*log10(mean(desired(valid).^2)/mean(noiseAdc(valid).^2));
snrOutDb = 10*log10(mean(desiredOut(valid).^2)/mean(noiseOut(valid).^2));
snrImprovementDb = snrOutDb-snrInDb;
noiseAttenuationDb = 20*log10(sqrt(mean(noiseAdc(valid).^2))/ ...
    sqrt(mean(noiseOut(valid).^2)));

[H, fResponse] = freqz(b, 1, 8192, fs);
magDb = 20*log10(max(abs(H), 1e-12));
passband = fResponse <= 0.8*fc;
stopband = fResponse >= 1.2*fc;
passbandRippleDb = max(magDb(passband))-min(magDb(passband));
worstStopbandAttDb = -max(magDb(stopband));
Hinterference = sum(b .* exp(-1j*2*pi*interferenceHz/fs*(0:filterOrder)));
toneAttenuationDb = -20*log10(max(abs(Hinterference), 1e-12));

fprintf("\n=== KET QUA MO PHONG FIR ===\n");
fprintf("MCU muc tieu                : STM32F411CEU6\n");
fprintf("Tan so lay mau              : %.0f Hz\n", fs);
fprintf("So he so / bac              : %d / %d\n", numTaps, filterOrder);
fprintf("Tan so cat danh dinh        : %.0f Hz\n", fc);
fprintf("Do tre nhom                 : %.3f ms (%g mau)\n", groupDelayMs, groupDelaySamples);
fprintf("Gon passband 0..0.8fc       : %.3f dB p-p\n", passbandRippleDb);
fprintf("Suy hao xau nhat tu 1.2fc   : %.2f dB\n", worstStopbandAttDb);
fprintf("Suy hao tai tone %.0f Hz     : %.2f dB\n", interferenceHz, toneAttenuationDb);
fprintf("SNR truoc / sau loc          : %.2f / %.2f dB\n", snrInDb, snrOutDb);
fprintf("Muc cai thien SNR            : %.2f dB\n\n", snrImprovementDb);

%% 6. VE VA LUU DO THI
scriptDir = fileparts(mfilename("fullpath"));
if isempty(scriptDir)
    scriptDir = pwd;
end
resultsDir = fullfile(scriptDir, "simulation_output");
outDir = fullfile(resultsDir, "ket_qua_goc");
if ~exist(outDir, "dir")
    mkdir(outDir);
end

% Hinh 1: dang song theo thoi gian.
fig1 = figure("Name", "Tin hieu truoc va sau loc", "Color", "w");
show = t <= 0.04;
plot(t(show)*1000, desired(show), "k--", "LineWidth", 1.2); hold on;
plot(t(show)*1000, xAdc(show), "Color", [0.65 0.65 0.65]);
plot(t(show)*1000, yAligned(show), "b", "LineWidth", 1.2);
grid on; xlabel("Thoi gian (ms)"); ylabel("Bien do (don vi tin hieu)");
title("Tin hieu truoc va sau loc FIR (dau ra da bu tre nhom)");
legend("Tin hieu huu ich", "Tin hieu ADC co nhieu", "Sau FIR", "Location", "best");

% Hinh 2: dap ung bien do tuyen tinh, dB va pha.
fig2 = figure("Name", "Dap ung tan so FIR", "Color", "w");
subplot(3,1,1);
plot(fResponse, abs(H), "LineWidth", 1.1); grid on; xlim([0 fs/2]);
ylabel("|H(f)|"); title("Dap ung tan so FIR Hamming"); xline(fc, "r--", "fc");
subplot(3,1,2);
plot(fResponse, magDb, "LineWidth", 1.1); grid on; xlim([0 fs/2]); ylim([-100 5]);
ylabel("Bien do (dB)"); xline(fc, "r--", "fc");
subplot(3,1,3);
plot(fResponse, unwrap(angle(H))*180/pi, "LineWidth", 1.1); grid on; xlim([0 fs/2]);
xlabel("Tan so (Hz)"); ylabel("Pha (do)");

% Hinh 3: pho bien do mot phia truoc/sau loc.
[fIn, spectrumIn] = oneSidedSpectrum(xAdc, fs);
[fOut, spectrumOut] = oneSidedSpectrum(y, fs);
fig3 = figure("Name", "Pho truoc va sau loc", "Color", "w");
plot(fIn, 20*log10(max(spectrumIn, 1e-8)), "Color", [0.55 0.55 0.55]); hold on;
plot(fOut, 20*log10(max(spectrumOut, 1e-8)), "b", "LineWidth", 1.1);
grid on; xlim([0 fs/2]); xlabel("Tan so (Hz)"); ylabel("Bien do (dB re 1 don vi)");
title("Pho tin hieu truoc va sau loc");
legend("Truoc loc", "Sau loc", "Location", "best"); xline(fc, "r--", "fc", "HandleVisibility", "off");

% Hinh 4: dap ung xung va bo he so FIR.
fig4 = figure("Name", "He so FIR", "Color", "w");
subplot(2,1,1);
stem(0:filterOrder, b, "filled"); grid on;
xlabel("Chi so tap k"); ylabel("h[k]"); title("Dap ung xung / he so FIR");
subplot(2,1,2);
bar(0:filterOrder, b); grid on;
xlabel("Chi so tap k"); ylabel("He so"); title("Bo he so se xuat sang C");

% Hinh 5: so sanh SNR.
fig5 = figure("Name", "So sanh SNR", "Color", "w");
bar([snrInDb, snrOutDb]); grid on;
set(gca, "XTickLabel", {"Truoc loc", "Sau loc"});
ylabel("SNR (dB)"); title("So sanh SNR truoc va sau FIR");

exportgraphics(fig1, fullfile(outDir, "01_tin_hieu_thoi_gian.png"), "Resolution", 180);
exportgraphics(fig2, fullfile(outDir, "02_dap_ung_tan_so.png"), "Resolution", 180);
exportgraphics(fig3, fullfile(outDir, "03_pho_tin_hieu.png"), "Resolution", 180);
exportgraphics(fig4, fullfile(outDir, "04_he_so_FIR.png"), "Resolution", 180);
exportgraphics(fig5, fullfile(outDir, "05_so_sanh_SNR.png"), "Resolution", 180);

%% 7. XUAT HE SO VA KET QUA CHO BUOC STM32
tapIndex = (0:filterOrder).';
coeffTable = table(tapIndex, b(:), 'VariableNames', {'Tap', 'Coefficient'});
writetable(coeffTable, fullfile(outDir, "fir_coefficients.csv"));

metrics = table(fs, fc, filterOrder, numTaps, groupDelaySamples, groupDelayMs, ...
    passbandRippleDb, worstStopbandAttDb, toneAttenuationDb, ...
    snrInDb, snrOutDb, snrImprovementDb, noiseAttenuationDb, ...
    'VariableNames', {'Fs_Hz', 'Fc_Hz', 'Order', 'NumTaps', ...
    'GroupDelaySamples', 'GroupDelay_ms', 'PassbandRipple_dB', ...
    'WorstStopbandAttenuation_dB', 'InterferenceToneAttenuation_dB', ...
    'SNRin_dB', 'SNRout_dB', 'SNRImprovement_dB', 'NoiseAttenuation_dB'});
writetable(metrics, fullfile(outDir, "simulation_metrics.csv"));

% Header nay dung voi vong lap C tu viet: y[n] = sum(b[k]*x[n-k]).
headerPath = fullfile(outDir, "fir_coefficients.h");
fid = fopen(headerPath, "w");
if fid < 0
    error("Khong tao duoc file header: %s", headerPath);
end
fprintf(fid, "#ifndef FIR_COEFFICIENTS_H\n#define FIR_COEFFICIENTS_H\n\n");
fprintf(fid, "#define FIR_NUM_TAPS %dU\n", numTaps);
fprintf(fid, "#define FIR_SAMPLE_RATE_HZ %dU\n", fs);
fprintf(fid, "#define FIR_ADC_MAX_CODE %.0fU\n", adcMaxCode);
fprintf(fid, "#define FIR_ADC_VREF_V %.9gf\n", adcVref);
fprintf(fid, "#define FIR_ADC_MID_V %.9gf\n", adcMidVoltage);
fprintf(fid, "#define FIR_VOLTS_PER_SIGNAL_UNIT %.12gf\n\n", voltsPerSignalUnit);
fprintf(fid, "static const float fir_coefficients[FIR_NUM_TAPS] = {\n");
for k = 1:numTaps
    if k < numTaps
        fprintf(fid, "    %.12gf,\n", b(k));
    else
        fprintf(fid, "    %.12gf\n", b(k));
    end
end
fprintf(fid, "};\n\n#endif /* FIR_COEFFICIENTS_H */\n");
fclose(fid);

save(fullfile(resultsDir, "simulation_results.mat"), ...
    "fs", "fc", "filterOrder", "numTaps", "t", "desired", "xIdeal", ...
    "adcVref", "adcMidVoltage", "adcMaxCode", "inputPeakVoltage", ...
    "voltsPerSignalUnit", "xAdc", "adcCode", "inputVoltage", "b", "y", "yAligned", ...
    "fResponse", "H", "snrInDb", "snrOutDb", "metrics");
fprintf("Da luu do thi, chi so va he so vao:\n%s\n", outDir);
fprintf("Header C su dung cong thuc tu viet y[n]=sum(b[k]*x[n-k]).\n");
fprintf("Buoc tiep theo: chay run_stm32_fir_usb.m de gui mau sang STM32 va nhan ket qua FIR.\n");

%% HAM PHU: PHO BIEN DO MOT PHIA
function [f, amplitude] = oneSidedSpectrum(x, sampleRate)
    x = x(:);
    n = numel(x);
    X = fft(x);
    amplitude = abs(X/n);
    if rem(n, 2) == 0
        amplitude = amplitude(1:n/2+1);
        amplitude(2:end-1) = 2*amplitude(2:end-1);
    else
        amplitude = amplitude(1:(n+1)/2);
        amplitude(2:end) = 2*amplitude(2:end);
    end
    f = sampleRate*(0:numel(amplitude)-1)'/n;
end

