assert(strcmpi(pwd,fileparts(mfilename("fullpath"))),"Mo dung thu muc THUC_HANH_MO_RONG/Matlab")
assert(exist("port","var")==1,"Chay M0.3 truoc")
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
