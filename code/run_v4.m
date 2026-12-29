function run_v4()
%RUN_V4  Last neural-network run. Safe to stop and start again.
%  1 predictions of the networks already trained   2 networks trained on 30 min data
%  3 networks for 30, 60 and 180 min horizons      All predictions are saved.
here = fileparts(mfilename('fullpath')); cd(here);
P.data = crossclimatepv_config(); P.v4 = fullfile(P.data, 'v4');
P.sets = fullfile(P.v4, 'sets'); P.cache = fullfile(P.data, 'transfer_cache');
P.ck = fullfile(P.data, 'results', 'ckpt_tuned');
diary(fullfile(P.v4, 'run_log_v4.txt')); c = onCleanup(@() diary('off')); %#ok<NASGU>
L = load(fullfile(P.cache, 'tuned_config.mat'), 'tuned'); T = L.tuned;

% quick test of every step
P.out = fullfile(P.v4, 'smoke'); if exist(P.out, 'dir'); rmdir(P.out, 's'); end; mkdir(P.out);
P.smoke = true; allJobs(P, T);
fprintf('\n*********************************************\n');
fprintf('***  TEST PASSED. YOU CAN LEAVE IT NOW    ***\n');
fprintf('*********************************************\n\n');

P.out = fullfile(P.v4, 'pred'); if ~exist(P.out, 'dir'); mkdir(P.out); end
P.smoke = false; bad = allJobs(P, T);
if bad == 0; fprintf('\n*** ALL FINISHED ***\n'); else; fprintf('\n*** FINISHED WITH ERRORS: %d ***\n', bad); end
end

function bad = allJobs(P, T)
A = {'DKASC','HKUST','Ausgrid','PVDAQ'}; F = {'DKASC','HKUST','PVDAQ'};
M = {'MLP','LSTM','Transformer'}; seeds = [42 7 123]; bad = 0;
if P.smoke; seeds = 42; end
pre = @(p, x) cellfun(@(s) [p s], x, 'UniformOutput', false);
J = {};   % {training set or saved network, test sets}
for i = 1:4
    te = [pre('c15_', A), pre('m30_', F)];
    if strcmp(A{i}, 'Ausgrid'); te = [te, pre('h30_', F)]; end
    J(end+1,:) = {['saved_' A{i}], te}; %#ok<AGROW>
    J(end+1,:) = {['saved_LOCO_' A{i}], {['c15_' A{i}]}}; %#ok<AGROW>
end
for i = 1:3; J(end+1,:) = {['m30_' F{i}], [pre('m30_', F), pre('c15_', A)]}; end %#ok<AGROW>
for i = 1:3; J(end+1,:) = {['h30_' F{i}], [pre('h30_', F), {'c15_Ausgrid'}]}; end %#ok<AGROW>
for h = {'h60_','h180_'}
    for i = 1:4; J(end+1,:) = {[h{1} A{i}], pre(h{1}, A)}; end %#ok<AGROW>
end
if P.smoke; J = J([1 2 9 12 15], :); end
n = size(J,1) * numel(M) * numel(seeds); k = 0; t0 = tic; S = struct('name', '');
for j = 1:size(J,1)
    tr = [];
    for m = 1:numel(M)
        for s = seeds
            k = k + 1; id = sprintf('%s_%s_%d', J{j,1}, M{m}, s); te = J{j,2};
            if P.smoke; te = te(~contains(te, 'Ausgrid')); te = te(1:min(2, numel(te))); if isempty(te); te = J{j,2}(1); end; end
            done = cellfun(@(x) isfile(fullfile(P.out, [id '__' x '.mat'])), te);
            if all(done); continue; end
            fprintf('[%d/%d] %s (%.0f min so far)\n', k, n, id, toc(t0)/60);
            try
                if startsWith(J{j,1}, 'saved_')
                    q = load(fullfile(P.ck, [erase(J{j,1}, 'saved_') sprintf('_%s_%d.mat', M{m}, s)]), 'net'); net = q.net;
                else
                    nf = fullfile(P.out, ['net_' id '.mat']);
                    if isfile(nf); q = load(nf, 'net'); net = q.net;
                    else
                        if isempty(tr); tr = load(fullfile(P.sets, [J{j,1} '.mat']), 'trXs', 'trXm', 'trY'); end
                        net = trainOne(M{m}, tr, T, s, P.smoke); save(nf, 'net');
                    end
                end
                for x = find(~done)
                    if ~strcmp(S.name, te{x}); S = getTest(P, te{x}); end
                    yp = single(predictOne(M{m}, net, S)); %#ok<NASGU>
                    save(fullfile(P.out, [id '__' te{x} '.mat']), 'yp');
                end
            catch ME
                if P.smoke; rethrow(ME); end
                bad = bad + 1; fprintf('FAILED %s: %s\n', id, ME.message);
            end
        end
    end
end
end

function S = getTest(P, name)
S.name = name;
if startsWith(name, 'c15_')
    q = load(fullfile(P.cache, ['transfer_cache_' erase(name, 'c15_') '.mat']), 'test'); S.Xs = q.test.Xseq; S.Xm = q.test.Xmlp;
else
    q = load(fullfile(P.sets, [name '.mat']), 'teXs', 'teXm'); S.Xs = q.teXs; S.Xm = q.teXm;
end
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
        layers = [sequenceInputLayer(5); lstmLayer(T.lstm.units, 'OutputMode', 'last'); fullyConnectedLayer(16); reluLayer; fullyConnectedLayer(1)];
        net = trainnet(seq2cell(tr.trXs(:,:,use)), Y, layers, 'mse', opts(ep1, T.lstm.lr));
    case 'Transformer'
        e = T.trans.embed; g = layerGraph();
        g = addLayers(g, sequenceInputLayer(5, 'Name', 'input')); g = addLayers(g, fullyConnectedLayer(e, 'Name', 'embed'));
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
