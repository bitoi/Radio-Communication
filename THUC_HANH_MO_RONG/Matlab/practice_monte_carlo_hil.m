assert(strcmpi(pwd,fileparts(mfilename("fullpath"))),"Mo dung thu muc THUC_HANH_MO_RONG/Matlab")
assert(exist("port","var")==1,"Chay M0.3 truoc")
out = fullfile("simulation_output","extensions","monte_carlo");
data = load(fullfile(out,"inputs.mat"));
assert(isfield(data,"cleanFiltered"),"Chay lai practice_monte_carlo de tao tin hieu sach.")
R = data.R; codes = data.codes; S = data.S;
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
H.SNRout_STM32_dB = nan(height(H),1);
H.Gain_STM32_dB = nan(height(H),1);
H.DeltaSNR_dB = nan(height(H),1);
outputs = nan(8000,height(H));
P = @(u) mean(u(52:end).^2);
for k = 1:height(H)
    yd = data.cleanFiltered(:,pick(k));
    [ref,z] = fir_extension_run(codes(:,pick(k)),S.b,port,false,S.voltsPerSignalUnit);
    assert(numel(z)==8000 && all(isfinite(z)))
    assert(abs(10*log10(P(yd)/P(ref-yd))-H.SNRout(k))<1e-8,"Sai tin hieu tham chieu")
    outputs(:,k) = z;
    H.SNRout_STM32_dB(k) = 10*log10(P(yd)/P(z-yd));
    H.Gain_STM32_dB(k) = H.SNRout_STM32_dB(k)-H.SNRin(k);
    H.DeltaSNR_dB(k) = H.SNRout_STM32_dB(k)-H.SNRout(k);
    H.RMSE(k) = sqrt(mean((z-ref).^2));
    H.MaxAbs(k) = max(abs(z-ref));
    writetable(H,fullfile(out,"hil_partial.csv"))
    fprintf("HIL %d/%d, seed %d, RMSE %.8g\n",k,height(H),H.Seed(k),H.RMSE(k))
end
save(fullfile(out,"hil_outputs.mat"),"H","outputs","pick")
movefile(fullfile(out,"hil_partial.csv"),fullfile(out,"hil.csv"))
plot_monte_carlo_hil
assert(height(H)==15 && all(isfinite(H.RMSE)) && all(H.RMSE<1e-4))
