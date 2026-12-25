function T = compare_filters()
% Same input, passband, stopband and observation interval for all designs.
root = fileparts(mfilename('fullpath'));
S = load(fullfile(root,'simulation_output','simulation_results.mat'));
fs = S.fs; fc = S.fc; x = S.xAdc(:); d = S.desired(:);
assert(fs==8000 && fc==1000 && numel(x)==8000)
out = fullfile(root,'simulation_output','extensions','compare');
if ~isfolder(out), mkdir(out); end
names = ["Rect50","Hann50","Hamming50","Blackman50","Hamming20","Hamming100","Butter6"];
order = [50 50 50 50 20 100 6];
w = {rectwin(51),hann(51),hamming(51),blackman(51),hamming(21),hamming(101)};
valid = 102:numel(x);
M = nan(7,9); mag = zeros(8192,7);
fg = (0:800)'; gd = zeros(numel(fg),7);
for j=1:7
    N = order(j);
    % Note: fir1 places fc=1000 Hz at -6 dB, while butter places fc=1000 Hz at -3 dB.
    if j<7
        b = fir1(N,fc/(fs/2),'low',w{j},'scale'); a = 1;
        M(j,8:9) = [N+1 N/2/fs*1000];
    else
        [b,a] = butter(N,fc/(fs/2),'low');
    end
    [H,f] = freqz(b,a,8192,fs);
    mag(:,j) = 20*log10(max(abs(H),1e-12));
    gd(:,j) = grpdelay(b,a,fg,fs);
    u = filter(b,a,d); v = filter(b,a,x-d);
    pass = mag(f<=800,j);
    % Note: StopMin_dB is measured over f>=1200 Hz, so wider-transition Blackman50 scores lower than Rect50 despite 85.63 dB at 2000 Hz.
    M(j,1:7) = [N max(pass)-min(pass) -max(mag(f>=1200,j)) ...
        -mag(f==2000,j) 10*log10(mean(u(valid).^2)/mean(v(valid).^2)) ...
        gd(251,j) gd(601,j)];
end
T = array2table(M,'VariableNames',["Order","Ripple_dB","StopMin_dB","Tone2000_dB", ...
    "SNRout_dB","Delay250_samples","Delay600_samples","FIR_MACs","FIR_delay_ms"]);
T = addvars(T,names','Before',1,'NewVariableNames','Design');
assert(abs(T.Tone2000_dB(3)-60.951)<0.01 && abs(T.Delay600_samples(3)-25)<1e-6)
writetable(T,fullfile(out,'filter_comparison_metrics.csv'));
sets = {1:4,[5 3 6],[3 7]};
files = ["compare_windows","compare_orders","compare_fir_vs_iir_groupdelay"];
for k=1:3
    fig=figure('Visible','off'); idx=sets{k};
    closeFigure = onCleanup(@() close(fig));
    if k<=2
        plot(f,mag(:,idx)); ylim([-110 5]); ylabel('Gain (dB)'); xline(fc,'--');
    else
        plot(fg,gd(:,idx),'LineWidth',2);

        ylim([0 30]);

        yticks(0:5:30);

        ylabel('Group delay (samples)');

        title('Group Delay: FIR Hamming vs IIR Butterworth');
    end
    xlabel('Frequency (Hz)'); grid on; legend(names(idx),'Location','best');
    % Keep the Unicode project path out of the Windows PNG encoder.
    tmp = [tempname '.png'];
    removeTemp = onCleanup(@() deleteIfPresent(tmp));
    exportgraphics(fig,tmp);
    movefile(tmp,fullfile(out,files(k)+".png"));
    clear removeTemp closeFigure
end
end

function deleteIfPresent(path)
if isfile(path), delete(path); end
end
