%% phase6a_build_transfer_cache.m
% Builds one cache per archive with the windows used by the neural networks.
% Inputs are the common feature set: normalized power, sin and cos of the hour,
% sin and cos of the day of year. Power is divided by the site capacity, the
% 99.5th percentile of positive output. The persistence forecast is stored for
% the same test windows. Output: transfer_cache/transfer_cache_<archive>.mat

clear; clc;

baseDir     = crossclimatepv_config();
protocolDir = fullfile(baseDir, 'protocol');
cacheDir    = fullfile(baseDir, 'transfer_cache');
if ~exist(cacheDir, 'dir'); mkdir(cacheDir); end

files = {
    'dataset1_DKASC_15min_labeled.csv'
    'dataset2_HKUST_15min_labeled.csv'
    'dataset3_Ausgrid_raw_harmonized_labeled.csv'
    'dataset4_PVDAQ_15min_labeled.csv'
};
tags = {'DKASC','HKUST','Ausgrid','PVDAQ'};

% ---- Protocol constants (change here only) ----
seqLen          = 8;       % lookback window for LSTM/Transformer
nLags           = 4;       % lags for MLP
nFeat           = 5;       % power + 4 cyclical time features (common set)
maxTrainSeqs    = 100000;  % train windows kept per dataset, split evenly across sites
maxTestPerSite  = 2000;    % test windows kept per site, so that all 16 transfer
                           % cells are evaluated on identical, tractable test sets
cacheRngSeed    = 0;       % fixed so every model sees the exact same rows

for f = 1:numel(files)
    fPath = fullfile(protocolDir, files{f});
    if ~isfile(fPath)
        warning('File not found, skipping: %s', fPath);
        continue
    end
    fprintf('=== Building transfer cache: %s ===\n', tags{f});
    tStart = tic;

    opts = detectImportOptions(fPath, 'VariableNamingRule', 'preserve');
    opts = setvartype(opts, 'Site_ID', 'string');
    T = readtable(fPath, opts);
    T.Site_ID = erase(T.Site_ID, "ID_");   % protocol files carry an ID_ prefix
    T.Timestamp = datetime(T.Timestamp);
    if iscell(T.Split); T.Split = string(T.Split); end
    if ~islogical(T.IsRareEvent); T.IsRareEvent = logical(T.IsRareEvent); end

    % Sort once by Site_ID then Timestamp and slice contiguous blocks, rather
    % than scanning the full table per site. On Ausgrid the scan pattern is
    % 300 sites x 15.7M rows and was the cause of the Phase 5 multi-hour hang.
    fprintf('  Sorting table once by Site_ID + Timestamp...\n');
    T = sortrows(T, {'Site_ID','Timestamp'});
    [uniqueSites, siteStartIdx] = unique(T.Site_ID, 'first');
    [~, sortOrder] = sort(siteStartIdx);
    uniqueSites  = uniqueSites(sortOrder);
    siteStartIdx = siteStartIdx(sortOrder);
    siteEndIdx   = [siteStartIdx(2:end) - 1; height(T)];
    sites = uniqueSites;
    nSites = numel(sites);

    trainQuotaPerSite = max(1, ceil(maxTrainSeqs / nSites));

    rng(cacheRngSeed);

    trainCell = cell(nSites, 1);
    testCell  = cell(nSites, 1);

    for i = 1:nSites
        Tsite = T(siteStartIdx(i):siteEndIdx(i), :);   % contiguous slice
        n = height(Tsite);
        if n <= seqLen + 1
            continue
        end

        p = Tsite.Power_kW;
        siteCap = prctile(p(p > 0), 99.5);
        if isnan(siteCap) || siteCap <= 0
            siteCap = max(p, [], 'omitnan');
        end
        if isnan(siteCap) || siteCap <= 0
            continue
        end
        p_norm = p / siteCap;

        hourFrac = hour(Tsite.Timestamp) + minute(Tsite.Timestamp)/60;
        doy      = day(Tsite.Timestamp, 'dayofyear');
        timeFeat = [sin(2*pi*hourFrac/24), cos(2*pi*hourFrac/24), ...
                    sin(2*pi*doy/365.25),  cos(2*pi*doy/365.25)];

        Fmat = [p_norm, timeFeat]';    % nFeat x n

        % ---- Vectorized sliding-window extraction ----
        nWindows = n - seqLen;
        if nWindows < 1
            continue
        end
        startIdx  = (1:nWindows)';
        winIdx    = startIdx + (0:seqLen-1);   % nWindows x seqLen, columns into Fmat
        targetIdx = (seqLen+1):n;              % predicted timestep per window

        targets     = p_norm(targetIdx)';       % 1 x nWindows
        validTarget = ~isnan(targets);

        featHasNaN = any(isnan(Fmat), 1);
        winHasNaN  = any(featHasNaN(winIdx), 2)';

        validWin = validTarget & ~winHasNaN;
        if ~any(validWin)
            continue
        end

        splitVec = Tsite.Split(targetIdx)';
        rareVec  = Tsite.IsRareEvent(targetIdx)';

        trainSel = find(validWin & (splitVec == "train"));
        testSel  = find(validWin & (splitVec == "test"));

        % Equal per-site sampling: balances a 300-site dataset against a
        % 1-site dataset instead of letting Ausgrid dominate every pooled fit.
        if numel(trainSel) > trainQuotaPerSite
            trainSel = trainSel(randperm(numel(trainSel), trainQuotaPerSite));
        end
        if numel(testSel) > maxTestPerSite
            testSel = sort(testSel(randperm(numel(testSel), maxTestPerSite)));
        end

        % ---- TRAIN ----
        if ~isempty(trainSel)
            m = numel(trainSel);
            Xs = zeros(seqLen, nFeat, m, 'single');
            Xm = zeros(m, nLags + 4, 'single');
            for kk = 1:m
                k = trainSel(kk);
                Xs(:,:,kk) = single(Fmat(:, winIdx(k,:))');    % seqLen x nFeat
                t = targetIdx(k);
                Xm(kk,:) = single([p_norm(t-1), p_norm(t-2), p_norm(t-3), p_norm(t-4), ...
                                   timeFeat(t,:)]);
            end
            s.Xseq = Xs;
            s.Xmlp = Xm;
            s.y    = single(targets(trainSel)');
            trainCell{i} = s;
            clear s
        end

        % ---- TEST ----
        if ~isempty(testSel)
            m = numel(testSel);
            Xs = zeros(seqLen, nFeat, m, 'single');
            Xm = zeros(m, nLags + 4, 'single');
            pers = zeros(m, 1, 'single');
            for kk = 1:m
                k = testSel(kk);
                Xs(:,:,kk) = single(Fmat(:, winIdx(k,:))');
                t = targetIdx(k);
                Xm(kk,:) = single([p_norm(t-1), p_norm(t-2), p_norm(t-3), p_norm(t-4), ...
                                   timeFeat(t,:)]);
                pers(kk)  = single(p_norm(t-1));   % naive persistence, same rows
            end
            s.Xseq    = Xs;
            s.Xmlp    = Xm;
            s.y       = single(targets(testSel)');
            s.persist = pers;
            s.rare    = logical(rareVec(testSel)');
            s.cap     = single(siteCap);
            s.siteIdx = uint16(i);
            testCell{i} = s;
            clear s
        end

        if mod(i, 25) == 0 || i == nSites
            fprintf('    ...%d/%d sites\n', i, nSites);
        end
    end

    % ---- Concatenate ----
    trainCell = trainCell(~cellfun(@isempty, trainCell));
    testCell  = testCell(~cellfun(@isempty, testCell));
    if isempty(trainCell) || isempty(testCell)
        warning('  No usable data for %s -- skipping.', tags{f});
        continue
    end

    % MATLAB does not allow {:} directly on a function-call result, so each
    % field is pulled into a temporary cell first, then concatenated.
    tmp = cellfun(@(s) s.Xseq, trainCell, 'UniformOutput', false);
    train.Xseq = cat(3, tmp{:});
    tmp = cellfun(@(s) s.Xmlp, trainCell, 'UniformOutput', false);
    train.Xmlp = vertcat(tmp{:});
    tmp = cellfun(@(s) s.y, trainCell, 'UniformOutput', false);
    train.y = vertcat(tmp{:});

    tmp = cellfun(@(s) s.Xseq, testCell, 'UniformOutput', false);
    test.Xseq = cat(3, tmp{:});
    tmp = cellfun(@(s) s.Xmlp, testCell, 'UniformOutput', false);
    test.Xmlp = vertcat(tmp{:});
    tmp = cellfun(@(s) s.y, testCell, 'UniformOutput', false);
    test.y = vertcat(tmp{:});
    tmp = cellfun(@(s) s.persist, testCell, 'UniformOutput', false);
    test.persist = vertcat(tmp{:});
    tmp = cellfun(@(s) s.rare, testCell, 'UniformOutput', false);
    test.rare = vertcat(tmp{:});
    clear tmp

    capV  = []; sidV = [];
    for i = 1:numel(testCell)
        m = numel(testCell{i}.y);
        capV = [capV; repmat(double(testCell{i}.cap), m, 1)];      %#ok<AGROW>
        sidV = [sidV; repmat(double(testCell{i}.siteIdx), m, 1)];  %#ok<AGROW>
    end
    test.cap     = capV;
    test.siteIdx = sidV;

    meta.tag       = tags{f};
    meta.file      = files{f};
    meta.sites     = sites;
    meta.seqLen    = seqLen;
    meta.nFeat     = nFeat;
    meta.nLags     = nLags;
    meta.nTrain    = numel(train.y);
    meta.nTest     = numel(test.y);
    meta.rareRate  = mean(test.rare);

    outFile = fullfile(cacheDir, sprintf('transfer_cache_%s.mat', tags{f}));
    save(outFile, 'train', 'test', 'meta', '-v7.3');

    fprintf('  %s: n_train=%d  n_test=%d  sites=%d  rare_rate=%.2f%%  (%.1f min)\n', ...
        tags{f}, meta.nTrain, meta.nTest, nSites, 100*meta.rareRate, toc(tStart)/60);
    fprintf('  Saved: %s\n\n', outFile);

    clear T train test meta trainCell testCell
end

fprintf('Stage A done. Now run phase6b_run_transfer_matrix.m\n');
