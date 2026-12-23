function B = test_bpsk_ber_stm32(port)
% Real baseband BPSK, 8 samples per bit. Same noise draw at all Eb/N0 levels.
if nargin<1, port=""; end
hil=strlength(string(port))>0;
root=fileparts(mfilename('fullpath'));
S=load(fullfile(root,'simulation_output','simulation_results.mat'));
assert(S.fs==8000 && S.numTaps==51 && abs(S.voltsPerSignalUnit-0.777941577874)<1e-10)
mode="sim"; if hil, mode="hil"; end
out=fullfile(root,'simulation_output','extensions','bpsk',mode);
if ~isfolder(out), mkdir(out); end
stream=RandStream('mt19937ar','Seed',7);
bits=rand(stream,1000,1)>=0.5; n=randn(stream,8000,1);
sps=8; A=0.16; tx=A*repelem(2*double(bits)-1,sps);
tone=0.40*sin(2*pi*2000*S.t(:)+pi/7);
keep=(5:996)'; idx=(keep-1)*sps+5; late=idx+25;
assert(late(1)>=51 && late(end)<=8000)
levels=(0:2:12)'; M=nan(numel(levels),10);
for j=1:numel(levels)
    sigma=A*sqrt(sps/(2*10^(levels(j)/10)));
    v=1.65+0.777941577874*(tx+tone+sigma*n);
    adc=round(min(3.3,max(0,v))*4095/3.3);
    x=(adc*3.3/4095-1.65)/0.777941577874;
    [y,z]=fir_extension_run(adc,S.b,port);
    err=@(r)nnz((r>=0)~=bits(keep));
    counts=[err(x(idx)) err(y(late)) NaN];
    if hil, counts(3)=err(z(late)); end
    M(j,:)=[levels(j) nnz(v<0 | v>3.3) numel(keep) counts counts/numel(keep) ...
        sqrt(mean((z-y).^2))];
end
B=array2table(M,'VariableNames',["EbN0_dB","Clipped","BitsScored","ErrRaw", ...
    "ErrMATLAB","ErrSTM32","BERraw","BERmatlab","BERstm32","RMSE"]);
writetable(B,fullfile(out,'bpsk_ber.csv'))
curves=M(:,7:9); curves(curves==0)=0.5/numel(keep);
fig=figure('Visible','off'); semilogy(levels,curves(:,1:2),'-o'); grid on
if hil
    hold on; semilogy(levels,curves(:,3),'x'); legend('Raw','MATLAB','STM32')
else
    legend('Raw','MATLAB')
end
xlabel('Eb/N0 (dB)'); ylabel('BER'); title('Zero errors displayed at 0.5 / 992')
exportgraphics(fig,fullfile(out,'09_bpsk_ber.png')); close(fig)
end
