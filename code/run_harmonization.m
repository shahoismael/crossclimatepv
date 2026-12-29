%% run_harmonization.m
% Imports the HKUST archive, brings it to the common columns and averages it to
% 15 min. The other three archives are imported by the Python scripts import_*.py.
%
% Common schema columns:
%   Timestamp, Power_kW, Irradiance_Wm2, Temp_C, Humidity_pct, Wind_ms,
%   Site_ID, Climate_Zone
% Columns that an archive does not provide are filled with NaN.

clear; clc;

baseDir = crossclimatepv_config();   % resolves CROSSCLIMATEPV_DATA, else <repo>/data
outDir  = fullfile(baseDir, 'harmonized');
if ~exist(outDir, 'dir'); mkdir(outDir); end

commonCols = {'Timestamp','Power_kW','Irradiance_Wm2','Temp_C','Humidity_pct','Wind_ms','Site_ID','Climate_Zone'};

%% Dataset 2: HKUST
fprintf('--- Dataset 2: HKUST ---\n');
T2 = import_2_HKUST(fullfile(baseDir, '2_HKUST_Rooftop_HK'));
T2 = padToCommonSchema(T2, commonCols);
writetable(T2, fullfile(outDir, 'dataset2_HKUST_raw_harmonized.csv'));
% Multiple sites share timestamps -- retime per site to avoid mixing stations
T2r = retimePerSite(T2, minutes(15));
writetable(T2r, fullfile(outDir, 'dataset2_HKUST_15min.csv'));
fprintf('  -> %d rows written (15-min, per-site)\n', height(T2r));

fprintf('\nDone. Harmonized files written to: %s\n', outDir);

%% ---- Helper functions ----

function T = padToCommonSchema(T, commonCols)
    % Ensure T has every common-schema column, filling missing ones with NaN
    % (or <missing> for string columns), in a fixed column order.
    for i = 1:numel(commonCols)
        c = commonCols{i};
        if ~ismember(c, T.Properties.VariableNames)
            if strcmp(c, 'Site_ID') || strcmp(c, 'Climate_Zone')
                T.(c) = repmat("", height(T), 1);
            else
                T.(c) = NaN(height(T), 1);
            end
        end
    end
    T = T(:, commonCols);
end

function Tout = retimePerSite(T, step)
    % Retime a long-format multi-site table (Timestamp, ..., Site_ID) to a
    % fixed time step WITHIN each site separately, then recombine, so
    % different stations' timestamps never get averaged together.
    sites = unique(T.Site_ID);
    parts = cell(numel(sites), 1);
    for i = 1:numel(sites)
        Tsite = T(T.Site_ID == sites(i), :);
        Tsite = sortrows(Tsite, 'Timestamp');
        [~, ia] = unique(Tsite.Timestamp);
        Tsite = Tsite(ia, :); % drop any remaining duplicate timestamps
        numericCols = varfun(@isnumeric, Tsite, 'OutputFormat', 'uniform');
        numericColNames = Tsite.Properties.VariableNames(numericCols);
        Tt = table2timetable(Tsite(:, ['Timestamp', numericColNames]), 'RowTimes', 'Timestamp');
        Tr = retime(Tt, 'regular', 'mean', 'TimeStep', step);
        Tr = timetable2table(Tr);
        Tr.Site_ID = repmat(sites(i), height(Tr), 1);
        parts{i} = Tr;
    end
    Tout = vertcat(parts{:});
end
