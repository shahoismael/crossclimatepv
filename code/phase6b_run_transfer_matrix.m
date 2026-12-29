%% phase6b_run_transfer_matrix.m
% Transfer matrix (4 training archives x 4 test archives) and leave-one-archive-out
% test for the MLP, LSTM and Transformer with three seeds.
% If transfer_cache/tuned_config.mat exists, the tuned settings are used and the
% output file ends in _tuned. Without that file the untuned settings are used
% (Control G). Skill score: 1 - RMSE_model / RMSE_persistence, per site.
% Run phase6a_build_transfer_cache.m first.

clear; clc;

baseDir  = crossclimatepv_config();
cacheDir = fullfile(baseDir, 'transfer_cache');
outDir   = fullfile(baseDir, 'results');
if ~exist(outDir, 'dir'); mkdir(outDir); end

tags   = {'DKASC','HKUST','Ausgrid','PVDAQ'};
models = {'MLP','LSTM','Transformer'};
seeds  = [42, 7, 123];

maxTrainUse  = 100000;   % equal training budget for every source configuration
predChunk    = 100000;   % sequences per prediction chunk, bounds peak memory

runStart = tic;

%% ---- Load all caches ----
C = cell(numel(tags), 1);
for f = 1:numel(tags)
    cFile = fullfile(cacheDir, sprintf('transfer_cache_%s.mat', tags{f}));
    if ~isfile(cFile)
        error('Missing cache: %s\nRun phase6a_build_transfer_cache.m first.', cFile);
    end
    fprintf('Loading cache %s...\n', tags{f});
    C{f} = load(cFile, 'train', 'test', 'meta');
    fprintf('  n_train=%d  n_test=%d  sites=%d  rare_rate=%.2f%%\n', ...
        C{f}.meta.nTrain, C{f}.meta.nTest, numel(C{f}.meta.sites), 100*C{f}.meta.rareRate);
end
seqLen = C{1}.meta.seqLen;
nFeat  = C{1}.meta.nFeat;
nMlp   = size(C{1}.train.Xmlp, 2);

% ---- Tuned hyperparameters (phase7_tune_hyperparams.m) ----
% If the tuning file exists, every model uses its selected configuration.
% Otherwise the original hand-set defaults apply, so this script still runs
% standalone. Tuning was done once on HKUST's validation split only.
tuneFile = fullfile(cacheDir, 'tuned_config.mat');
if isfile(tuneFile)
    L = load(tuneFile, 'tuned'); tuned = L.tuned;
    fprintf('\nUsing tuned hyperparameters (dev climate %s, %d configs per model):\n', ...
        tuned.devClimate, tuned.budget);
    fprintf('  MLP         hidden=%s reg=%.2f\n', mat2str(tuned.mlp.hidden), tuned.mlp.reg);
    fprintf('  LSTM        units=%d lr=%.0e epochs=%d\n', tuned.lstm.units, tuned.lstm.lr, tuned.lstm.epochs);
    fprintf('  Transformer embed=%d heads=%d lr=%.0e epochs=%d\n', ...
        tuned.trans.embed, tuned.trans.heads, tuned.trans.lr, tuned.trans.epochs);
    outSuffix = '_tuned';
else
    tuned = struct('mlp',   struct('hidden',[16 8],'reg',0), ...
                   'lstm',  struct('units',32,'lr',1e-3,'epochs',10), ...
                   'trans', struct('embed',32,'heads',4,'lr',1e-4,'epochs',15));
    fprintf('\nNo tuned_config.mat found -- using original hand-set defaults.\n');
    outSuffix = '';
end

ckDir = fullfile(outDir, ['ckpt' outSuffix]); if ~exist(ckDir,'dir'); mkdir(ckDir); end   % trained networks

%% ---- Persistence reference (deterministic, computed once per target) ----
fprintf('\n=== Persistence reference ===\n');
persistRows = table();
persistRMSE = cell(numel(tags), 1);   % per-target, per-site RMSE in kW, for skill scores

for t = 1:numel(tags)
    te = C{t}.test;
    sitesT = unique(te.siteIdx);
    rmseBySite = containers.Map('KeyType','double','ValueType','double');
    for i = 1:numel(sitesT)
        m = te.siteIdx == sitesT(i);
        if sum(m) < 2; continue; end
        [r, a, nr, rr, nRare] = siteMetrics(double(te.y(m)), double(te.persist(m)), ...
                                            te.cap(m), te.rare(m));
        rmseBySite(sitesT(i)) = r;
        persistRows = [persistRows; table( ...
            string(tags{t}), C{t}.meta.sites(sitesT(i)), sum(m), nRare, r, a, nr, rr, ...
            'VariableNames', {'Target','Site_ID','N_test','N_rare','RMSE_kW','MAE_kW','nRMSE','RareRMSE_kW'})]; %#ok<AGROW>
    end
    persistRMSE{t} = rmseBySite;
    fprintf('  %s: %d sites scored\n', tags{t}, rmseBySite.Count);
end

persistRows.Site_ID = "ID_" + persistRows.Site_ID;
writetable(persistRows, fullfile(outDir, ['phase6_persistence_reference' outSuffix '.csv']));
fprintf('Written: phase6_persistence_reference.csv\n');

%% ---- Source configurations: 4 single-source + 4 LOCO ----
srcName    = cell(2*numel(tags), 1);
srcTrainOn = cell(2*numel(tags), 1);
srcTestOn  = cell(2*numel(tags), 1);
for f = 1:numel(tags)
    srcName{f}    = tags{f};
    srcTrainOn{f} = f;
    srcTestOn{f}  = 1:numel(tags);            % single source -> test on all four
end
for f = 1:numel(tags)
    k = numel(tags) + f;
    srcName{k}    = ['LOCO_' tags{f}];
    srcTrainOn{k} = setdiff(1:numel(tags), f);
    srcTestOn{k}  = f;                        % pooled three -> test on held-out one
end

%% ---- Main loop ----
blocks = {};       % per-run result blocks, concatenated once at the end.
                   % Appending row-by-row to a growing table is O(n^2) and
                   % would dominate runtime at ~25k result rows.
runCount = 0;
totalRuns = numel(srcName) * numel(models) * numel(seeds);

for s = 1:numel(srcName)

    % Build the training pool for this source configuration
    trIdx = srcTrainOn{s};
    Xs = []; Xm = []; yy = [];
    for j = 1:numel(trIdx)
        Xs = cat(3, Xs, C{trIdx(j)}.train.Xseq);
        Xm = [Xm; C{trIdx(j)}.train.Xmlp]; %#ok<AGROW>
        yy = [yy; C{trIdx(j)}.train.y];    %#ok<AGROW>
    end

    fprintf('\n########## SOURCE: %s  (pool=%d windows) ##########\n', srcName{s}, numel(yy));

    for mi = 1:numel(models)
        for si = 1:numel(seeds)
            seed = seeds(si);
            rng(seed);

            % Equal budget: subsample the pool to the same size for every config
            useIdx = 1:numel(yy);
            if numel(yy) > maxTrainUse
                useIdx = randperm(numel(yy), maxTrainUse);
            end

            runCount = runCount + 1;
            ckFile = fullfile(ckDir, sprintf('%s_%s_%d.mat', srcName{s}, models{mi}, seed));
            if isfile(ckFile)      % finished in an earlier run
                Lk = load(ckFile, 'runBlocks'); blocks = [blocks, Lk.runBlocks]; %#ok<AGROW>
                continue
            end
            nb0 = numel(blocks);
            fprintf('[%d/%d] %s | %s | seed %d | training on %d windows...\n', ...
                runCount, totalRuns, srcName{s}, models{mi}, seed, numel(useIdx));
            tTrain = tic;

            switch models{mi}
                case 'MLP'
                    net = fitnet(tuned.mlp.hidden, 'trainscg');
                    net.trainParam.showWindow = false;
                    net.performParam.regularization = tuned.mlp.reg;
                    net.divideParam.trainRatio = 0.85;
                    net.divideParam.valRatio   = 0.15;
                    net.divideParam.testRatio  = 0;
                    net = train(net, double(Xm(useIdx,:))', double(yy(useIdx))');

                case 'LSTM'
                    layers = [
                        sequenceInputLayer(nFeat)
                        lstmLayer(tuned.lstm.units, 'OutputMode', 'last')
                        fullyConnectedLayer(16)
                        reluLayer
                        fullyConnectedLayer(1)
                    ];
                    options = trainingOptions('adam', 'MaxEpochs', tuned.lstm.epochs, 'MiniBatchSize', 256, ...
                        'InitialLearnRate', tuned.lstm.lr, 'Shuffle', 'every-epoch', 'Verbose', false);
                    net = trainnet(seq2cell(Xs(:,:,useIdx)), double(yy(useIdx)), ...
                                   layers, 'mse', options);

                case 'Transformer'
                    % The feature and position embeddings are added, so a graph is needed.
                    embedDim = tuned.trans.embed; numHeads = tuned.trans.heads;
                    lgraph = layerGraph();
                    lgraph = addLayers(lgraph, sequenceInputLayer(nFeat, 'Name', 'input'));
                    lgraph = addLayers(lgraph, fullyConnectedLayer(embedDim, 'Name', 'embed'));
                    lgraph = addLayers(lgraph, positionEmbeddingLayer(embedDim, seqLen, 'Name', 'posembed'));
                    lgraph = addLayers(lgraph, additionLayer(2, 'Name', 'add1'));
                    lgraph = addLayers(lgraph, selfAttentionLayer(numHeads, embedDim, 'Name', 'attn'));
                    lgraph = addLayers(lgraph, layerNormalizationLayer('Name', 'norm1'));
                    lgraph = addLayers(lgraph, lstmLayer(embedDim, 'OutputMode', 'last', 'Name', 'readout'));
                    lgraph = addLayers(lgraph, fullyConnectedLayer(16, 'Name', 'fc1'));
                    lgraph = addLayers(lgraph, reluLayer('Name', 'relu2'));
                    lgraph = addLayers(lgraph, fullyConnectedLayer(1, 'Name', 'fc_out'));

                    lgraph = connectLayers(lgraph, 'input',    'embed');
                    lgraph = connectLayers(lgraph, 'embed',    'posembed');
                    lgraph = connectLayers(lgraph, 'embed',    'add1/in1');
                    lgraph = connectLayers(lgraph, 'posembed', 'add1/in2');
                    lgraph = connectLayers(lgraph, 'add1',     'attn');
                    lgraph = connectLayers(lgraph, 'attn',     'norm1');
                    lgraph = connectLayers(lgraph, 'norm1',    'readout');
                    lgraph = connectLayers(lgraph, 'readout',  'fc1');
                    lgraph = connectLayers(lgraph, 'fc1',      'relu2');
                    lgraph = connectLayers(lgraph, 'relu2',    'fc_out');

                    layers = dlnetwork(lgraph);
                    options = trainingOptions('adam', 'MaxEpochs', tuned.trans.epochs, 'MiniBatchSize', 256, ...
                        'InitialLearnRate', tuned.trans.lr, 'Shuffle', 'every-epoch', 'Verbose', false);
                    net = trainnet(seq2cell(Xs(:,:,useIdx)), double(yy(useIdx)), ...
                                   layers, 'mse', options);
            end

            fprintf('      trained in %.1f min. Scoring targets...\n', toc(tTrain)/60);

            % ---- Evaluate on every target for this source configuration ----
            for tj = srcTestOn{s}
                te = C{tj}.test;

                if strcmp(models{mi}, 'MLP')
                    ypred = double(net(double(te.Xmlp)'))';
                else
                    ypred = predictSeq(net, te.Xseq, predChunk);
                end

                sitesT = unique(te.siteIdx);
                nS = numel(sitesT);
                vSite = strings(nS,1); vN = zeros(nS,1); vNR = zeros(nS,1);
                vR = NaN(nS,1); vA = NaN(nS,1); vNr = NaN(nS,1);
                vRR = NaN(nS,1); vRP = NaN(nS,1); vSS = NaN(nS,1);
                keep = false(nS,1);

                for i = 1:nS
                    m = te.siteIdx == sitesT(i);
                    if sum(m) < 2; continue; end
                    [r, a, nr, rr, nRare] = siteMetrics(double(te.y(m)), ypred(m), ...
                                                        te.cap(m), te.rare(m));
                    vSite(i) = C{tj}.meta.sites(sitesT(i));
                    vN(i) = sum(m); vNR(i) = nRare;
                    vR(i) = r; vA(i) = a; vNr(i) = nr; vRR(i) = rr;
                    if isKey(persistRMSE{tj}, sitesT(i))
                        vRP(i) = persistRMSE{tj}(sitesT(i));
                        if vRP(i) > 0; vSS(i) = 1 - r/vRP(i); end
                    end
                    keep(i) = true;
                end

                if ~any(keep); continue; end
                k = find(keep);
                blocks{end+1} = table( ...
                    repmat(string(srcName{s}),  numel(k), 1), ...
                    repmat(string(tags{tj}),    numel(k), 1), ...
                    repmat(string(models{mi}),  numel(k), 1), ...
                    repmat(seed,                numel(k), 1), ...
                    vSite(k), vN(k), vNR(k), vR(k), vA(k), vNr(k), vRR(k), vRP(k), vSS(k), ...
                    'VariableNames', {'Source','Target','Model','Seed','Site_ID', ...
                                      'N_test','N_rare','RMSE_kW','MAE_kW','nRMSE', ...
                                      'RareRMSE_kW','RMSE_persist_kW','SkillScore'}); %#ok<AGROW>

                fprintf('        -> %s: mean RMSE %.4f kW, mean skill %.3f\n', ...
                    tags{tj}, mean(vR(k), 'omitnan'), mean(vSS(k), 'omitnan'));
            end

            runBlocks = blocks(nb0+1:end); save(ckFile, 'runBlocks', 'net');
            clear net
        end
    end

    clear Xs Xm yy
end

%% ---- Write ----
allRows = vertcat(blocks{:});
allRows.Site_ID = "ID_" + allRows.Site_ID;
writetable(allRows, fullfile(outDir, ['phase6_transfer_matrix_results' outSuffix '.csv']));

fprintf('\nDone in %.1f min.\n', toc(runStart)/60);
fprintf('Per-site results : %s\n', fullfile(outDir, ['phase6_transfer_matrix_results' outSuffix '.csv']));
fprintf('Persistence ref  : %s\n', fullfile(outDir, ['phase6_persistence_reference' outSuffix '.csv']));
fprintf('Rows written     : %d\n', height(allRows));

%% ---- Local functions ----

function Cout = seq2cell(X)
    % X is seqLen x nFeat x N. trainnet/minibatchpredict take a 1xN cell of
    % timesteps-by-channels matrices, which is the convention Phase 5 uses.
    N = size(X, 3);
    Cout = cell(1, N);
    for k = 1:N
        Cout{k} = double(X(:,:,k));
    end
end

function yp = predictSeq(net, X, chunk)
    % Chunked prediction so a 600k-window target never materializes as one
    % giant cell array.
    N = size(X, 3);
    yp = zeros(N, 1);
    for a = 1:chunk:N
        b = min(a + chunk - 1, N);
        yp(a:b) = double(minibatchpredict(net, seq2cell(X(:,:,a:b))));
    end
end

function [rmse, mae, nrmse, rareRMSE, nRare] = siteMetrics(yNorm, pNorm, cap, rareMask)
    % yNorm/pNorm are capacity-normalized; cap converts back to kW.
    e  = yNorm - pNorm;
    yt = yNorm .* cap;
    yp = pNorm .* cap;
    ek = yt - yp;

    rmse  = sqrt(mean(ek.^2, 'omitnan'));
    mae   = mean(abs(ek), 'omitnan');
    nrmse = sqrt(mean(e.^2, 'omitnan'));

    nRare = sum(rareMask);
    if nRare >= 2
        rareRMSE = sqrt(mean(ek(rareMask).^2, 'omitnan'));
    else
        rareRMSE = NaN;
    end
end
