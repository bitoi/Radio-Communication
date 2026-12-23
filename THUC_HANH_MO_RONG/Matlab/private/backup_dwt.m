function backup_dwt(folder,names)
% Chỉ sao lưu những tệp sắp được thay thế.
existing = names(isfile(fullfile(folder,names)));
if isempty(existing), return; end
dest = fullfile(folder,"history",string(datetime("now","Format","yyyyMMdd_HHmmss_SSS")));
assert(~isfolder(dest),"Thư mục dự phòng đã tồn tại.")
mkdir(dest)
for name = existing
    [ok,msg] = copyfile(fullfile(folder,name),fullfile(dest,name));
    assert(ok,"%s",msg)
end
disp("Đã sao lưu kết quả cũ tại " + dest)
end
