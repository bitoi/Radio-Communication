%% Send MATLAB ADC samples to STM32 over USB CDC and receive FIR output.
% Run Thongtinvotuyen.m first so simulation_output/simulation_results.mat exists.
% The STM32 must already be programmed with the USB CDC FIR firmware and
% running in normal mode (BOOT0 low).

clear; clc;

scriptDir = fileparts(mfilename("fullpath"));
outputDir = fullfile(scriptDir, "simulation_output");
matPath = fullfile(outputDir, "simulation_results.mat");
if ~isfile(matPath)
    error("Khong tim thay %s. Hay chay Thongtinvotuyen.m truoc.", matPath);
end

S = load(matPath, "fs", "t", "adcCode", "xAdc", "y");
adcCode = uint16(S.adcCode(:));
numSamples = numel(adcCode);

portName = input("Nhap cong COM cua STM32 (vi du COM5): ", "s");
if isempty(portName)
    error("Chua nhap cong COM.");
end

% USB CDC is not a physical UART; baud rate is ignored by the USB link.
serial = serialport(portName, 115200, "Timeout", 20);
cleanupSerial = onCleanup(@() delete(serial));
pause(1.0);
flush(serial);

chunkSize = 64;
numChunks = ceil(numSamples / chunkSize);
filteredScaled = zeros(numSamples, 1, "int32");

fprintf("Gui %d mau ADC sang STM32 qua %s...\n", numSamples, portName);
for chunk = 1:numChunks
    first = (chunk - 1) * chunkSize + 1;
    last = min(first + chunkSize - 1, numSamples);
    count = last - first + 1;
    sequence = uint16(chunk - 1);

    % Frame: 'FIR1' + sequence(uint16 LE) + count(uint8) + ADC codes(uint16 LE).
    sampleBytes = typecast(adcCode(first:last), "uint8");
    frame = [uint8('FIR1'), typecast(sequence, "uint8"), uint8(count), sampleBytes(:).'];
    write(serial, frame, "uint8");

    % Response: 'OUT1' + sequence(uint16 LE) + count(uint8) + FIR values(int32 LE).
    responseHeader = read(serial, 7, "uint8");
    if ~isequal(char(reshape(responseHeader(1:4), 1, [])), 'OUT1')
        error("Header phan hoi sai tai goi %d. Kiem tra firmware va ket noi USB.", chunk);
    end
    responseSequence = typecast(uint8(responseHeader(5:6)), "uint16");
    responseCount = double(responseHeader(7));
    if responseSequence ~= sequence || responseCount ~= count
        error("So goi/so mau phan hoi khong khop tai goi %d.", chunk);
    end

    responseBytes = read(serial, 4 * count, "uint8");
    chunkOutput = typecast(uint8(responseBytes(:)), "int32");
    filteredScaled(first:last) = chunkOutput(:);

    if mod(chunk, 20) == 0 || chunk == numChunks
        fprintf("Da xu ly %d/%d mau.\n", last, numSamples);
    end
end

% STM32 returns signed values scaled by 10000 to avoid ASCII/float framing.
ySTM32 = double(filteredScaled) / 10000;
yMATLAB = double(S.y(:));
time = double(S.t(:));
inputSignal = double(S.xAdc(:));

resultTable = table((0:numSamples-1).', double(adcCode), inputSignal, ...
    ySTM32, yMATLAB, ySTM32-yMATLAB, ...
    'VariableNames', ["Sample", "ADC_Code", "Input_xAdc", ...
    "STM32_Output", "MATLAB_Output", "Difference"]);
csvPath = fullfile(outputDir, "stm32_usb_results.csv");
writetable(resultTable, csvPath);

show = time <= 0.04;
figure("Name", "MATLAB va STM32 qua USB", "Color", "w");
plot(time(show)*1000, inputSignal(show), "Color", [0.65 0.65 0.65]); hold on;
plot(time(show)*1000, yMATLAB(show), "k--", "LineWidth", 1.1);
plot(time(show)*1000, ySTM32(show), "b", "LineWidth", 1.1);
grid on;
xlabel("Thoi gian (ms)");
ylabel("Bien do");
title("Doi chieu FIR: MATLAB va STM32");
legend("Dau vao ADC", "MATLAB filter", "STM32 FIR", "Location", "best");

fprintf("\nDa nhan ket qua tu STM32 va luu vao:\n%s\n", csvPath);
fprintf("Sai so RMS so voi MATLAB: %.8g\n", sqrt(mean((ySTM32-yMATLAB).^2)));