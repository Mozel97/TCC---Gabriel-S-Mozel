function cfg = defaultConfiguration(projectRoot)
%DEFAULTCONFIGURATION Central configuration for generation and training.

arguments
    projectRoot (1,1) string = string(fileparts(fileparts(mfilename('fullpath'))))
end

cfg.projectRoot = projectRoot;
cfg.datasetDir = fullfile(projectRoot, "dataset");
cfg.resultsDir = fullfile(projectRoot, "results");

cfg.speedsKmh = 20 +rand(1,15)*100;%20:10:110;
cfg.roadClasses = ["A", "B", "C", "D"];
cfg.suspensionFactors = 0.5 +rand(1,15)*0.5; %[1.0, 0.9, 0.8, 0.7, 0.6, 0.5]; 
cfg.damageFactors = cfg.suspensionFactors; %[0.9, 0.8, 0.7, 0.6, 0.5];
cfg.simulationTime = 20;          % seconds (same as Carro_biod.m)
cfg.roadSeed = 1;                 % reproducible paired road realizations
cfg.numSpectralLines = 500;

cfg.trainingFraction = 0.70;
cfg.randomSeed = 1;
cfg.numTrees = 100;
cfg.numMfcc = 20;
cfg.mfccWindowSeconds = 0.10;     % retained from computeFeatures.m
cfg.mfccOverlapFraction = 0.10;  % retained from computeFeatures.m
end

