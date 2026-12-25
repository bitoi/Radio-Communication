function measure_dwt(abi)
% Hai firmware DWT dùng chung giao thức, không gửi mã nhận dạng ABI.
root = fileparts(fileparts(mfilename('fullpath')));
S = load(fullfile(root,"simulation_output","simulation_results.mat"), ...
    "fs","fc","adcCode","b","voltsPerSignalUnit");
assert(S.fs==8000 && S.fc==1000 && numel(S.b)==51 && numel(S.adcCode)==8000 ...
    && abs(S.voltsPerSignalUnit-0.777941577874)<1e-10,"Kiểm tra lại dữ liệu FIR chuẩn.")
ports = serialportlist("available");
assert(~isempty(ports),"Không có COM trống. Kiểm tra CP2102 và đóng CubeProgrammer.")
[idx,ok] = listdlg('ListString',cellstr(ports),'SelectionMode','single', ...
    'Name','STM32 DWT','ListSize',[350 110], ...
    'PromptString',{'Chọn COM của CP2102 sau khi nạp đúng firmware', ...
    char("bench_"+abi+".bin  |  115200 baud"),'Nếu chưa chắc, chọn Cancel.'});
if ~ok, return; end
port = ports(idx);
fprintf("Đo %s qua %s, chờ 125 khối...\n",abi,port)
try
    [y,z,C] = fir_extension_run(S.adcCode,S.b,port,true,S.voltsPerSignalUnit);
catch err
    fprintf(2,"Kiểm tra COM, bench_%s.bin (267 byte) và reset bo khi thả BOOT0.\n",abi)
    rethrow(err)
end
assert(numel(C)==125 && all(isfinite(C) & C>0 & C==fix(C)), ...
    "Thiếu số đo hoặc DWT chưa chạy. Giữ nguyên CSV cũ.")
assert(numel(z)==8000 && all(isfinite(z)),"Phản hồi thiếu mẫu.")
rmse = sqrt(mean((z(:)-y(:)).^2));
assert(rmse<1e-4,"RMSE %.8g vượt ngưỡng. Giữ nguyên CSV cũ.",rmse)
P = table((0:124)',C,C/64,C/64/96,100*C/(64*12000), ...
    repmat(rmse,125,1),repmat(port,125,1), ...
    'VariableNames',["Sequence","Cycles","CyclesPerSample","usPerSample", ...
    "Load_pct","RunRMSE","Port"]);
folder = fullfile(root,"simulation_output","extensions","bench");
if ~isfolder(folder), mkdir(folder); end
file = "bench_"+abi+".csv";
backup_dwt(folder,file)
writetable(P,fullfile(folder,file))
fprintf("Đã nhận 8000 mẫu | RMSE %.8g | Trung vị %.3f µs/mẫu | Tải đỉnh %.3f %%\n", ...
    rmse,median(P.usPerSample),max(P.Load_pct))
disp(fullfile(folder,file))
disp("Đo đủ hai bản rồi chạy analyze_dwt_results để cập nhật bảng và hình.")
end
