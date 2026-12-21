function D = test_doppler_impact(port)
% No argument runs offline. Pass a COM name only for the standard UART firmware.
if nargin<1, port=""; end
hil=strlength(string(port))>0;
root=fileparts(mfilename('fullpath'));
S=load(fullfile(root,'simulation_output','simulation_results.mat'));
t=S.t(:); g=0.777941577874;
assert(S.fs==8000 && numel(t)==8000 && abs(g-S.voltsPerSignalUnit)<1e-10)
mode="sim"; if hil, mode="hil"; end
out=fullfile(root,'simulation_output','extensions','doppler',mode);
if ~isfolder(out), mkdir(out); end
noise=S.xIdeal(:)-S.desired(:)-0.4*sin(2*pi*2000*t+pi/7);
fd=[-1000 -800 -600 -400 -200 0 100 200 300 400 500]';
M=nan(numel(fd),8); spectra=zeros(4001,3); picks=[0 400 -800];
powerOf=@(v)mean(v(52:end).^2);
for j=1:numel(fd)
    f=fd(j);
    d=0.65*sin(2*pi*(250+f)*t)+0.30*sin(2*pi*(600+f)*t);
    u=d+0.40*sin(2*pi*(2000+f)*t+pi/7)+noise;
    volts=1.65+g*u;
    adc=round(min(3.3,max(0,volts))*4095/3.3);
    x=(adc*3.3/4095-1.65)/g;
    [y,z]=fir_extension_run(adc,S.b,port);
    ref=filter(S.b,1,d);
    M(j,:)=[f f*0.45 nnz(volts<0 | volts>3.3) ...
        10*log10(powerOf(d)/powerOf(x-d)) 10*log10(powerOf(ref)/powerOf(y-ref)) ...
        10*log10(powerOf(ref)/powerOf(z-ref)) -10*log10(powerOf(ref)/powerOf(d)) ...
        sqrt(mean((y-z).^2))];
    if f==0, assert(isequal(double(S.adcCode(:)),adc),'Baseline ADC mismatch'); end
    if any(f==picks)
        a=abs(fft(y))/numel(y); a(2:4000)=2*a(2:4000);
        spectra(:,picks==f)=20*log10(max(a(1:4001),1e-10));
    end
end
D=array2table(M,'VariableNames',["Doppler_Hz","Radial_kmh","Clipped","SNRin_dB", ...
    "SNRout_MATLAB_dB","SNRout_STM32_dB","SignalLoss_dB","RMSE_STM32_vs_MATLAB"]);
writetable(D,fullfile(out,'doppler_impact_metrics.csv'))
fig=figure('Visible','off'); subplot(2,1,1); plot(fd,M(:,5),'-o'); grid on
if hil, hold on; plot(fd,M(:,6),'x'); legend('MATLAB','STM32'); end
ylabel('Output SNR (dB)'); subplot(2,1,2); plot(fd,M(:,7),'-o'); grid on
xlabel('Offset (Hz)'); ylabel('Signal loss (dB)')
exportgraphics(fig,fullfile(out,'07_tac_dong_doppler_SNR.png')); close(fig)
fig=figure('Visible','off'); plot(0:4000,spectra); grid on
xlabel('Frequency (Hz)'); ylabel('MATLAB output (dB)'); legend('0 Hz','+400 Hz','-800 Hz')
exportgraphics(fig,fullfile(out,'08_pho_tin_hieu_co_doppler.png')); close(fig)
end
