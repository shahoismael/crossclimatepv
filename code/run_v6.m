function run_v6()
%RUN_V6  Final network run. Stop it at any time and start it again: finished work is kept.
here = fileparts(mfilename('fullpath')); cd(here);
P.data = crossclimatepv_config(); P.v6 = fullfile(P.data, 'v6');
P.s4 = fullfile(P.data, 'v4', 'sets'); P.s6 = fullfile(P.v6, 'sets'); P.p4 = fullfile(P.data, 'v4', 'pred');
P.cache = fullfile(P.data, 'transfer_cache'); P.res = fullfile(P.data, 'results');
diary(fullfile(P.v6, 'run_log_v6.txt')); c = onCleanup(@() diary('off')); %#ok<NASGU>
L = load(fullfile(P.cache, 'tuned_config.mat'), 'tuned'); T = L.tuned;
U = struct('mlp', struct('hidden', [16 8], 'reg', 0), 'lstm', struct('units', 32, 'lr', 1e-3, 'epochs', 10), ...
           'trans', struct('embed', 32, 'heads', 4, 'lr', 1e-4, 'epochs', 15));   % untuned settings, Control G
J = jobList(P, T, U);

ok = fullfile(P.v6, 'test_passed.txt');
if ~isfile(ok)
    P.out = fullfile(P.v6, 'smoke'); if exist(P.out, 'dir'); rmdir(P.out, 's'); end; mkdir(P.out);
    P.smoke = true; allJobs(P, J); fid = fopen(ok, 'w'); fprintf(fid, 'ok'); fclose(fid); rmdir(P.out, 's');
end
fprintf('\n*********************************************\n');
fprintf('***  TEST PASSED. YOU CAN LEAVE IT NOW    ***\n');
fprintf('*********************************************\n\n');

P.out = fullfile(P.v6, 'pred'); if ~exist(P.out, 'dir'); mkdir(P.out); end
P.smoke = false; bad = allJobs(P, J);
if bad == 0; fprintf('\n*** ALL FINISHED ***\n'); else; fprintf('\n*** FINISHED WITH ERRORS: %d. RUN THE SAME COMMAND AGAIN ***\n', bad); end
end

function J = jobList(P, T, U)
% One row per job: name | training sets ({} = use a saved network) | saved network files | settings | test sets | seeds
% Test names ending in ~ use the day-of-year inputs shifted by half a year (Control I).
A = {'DKASC','HKUST','Ausgrid','PVDAQ'}; F = {'DKASC','HKUST','PVDAQ'}; O = {'HKUST','Ausgrid','PVDAQ'};
S3 = [42 7 123]; S2 = [2024 99]; J = {};
ckT = fullfile(P.res, 'ckpt_tuned'); ckU = fullfile(P.res, 'ckpt');
m30 = {'m30_DKASC','m30_HKUST','c15_Ausgrid','m30_PVDAQ'};      % all archives at 30 min, one step
g = {'g180_DKASC','g180_HKUST','h180_Ausgrid','g180_PVDAQ'};    % all archives at 30 min, 180 min ahead
c15 = pre('c15_', A); h180 = pre('h180_', A); p1 = pre('p1_', A); p180 = pre('p180_', A);

% --- networks that already exist: new DKASC test records, season-aligned tests, 180 min tests from 30 min data
for i = 1:3
    x = O{i}; ck = fullfile(ckT, [x '_%s_%d.mat']); te = [{'c15_DKASC','m30_DKASC'}, flip2(c15, x)];
    if strcmp(x, 'Ausgrid'); te = [te, {'h30_DKASC'}, flip2(m30, x)]; end
    J(end+1,:) = {['c15_' x], {}, ck, T, te, S3}; %#ok<AGROW>
    J(end+1,:) = {['un_' x], {}, fullfile(ckU, [x '_%s_%d.mat']), U, {'c15_DKASC'}, S3}; %#ok<AGROW>
    J(end+1,:) = {['h60_' x], {}, fullfile(P.p4, ['net_h60_' x '_%s_%d.mat']), T, {'h60_DKASC'}, S3}; %#ok<AGROW>
    te = [{'h180_DKASC'}, flip2(h180, x)];
    if strcmp(x, 'Ausgrid'); te = [te, {'g180_DKASC','g180_HKUST','g180_PVDAQ'}, flip2(g, x)]; end
    J(end+1,:) = {['h180_' x], {}, fullfile(P.p4, ['net_h180_' x '_%s_%d.mat']), T, te, S3}; %#ok<AGROW>
    if ~strcmp(x, 'Ausgrid')
        J(end+1,:) = {['m30_' x], {}, fullfile(P.p4, ['net_m30_' x '_%s_%d.mat']), T, [{'m30_DKASC','c15_DKASC'}, flip2(m30, x)], S3}; %#ok<AGROW>
        J(end+1,:) = {['h30_' x], {}, fullfile(P.p4, ['net_h30_' x '_%s_%d.mat']), T, {'h30_DKASC'}, S3}; %#ok<AGROW>
    end
end
J(end+1,:) = {'c15_LOCO_DKASC', {}, fullfile(ckT, 'LOCO_DKASC_%s_%d.mat'), T, {'c15_DKASC'}, S3};

% --- new networks, most important first
D = 'DKASC';
J(end+1,:) = {'c15_DKASC', {'c15_DKASC'}, '', T, [c15, pre('m30_', F), flip2(c15, D)], S3};
J(end+1,:) = {'m30_DKASC', {'m30_DKASC'}, '', T, [m30, pre('c15_', F), flip2(m30, D)], S3};
J(end+1,:) = {'h180_DKASC', {'h180_DKASC'}, '', T, [h180, flip2(h180, D)], S3};
for i = 1:3; J(end+1,:) = {['g180_' F{i}], {['g180_' F{i}]}, '', T, [g, flip2(g, F{i})], S3}; end %#ok<AGROW>
for i = 1:4; J(end+1,:) = {['p180_' A{i}], p180(i), '', T, p180, S3}; end %#ok<AGROW>
for i = 1:4; J(end+1,:) = {['p1_' A{i}], p1(i), '', T, p1, S3}; end %#ok<AGROW>
for i = 1:4; J(end+1,:) = {['m30_LOCO_' A{i}], m30((1:4) ~= i), '', T, m30(i), S3}; end %#ok<AGROW>
for i = 2:4; J(end+1,:) = {['c15_LOCO_' A{i}], c15((1:4) ~= i), '', T, c15(i), S3}; end %#ok<AGROW>
J(end+1,:) = {'un_DKASC', {'c15_DKASC'}, '', U, c15, S3};
J(end+1,:) = {'h60_DKASC', {'h60_DKASC'}, '', T, pre('h60_', A), S3};
J(end+1,:) = {'h30_DKASC', {'h30_DKASC'}, '', T, [pre('h30_', F), {'c15_Ausgrid'}], S3};
for i = 1:4   % two more seeds for the main one-step comparison
    te = c15; if i == 3; te = [te, pre('m30_', F)]; end
    J(end+1,:) = {['c15_' A{i}], c15(i), '', T, te, S2}; %#ok<AGROW>
end
for i = 1:3; J(end+1,:) = {['m30_' F{i}], {['m30_' F{i}]}, '', T, m30, S2}; end %#ok<AGROW>
end

function y = pre(p, x)
y = cellfun(@(s) [p s], x, 'UniformOutput', false);
end

function y = flip2(te, src)
% test sets in the other hemisphere than the training archive, with shifted day of year
south = @(s) contains(s, 'DKASC') || contains(s, 'Ausgrid');
y = te(cellfun(@(s) south(s) ~= south(src), te)); y = cellfun(@(s) [s '~'], y, 'UniformOutput', false);
end

function bad = allJobs(P, J)
M = {'MLP','LSTM','Transformer'}; bad = 0; new = 0; t0 = tic; S = struct('name', '');
isNew = ~cellfun(@isempty, J(:,2)); n = 0;
for j = find(isNew)'; for s = J{j,6}; for m = 1:3; n = n + ~isfile(netFile(P, J{j,1}, M{m}, s)); end; end; end
if ~P.smoke; fprintf('Networks still to train: %d\n', n); end
for j = 1:size(J,1)
    tr = []; seeds = J{j,6}; if P.smoke; seeds = seeds(1); end
    for m = 1:3
        for s = seeds
            id = sprintf('%s_%s_%d', J{j,1}, M{m}, s); te = J{j,5};
            if P.smoke; small = te(~contains(te, 'Ausgrid')); if ~isempty(small); te = small([1 end]); te = te(1:1+(numel(small) > 1)); end; end
            done = cellfun(@(x) isfile(fullfile(P.out, [id '__' x '.mat'])), te); nf = netFile(P, J{j,1}, M{m}, s);
            if all(done) && (~isNew(j) || isfile(nf)); continue; end
            try
                if ~isNew(j)
                    fprintf('%s (saved network)\n', id); q = load(strrep(strrep(J{j,3}, '%s', M{m}), '%d', num2str(s)), 'net'); net = q.net;
                elseif isfile(nf)
                    q = load(nf, 'net'); net = q.net;
                else
                    left = ''; if new > 0; left = sprintf(', about %.1f h left', toc(t0)/3600/new*(n-new)); end
                    fprintf('[%d/%d] %s%s\n', new+1, n, id, left);
                    if isempty(tr); tr = getTrain(P, J{j,2}); end
                    net = trainOne(M{m}, tr, J{j,4}, s, P.smoke); safeSave(nf, struct('net', net)); new = new + 1;
                end
                for i = find(~done)
                    if ~strcmp(S.name, te{i}); S = getTest(P, te{i}); end
                    safeSave(fullfile(P.out, [id '__' te{i} '.mat']), struct('yp', single(predictOne(M{m}, net, S))));
                end
            catch ME
                if P.smoke; rethrow(ME); end
                bad = bad + 1; fprintf('FAILED %s: %s\n', id, ME.message);
            end
        end
    end
end
end

function f = netFile(P, name, model, seed)
f = fullfile(P.out, sprintf('net_%s_%s_%d.mat', name, model, seed));
end

function safeSave(f, s)
% written under a temporary name first, so that a stop during saving never leaves a broken file
tmp = fullfile(fileparts(f), 'unfinished.mat'); save(tmp, '-struct', 's'); movefile(tmp, f, 'f');
end

function f = setFile(P, name)
f = fullfile(P.s6, [name '.mat']); if ~isfile(f); f = fullfile(P.s4, [name '.mat']); end
end

function tr = getTrain(P, names)
Xs = cell(1, numel(names)); Xm = Xs; Y = Xs;
for i = 1:numel(names)
    if startsWith(names{i}, 'c15_') && ~endsWith(names{i}, 'DKASC')
        q = load(fullfile(P.cache, ['transfer_cache_' erase(names{i}, 'c15_') '.mat']), 'train');
        Xs{i} = single(q.train.Xseq); Xm{i} = single(q.train.Xmlp); Y{i} = single(q.train.y(:));
    else
        q = load(setFile(P, names{i}), 'trXs', 'trXm', 'trY'); Xs{i} = single(q.trXs); Xm{i} = single(q.trXm); Y{i} = single(q.trY(:));
    end
end
tr.trXs = cat(3, Xs{:}); tr.trXm = vertcat(Xm{:}); tr.trY = vertcat(Y{:});
end

function S = getTest(P, name)
S.name = name; shift = endsWith(name, '~'); if shift; name = name(1:end-1); end
if startsWith(name, 'c15_') && ~endsWith(name, 'DKASC')
    q = load(fullfile(P.cache, ['transfer_cache_' erase(name, 'c15_') '.mat']), 'test'); S.Xs = q.test.Xseq; S.Xm = q.test.Xmlp;
else
    q = load(setFile(P, name), 'teXs', 'teXm'); S.Xs = q.teXs; S.Xm = q.teXm;
end
if shift; S.Xs(:,4:5,:) = -S.Xs(:,4:5,:); S.Xm(:,7:8) = -S.Xm(:,7:8); end
end

function net = trainOne(model, tr, T, seed, smoke)
rng(seed); N = numel(tr.trY); use = 1:N;
if smoke; use = 1:500; elseif N > 100000; use = randperm(N, 100000); end
ep1 = T.lstm.epochs; ep2 = T.trans.epochs; if smoke; ep1 = 1; ep2 = 1; end
Y = double(tr.trY(use)); Y = Y(:);
switch model
    case 'MLP'
        net = fitnet(T.mlp.hidden, 'trainscg'); net.trainParam.showWindow = false;
        net.performParam.regularization = T.mlp.reg;
        net.divideParam.trainRatio = 0.85; net.divideParam.valRatio = 0.15; net.divideParam.testRatio = 0;
        net = train(net, double(tr.trXm(use,:))', Y');
    case 'LSTM'
        layers = [sequenceInputLayer(size(tr.trXs,2)); lstmLayer(T.lstm.units, 'OutputMode', 'last'); fullyConnectedLayer(16); reluLayer; fullyConnectedLayer(1)];
        net = trainnet(seq2cell(tr.trXs(:,:,use)), Y, layers, 'mse', opts(ep1, T.lstm.lr));
    case 'Transformer'
        e = T.trans.embed; g = layerGraph();
        g = addLayers(g, sequenceInputLayer(size(tr.trXs,2), 'Name', 'input')); g = addLayers(g, fullyConnectedLayer(e, 'Name', 'embed'));
        g = addLayers(g, positionEmbeddingLayer(e, 8, 'Name', 'posembed')); g = addLayers(g, additionLayer(2, 'Name', 'add1'));
        g = addLayers(g, selfAttentionLayer(T.trans.heads, e, 'Name', 'attn')); g = addLayers(g, layerNormalizationLayer('Name', 'norm1'));
        g = addLayers(g, lstmLayer(e, 'OutputMode', 'last', 'Name', 'readout')); g = addLayers(g, fullyConnectedLayer(16, 'Name', 'fc1'));
        g = addLayers(g, reluLayer('Name', 'relu2')); g = addLayers(g, fullyConnectedLayer(1, 'Name', 'fc_out'));
        C = {'input','embed'; 'embed','posembed'; 'embed','add1/in1'; 'posembed','add1/in2'; 'add1','attn'; 'attn','norm1'; 'norm1','readout'; 'readout','fc1'; 'fc1','relu2'; 'relu2','fc_out'};
        for i = 1:size(C,1); g = connectLayers(g, C{i,1}, C{i,2}); end
        net = trainnet(seq2cell(tr.trXs(:,:,use)), Y, dlnetwork(g), 'mse', opts(ep2, T.trans.lr));
end
end

function o = opts(ep, lr)
o = trainingOptions('adam', 'MaxEpochs', ep, 'MiniBatchSize', 256, 'InitialLearnRate', lr, 'Shuffle', 'every-epoch', 'Verbose', false);
end

function yp = predictOne(model, net, S)
if strcmp(model, 'MLP'); yp = double(net(double(S.Xm)'))'; return; end
N = size(S.Xs, 3); yp = zeros(N, 1);
for a = 1:100000:N
    b = min(a + 99999, N); yp(a:b) = double(minibatchpredict(net, seq2cell(S.Xs(:,:,a:b))));
end
end

function C = seq2cell(X)
N = size(X, 3); C = cell(1, N); for k = 1:N; C{k} = double(X(:,:,k)); end
end
