assert(strcmpi(pwd,fileparts(mfilename("fullpath"))),"Mo dung thu muc THUC_HANH_MO_RONG/Matlab")
S = load("simulation_output/simulation_results.mat");
assert(S.fs==8000 && S.fc==1000 && numel(S.b)==51)
g = S.voltsPerSignalUnit;
assert(abs(g-0.777941577874)<1e-10)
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
