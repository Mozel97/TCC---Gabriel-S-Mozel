function features = computeMfccFeatures(acceleration, sampleRate, cfg)
%COMPUTEMFCCFEATURES Fixed-length MFCC descriptor for an acceleration CSV.
% Based on CM-master - Mod/computeFeatures.m. Temporal summary statistics
% replace flattening so signals acquired at different sample rates remain valid.

signal = double(acceleration(:));
signal = signal - mean(signal, 'omitnan');
scale = max(abs(signal));
if ~isfinite(scale) || scale == 0
    error('The acceleration signal is empty, non-finite, or constant.');
end
signal = signal/scale;

windowLength = max(16, round(cfg.mfccWindowSeconds*sampleRate));
windowLength = min(windowLength, numel(signal));
overlapLength = min(windowLength-1, round(cfg.mfccOverlapFraction*windowLength));
% MATLAB's audio-oriented defaults assume a much higher sample rate. Vehicle
% signals here range from about 278 to 1389 Hz, so build a valid filter bank
% over their complete Nyquist interval.
melMax = 2595*log10(1+(sampleRate/2)/700);
melEdges = linspace(0,melMax,cfg.numMfcc+3);
bandEdges = 700*(10.^(melEdges/2595)-1);
coefficients = mfcc(signal, sampleRate, ...
    'Window', hamming(windowLength, 'periodic'), ...
    'OverlapLength', overlapLength, 'NumCoeffs', cfg.numMfcc, ...
    'BandEdges', bandEdges, 'LogEnergy', 'ignore');

delta = diff(coefficients,1,1);
if isempty(delta), delta = zeros(1,size(coefficients,2)); end
features = [mean(coefficients,1), std(coefficients,0,1), ...
            mean(delta,1), std(delta,0,1)];
features(~isfinite(features)) = 0;
end
