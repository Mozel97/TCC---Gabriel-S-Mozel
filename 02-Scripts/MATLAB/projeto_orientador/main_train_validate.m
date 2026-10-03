%% Train and validate the five-class MFCC + Random Forest classifier
clear; close all; clc;

projectRoot = fileparts(mfilename('fullpath'));
addpath(fullfile(projectRoot, 'src'));

cfg = defaultConfiguration(projectRoot);
results = trainValidateClassifier(cfg);

fprintf('\nValidation accuracy: %.2f %%\n', 100 * results.accuracy);
disp(results.metricsPerClass);

