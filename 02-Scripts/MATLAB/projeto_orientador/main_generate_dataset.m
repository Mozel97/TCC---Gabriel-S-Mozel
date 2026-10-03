%% Generate the 20-DOF vehicle suspension-damage dataset
clear; clc;

projectRoot = fileparts(mfilename('fullpath'));
addpath(fullfile(projectRoot, 'src'));

cfg = defaultConfiguration(projectRoot);
manifest = generateDataset(cfg);

fprintf('\nDataset generated: %d CSV files in\n%s\n', height(manifest), cfg.datasetDir);

