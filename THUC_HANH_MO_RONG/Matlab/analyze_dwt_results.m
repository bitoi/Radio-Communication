function analyze_dwt_results()
% Nhấn F5 để đọc hai CSV đã đo. Không cần kết nối bo.
folder = fullfile(fileparts(mfilename('fullpath')),"simulation_output","extensions","bench");
abi = ["hard";"soft"];
cycles = zeros(125,2);
rmse = nan(2,1);
for k = 1:2
    file = fullfile(folder,"bench_"+abi(k)+".csv");
    assert(isfile(file),"Thiếu %s. Chạy measure_dwt_%s trước.",file,abi(k))
    info = dir(file);
    fprintf("%s | %s\n",info.name,info.date)
    P = readtable(file);
    assert(isequal(P.Sequence,(0:124)') && all(isfinite(P.Cycles) & P.Cycles>0 ...
        & P.Cycles==fix(P.Cycles)), "Kiểm tra thứ tự và chu kỳ của %s",info.name)
    cycles(:,k) = P.Cycles;
    if ismember("RunRMSE",string(P.Properties.VariableNames))
        rmse(k) = P.RunRMSE(1);
        assert(all(P.RunRMSE==rmse(k)) && rmse(k)>=0 && rmse(k)<1e-4, ...
            "RMSE không hợp lệ trong %s",info.name)
    end
end
if any(isnan(rmse))
    disp("CSV cũ chưa lưu RMSE. NaN nghĩa là chưa có số liệu RMSE trong tệp.")
end
med = median(cycles,1)';
peak = max(cycles,[],1)';
speedup = med(2)/med(1);
if speedup<=1
    warning("Hard không nhanh hơn soft theo trung vị. Kiểm tra firmware và ngày đo.")
end
summary = table(abi,med,peak,med/64/96,100*peak/768000,rmse, ...
    'VariableNames',["ABI","MedianCyclesBlock","MaxCyclesBlock","Median_us","PeakLoad_pct","RunRMSE"]);
disp(summary)
fprintf("Tỷ số trung vị soft / hard = %.4f\n",speedup)
if any(peak>=768000), warning("Có khối dùng hết hoặc vượt ngân sách 8 ms."), end

colors = [0.03 0.29 0.58; 0.85 0.29 0.06];
f = figure("Color","w","Name","DWT · STM32F411","NumberTitle","off", ...
    "Position",[90 75 1120 710],"DefaultAxesFontName","Arial","DefaultAxesFontSize",11);
tl = tiledlayout(f,2,2,"TileSpacing","compact","Padding","compact");
title(tl,sprintf("FIR 51 hệ số   |   96 MHz   |   Trung vị soft / hard = %.3f lần",speedup))
nexttile(tl)
plot(0:124,cycles(:,1),"Color",colors(1,:),"LineWidth",1.6); hold on
plot(0:124,cycles(:,2),"Color",colors(2,:),"LineWidth",1.6)
grid on; xlim([0 124]); ylim([0 max(peak)*1.15])
xlabel("Chỉ số khối"); ylabel("Chu kỳ CPU")
title("Thời gian xử lý theo khối 64 mẫu")
legend("Hard-float","Soft-float","Location","east")
drawBars(tl,med/64,colors,"Trung vị số chu kỳ mỗi mẫu","Chu kỳ / mẫu")
drawBars(tl,summary.Median_us,colors,"Thời gian trung vị mỗi mẫu","µs / mẫu")
drawBars(tl,summary.PeakLoad_pct,colors,"Tải đỉnh so với ngân sách 8 ms","% ngân sách khối")
drawnow
tmp = [tempname '.png'];
cleanup = onCleanup(@() removeTemp(tmp));
exportgraphics(f,tmp,"Resolution",180,"BackgroundColor","white")
backup_dwt(folder,["summary.csv","benchmark_dwt.png"])
writetable(summary,fullfile(folder,"summary.csv"))
movefile(tmp,fullfile(folder,"benchmark_dwt.png"),"f")
disp("Kết quả DWT tại " + folder)
disp("Sau khi đo, nạp lại TTVT_UART.bin và kiểm tra giao thức chuẩn.")
end

function drawBars(tl,values,colors,heading,unit)
nexttile(tl)
h = bar(values,0.48,"FaceColor","flat");
h.CData = colors;
xticks(1:2); xticklabels(["Hard-float","Soft-float"])
ylim([0 1.22*max(values)]); grid on
text((1:2)',values,compose("%.3f",values),"HorizontalAlignment","center", ...
    "VerticalAlignment","bottom","FontWeight","bold")
title(heading); ylabel(unit)
end

function removeTemp(file)
if isfile(file), delete(file); end
end
