%% phase7_tune_hyperparams.m
% Random search with 12 configurations for each neural network. Only the HKUST
% training and validation periods are used. The configuration with the lowest
% validation nRMSE is saved to transfer_cache/tuned_config.mat.

clear; clc;

baseDir     = crossclimatepv_config();
protocolDir = fullfile(baseDir, 'protocol');
cacheDir    = fullfile(baseDir, 'transfer_cache');
if ~exist(cacheDir, 'dir'); mkdir(cacheDir); end

devFile = 'dataset2_HKUST_15min_labeled.csv';   % development climate
seqLen  = 8;
nLags   = 4;
nFeat   = 5;                                     % power + 4 cyclical time features
nConfigs = 12;                                   % equal budget per model
maxTrain = 60000;
maxVal   = 20000;
searchSeed = 0;

fprintf('=== Phase 7: equal-budget tuning on HKUST (development climate) ===\n');
tAll = tic;

%% ---- Build train/val windows from the development climate ----
fPath = fullfile(protocolDir, devFile);
if ~isfile(fPath); error('Missing file: %s', fPath); end

opts = detectImportOptions(fPath, 'VariableNamingRule', 'preserve');
opts = setvartype(opts, 'Site_ID', 'string');
T = readtable(fPath, opts);
T.Site_ID = erase(T.Site_ID, "ID_");
T.Timestamp = datetime(T.Timestamp);
if iscell(T.Split); T.Split = string(T.Split); end

fprintf('  Sorting...\n');
T = sortrows(T, {'Site_ID','Timestamp'});
[uSites, sIdx] = unique(T.Site_ID, 'first');
[~, ord] = sort(sIdx);
uSites = uSites(ord); sIdx = sIdx(ord);
eIdx = [sIdx(2:end) - 1; height(T)];

rng(searchSeed);
quota = max(1, ceil((maxTrain + maxVal) / numel(uSites)));

trC = {}; vaC = {};
for i = 1:numel(uSites)
    Ts = T(sIdx(i):eIdx(i), :);
    n = height(Ts);
    if n <= seqLen + 1; continue; end

    p = Ts.Power_kW;
    cap = prctile(p(p > 0), 99.5);
    if isnan(cap) || cap <= 0; cap = max(p, [], 'omitnan'); end
    if isnan(cap) || cap <= 0; continue; end
    pn = p / cap;

    hf  = hour(Ts.Timestamp) + minute(Ts.Timestamp)/60;
    doy = day(Ts.Timestamp, 'dayofyear');
    tf  = [sin(2*pi*hf/24), cos(2*pi*hf/24), sin(2*pi*doy/365.25), cos(2*pi*doy/365.25)];
    F   = [pn, tf]';                                  % nFeat x n

    nW = n - seqLen;
    if nW < 1; continue; end
    win = (1:nW)' + (0:seqLen-1);
    tgtI = (seqLen+1):n;
    tgt  = pn(tgtI)';
    % MATLAB cannot index a function-call result directly, so the per-column
    % NaN flag is stored first and then gathered through the window index.
    colNaN = any(isnan(F), 1);
    ok   = ~isnan(tgt) & ~any(colNaN(win), 2)';
    sp   = Ts.Split(tgtI)';

    for phase = 1:2
        want = ternary(phase == 1, "train", "val");
        sel = find(ok & (sp == want));
        if isempty(sel); continue; end
        if numel(sel) > quota; sel = sel(randperm(numel(sel), quota)); end
        m = numel(sel);
        Xs = zeros(seqLen, nFeat, m, 'single');
        Xm = zeros(m, nLags + 4, 'single');
        for kk = 1:m
            k = sel(kk);
            Xs(:,:,kk) = single(F(:, win(k,:))');
            t = tgtI(k);
            Xm(kk,:) = single([pn(t-1), pn(t-2), pn(t-3), pn(t-4), tf(t,:)]);
        end
        s.Xseq = Xs; s.Xmlp = Xm; s.y = single(tgt(sel)');
        if phase == 1; trC{end+1} = s; else; vaC{end+1} = s; end %#ok<AGROW>
        clear s
    end
end

tmp = cellfun(@(s) s.Xseq, trC, 'UniformOutput', false); Xtr_s = cat(3, tmp{:});
tmp = cellfun(@(s) s.Xmlp, trC, 'UniformOutput', false); Xtr_m = vertcat(tmp{:});
tmp = cellfun(@(s) s.y,    trC, 'UniformOutput', false); ytr   = double(vertcat(tmp{:}));
tmp = cellfun(@(s) s.Xseq, vaC, 'UniformOutput', false); Xva_s = cat(3, tmp{:});
tmp = cellfun(@(s) s.Xmlp, vaC, 'UniformOutput', false); Xva_m = vertcat(tmp{:});
tmp = cellfun(@(s) s.y,    vaC, 'UniformOutput', false); yva   = double(vertcat(tmp{:}));
clear tmp trC vaC T

if numel(ytr) > maxTrain
    k = randperm(numel(ytr), maxTrain);
    Xtr_s = Xtr_s(:,:,k); Xtr_m = Xtr_m(k,:); ytr = ytr(k);
end
if numel(yva) > maxVal
    k = randperm(numel(yva), maxVal);
    Xva_s = Xva_s(:,:,k); Xva_m = Xva_m(k,:); yva = yva(k);
end
fprintf('  train windows: %d | val windows: %d\n\n', numel(ytr), numel(yva));

%% ---- Search spaces (sampled with one shared RNG so budgets are identical) ----
rng(searchSeed);

mlpHidden = {[8], [16 8], [32 16], [64 32], [32 16 8], [64 32 16]};
mlpReg    = [0 0.01 0.05 0.1];

lstmUnits = [16 32 64 128];
lstmLR    = [1e-2 3e-3 1e-3 3e-4];
lstmEp    = [10 20 30];

trEmbed   = [16 32 64];
trHeads   = [2 4 8];
trLR      = [1e-3 3e-4 1e-4];
trEp      = [15 30 45];

cfgMLP = struct('hidden', {}, 'reg', {});
cfgLSTM = struct('units', {}, 'lr', {}, 'epochs', {});
cfgTR = struct('embed', {}, 'heads', {}, 'lr', {}, 'epochs', {});
for c = 1:nConfigs
    cfgMLP(c).hidden = mlpHidden{randi(numel(mlpHidden))};
    cfgMLP(c).reg    = mlpReg(randi(numel(mlpReg)));
    cfgLSTM(c).units  = lstmUnits(randi(numel(lstmUnits)));
    cfgLSTM(c).lr     = lstmLR(randi(numel(lstmLR)));
    cfgLSTM(c).epochs = lstmEp(randi(numel(lstmEp)));
    cfgTR(c).embed  = trEmbed(randi(numel(trEmbed)));
    cfgTR(c).heads  = trHeads(randi(numel(trHeads)));
    cfgTR(c).lr     = trLR(randi(numel(trLR)));
    cfgTR(c).epochs = trEp(randi(numel(trEp)));
end

nrmse = @(y, p) sqrt(mean((y - p).^2, 'omitnan'));

%% ---- MLP ----
fprintf('--- MLP (%d configs) ---\n', nConfigs);
sMLP = NaN(nConfigs,1);
for c = 1:nConfigs
    rng(42);
    net = fitnet(cfgMLP(c).hidden, 'trainscg');
    net.trainParam.showWindow = false;
    net.performParam.regularization = cfgMLP(c).reg;
    net.divideParam.trainRatio = 1; net.divideParam.valRatio = 0; net.divideParam.testRatio = 0;
    net = train(net, double(Xtr_m)', ytr');
    sMLP(c) = nrmse(yva, double(net(double(Xva_m)'))');
    fprintf('  [%2d] hidden=%-12s reg=%.2f  val nRMSE=%.5f\n', c, mat2str(cfgMLP(c).hidden), cfgMLP(c).reg, sMLP(c));
end
[bMLP, iMLP] = min(sMLP);

%% ---- LSTM ----
fprintf('\n--- LSTM (%d configs) ---\n', nConfigs);
sLSTM = NaN(nConfigs,1);
Ctr = seq2cell(Xtr_s); Cva = seq2cell(Xva_s);
for c = 1:nConfigs
    rng(42);
    layers = [ sequenceInputLayer(nFeat)
               lstmLayer(cfgLSTM(c).units, 'OutputMode', 'last')
               fullyConnectedLayer(16)
               reluLayer
               fullyConnectedLayer(1) ];
    opt = trainingOptions('adam', 'MaxEpochs', cfgLSTM(c).epochs, 'MiniBatchSize', 256, ...
        'InitialLearnRate', cfgLSTM(c).lr, 'Shuffle', 'every-epoch', 'Verbose', false);
    net = trainnet(Ctr, ytr, layers, 'mse', opt);
    sLSTM(c) = nrmse(yva, double(minibatchpredict(net, Cva)));
    fprintf('  [%2d] units=%-4d lr=%.0e ep=%2d  val nRMSE=%.5f\n', c, cfgLSTM(c).units, cfgLSTM(c).lr, cfgLSTM(c).epochs, sLSTM(c));
end
[bLSTM, iLSTM] = min(sLSTM);

%% ---- Transformer ----
fprintf('\n--- Transformer (%d configs) ---\n', nConfigs);
sTR = NaN(nConfigs,1);
for c = 1:nConfigs
    rng(42);
    e = cfgTR(c).embed; h = cfgTR(c).heads;
    if mod(e, h) ~= 0, h = 2; end   % heads must divide the embedding dimension
    lg = layerGraph();
    lg = addLayers(lg, sequenceInputLayer(nFeat, 'Name', 'input'));
    lg = addLayers(lg, fullyConnectedLayer(e, 'Name', 'embed'));
    lg = addLayers(lg, positionEmbeddingLayer(e, seqLen, 'Name', 'posembed'));
    lg = addLayers(lg, additionLayer(2, 'Name', 'add1'));
    lg = addLayers(lg, selfAttentionLayer(h, e, 'Name', 'attn'));
    lg = addLayers(lg, layerNormalizationLayer('Name', 'norm1'));
    lg = addLayers(lg, lstmLayer(e, 'OutputMode', 'last', 'Name', 'readout'));
    lg = addLayers(lg, fullyConnectedLayer(16, 'Name', 'fc1'));
    lg = addLayers(lg, reluLayer('Name', 'relu2'));
    lg = addLayers(lg, fullyConnectedLayer(1, 'Name', 'fc_out'));
    lg = connectLayers(lg, 'input','embed');     lg = connectLayers(lg, 'embed','posembed');
    lg = connectLayers(lg, 'embed','add1/in1');  lg = connectLayers(lg, 'posembed','add1/in2');
    lg = connectLayers(lg, 'add1','attn');       lg = connectLayers(lg, 'attn','norm1');
    lg = connectLayers(lg, 'norm1','readout');   lg = connectLayers(lg, 'readout','fc1');
    lg = connectLayers(lg, 'fc1','relu2');       lg = connectLayers(lg, 'relu2','fc_out');
    opt = trainingOptions('adam', 'MaxEpochs', cfgTR(c).epochs, 'MiniBatchSize', 256, ...
        'InitialLearnRate', cfgTR(c).lr, 'Shuffle', 'every-epoch', 'Verbose', false);
    net = trainnet(Ctr, ytr, dlnetwork(lg), 'mse', opt);
    sTR(c) = nrmse(yva, double(minibatchpredict(net, Cva)));
    cfgTR(c).heads = h;
    fprintf('  [%2d] embed=%-3d heads=%d lr=%.0e ep=%2d  val nRMSE=%.5f\n', c, e, h, cfgTR(c).lr, cfgTR(c).epochs, sTR(c));
end
[bTR, iTR] = min(sTR);

%% ---- Save ----
tuned.mlp   = cfgMLP(iMLP);    tuned.mlp.valNRMSE   = bMLP;
tuned.lstm  = cfgLSTM(iLSTM);  tuned.lstm.valNRMSE  = bLSTM;
tuned.trans = cfgTR(iTR);      tuned.trans.valNRMSE = bTR;
tuned.budget = nConfigs;
tuned.devClimate = 'HKUST';
tuned.searchSeed = searchSeed;
tuned.allScores = struct('mlp', sMLP, 'lstm', sLSTM, 'trans', sTR);
tuned.allConfigs = struct('mlp', cfgMLP, 'lstm', cfgLSTM, 'trans', cfgTR);

outFile = fullfile(cacheDir, 'tuned_config.mat');
save(outFile, 'tuned');

fprintf('\n=== Selected (equal budget, %d configs each) ===\n', nConfigs);
fprintf('  MLP         hidden=%s reg=%.2f            val nRMSE=%.5f\n', mat2str(tuned.mlp.hidden), tuned.mlp.reg, bMLP);
fprintf('  LSTM        units=%d lr=%.0e ep=%d        val nRMSE=%.5f\n', tuned.lstm.units, tuned.lstm.lr, tuned.lstm.epochs, bLSTM);
fprintf('  Transformer embed=%d heads=%d lr=%.0e ep=%d  val nRMSE=%.5f\n', tuned.trans.embed, tuned.trans.heads, tuned.trans.lr, tuned.trans.epochs, bTR);
fprintf('\nSaved: %s\n', outFile);
fprintf('Total %.1f min. Now re-run phase6b_run_transfer_matrix.m\n', toc(tAll)/60);

%% ---- Local functions ----
function C = seq2cell(X)
    N = size(X,3); C = cell(1,N);
    for k = 1:N; C{k} = double(X(:,:,k)); end
end
function out = ternary(cond, a, b)
    if cond; out = a; else; out = b; end
end
