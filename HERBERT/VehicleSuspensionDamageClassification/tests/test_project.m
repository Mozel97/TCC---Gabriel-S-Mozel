function tests = test_project
tests = functiontests(localfunctions);
end

function testOneSimulation(testCase)
root = fileparts(fileparts(mfilename('fullpath')));
addpath(fullfile(root,'src'));
cfg = defaultConfiguration(root);
cfg.simulationTime = 0.5;
cfg.numSpectralLines = 50;
result = simulateVehicle20DOF(20,"A",0.9,cfg);
verifyEqual(testCase,numel(result.time),numel(result.seatAcceleration));
verifyTrue(testCase,all(isfinite(result.seatAcceleration)));
verifyGreaterThan(testCase,std(result.seatAcceleration),0);
end

function testFeatureDimension(testCase)
root = fileparts(fileparts(mfilename('fullpath')));
addpath(fullfile(root,'src'));
cfg = defaultConfiguration(root);
fs = 500;
t = (0:1/fs:2)';
x = sin(2*pi*8*t)+0.2*sin(2*pi*23*t);
f = computeMfccFeatures(x,fs,cfg);
verifyEqual(testCase,numel(f),4*cfg.numMfcc);
verifyTrue(testCase,all(isfinite(f)));
end

