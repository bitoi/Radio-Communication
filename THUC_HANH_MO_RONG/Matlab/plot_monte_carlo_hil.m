function plot_monte_carlo_hil(out)
% Run without a board to plot the last completed HIL measurement.
if nargin == 0
    out = fullfile(fileparts(mfilename('fullpath')),'simulation_output','extensions','monte_carlo');
end
H = readtable(fullfile(out,'hil.csv'),'TextType','string');
assert(height(H)==15 && all(isfinite([H.RMSE H.MaxAbs]),'all'),'Can du 15 luot HIL.')
x = (1:height(H))';
labels = H.Group + string(mod(x-1,5)+1);
fig = figure('Color','w','Position',[80 80 1080 650],'Visible','off');
cleanup = onCleanup(@() close(fig));
t = tiledlayout(fig,2,1,'TileSpacing','compact');
title(t,'Sai số giữa STM32 và MATLAB trên 8.000 mẫu mỗi lượt')
nexttile(t)
bar(x,H.RMSE,0.65,'FaceColor',[0.08 0.43 0.62])
yline(1e-4,'r--','Ngưỡng RMSE = 10^{-4}','LineWidth',1.5)
ylim([0 1.2*max([1e-4;H.RMSE])])
formatAxis(labels,'RMSE')
nexttile(t)
bar(x,H.MaxAbs,0.65,'FaceColor',[0.84 0.4 0.15])
formatAxis(labels,'Sai số tuyệt đối lớn nhất')
xlabel('Lượt đo trong từng nhóm (theo thứ tự trong hil.csv)')
writePlot(fig,out,'hil_errors.png')

cols = ["SNRout_STM32_dB","Gain_STM32_dB","DeltaSNR_dB"];
if ~all(ismember(cols,string(H.Properties.VariableNames))) || ~all(isfinite(H{:,cols}),'all')
    disp("CSV chua co SNR STM32. Chi xuat hil_errors.png.")
    return
end
clf(fig)
fig.Position(4) = 870;
t = tiledlayout(fig,3,1,'TileSpacing','compact');
title(t,'Monte Carlo HIL  |  So sánh SNR trên các mẫu 52–8.000')
nexttile(t)
bar(x,[H.SNRin H.SNRout H.SNRout_STM32_dB],'grouped')
formatAxis(labels,'SNR (dB)')
legend('Đầu vào','MATLAB','STM32','Location','northoutside','Orientation','horizontal')
nexttile(t)
bars = bar(x,[H.Gain_dB H.Gain_STM32_dB],'grouped');
colors = get(gca,'ColorOrder');
bars(1).FaceColor = colors(2,:);
bars(2).FaceColor = colors(3,:);
formatAxis(labels,'Mức tăng SNR (dB)')
legend('MATLAB','STM32','Location','northoutside','Orientation','horizontal')
nexttile(t)
stem(x,H.DeltaSNR_dB,'filled','LineWidth',1.4)
formatAxis(labels,'Chênh lệch (dB)')
title('SNR đầu ra STM32 trừ SNR đầu ra MATLAB')
xlabel('Lượt đo trong từng nhóm (theo thứ tự trong hil.csv)')
writePlot(fig,out,'hil_snr.png')
end

function formatAxis(labels,unit)
grid on
xlim([0.5 numel(labels)+0.5])
xticks(1:numel(labels))
xticklabels(labels)
ylabel(unit)
xline([5.5 10.5],':','HandleVisibility','off')
end

function writePlot(fig,out,name)
tmp = [tempname '.png'];
exportgraphics(fig,tmp,'Resolution',160)
movefile(tmp,fullfile(out,name))
end
