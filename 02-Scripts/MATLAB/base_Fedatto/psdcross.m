function [p,f] = psdcross(a,b,nfft,fsamp,wndw,novlap)
% Estimates Power Spectral Density by periodogram method using fft() function
%% Usage: [p,f,oarms] = psdfft(y,nfft,fsamp,wndw,novlap)
%% Inputs:      
%y              Time history vector to analyze.
% nfft          Percentual value of the time history vector to separete in ensambles <0.5
% fsamp         Sample rate of data, used to normalize output and generate frequency vector.
% wndw          A non-zero value will apply a Hanning window of length nfft to each ensemble (requires hann.m below).
% novlap        Percentual overlap each ensemble,for example nfft=1024 with novlap=512 is a 0.5 overlap.
%% Outputs:
% p         Power spectral density in units of [y units]squared per [fsamp units], for example g^2/Hz.
% f         Frequency vector.
% oarms     Overall rms value, square root of area under f-p curve.
%% Reference: Numerical Recipes in C, Second Edition, Cambridge Press, pp 549- 556.
%% Code for hann.m:
%% function [w] = hann(n)
% w = 0.5*(1-cos((2*pi*[1:n])/(n+1)))';
if mod(round(length(a)*nfft),2)==0
    nfft=round(length(a)*nfft);
else
    nfft=round(length(a)*nfft)+1;
end
novlap=round(novlap*nfft);
% Make sure that input is a column vector
argc = size(a) ;
if (argc(1)==1); a = a' ;b=b'; end
% Calculate number of available ensembles
npts = length(a) ;
ensembles = floor((npts-nfft)/(nfft-novlap))+1 ;
% Initialize ensemble indexing variables
n1 = 1 ;
n2 = nfft ;
dn = nfft-novlap ;
% Initialize psd summation storage variable
arg_sum = zeros([nfft 1]) ;
% Main program loop
for k=1:ensembles
    arg_a = a(n1:n2) ; % Extract current ensemble points
    arg_a = arg_a - mean(arg_a) ; % Remove mean
    arg_b = b(n1:n2) ; % Extract current ensemble points
    arg_b = arg_b - mean(arg_b) ; % Remove mean
    if (wndw ~= 0)
        arg_a = arg_a.*hann(nfft) ; % Apply window if required
        arg_b = arg_b.*hann(nfft) ; % Apply window if required
    end
    arg_fft = fft(arg_a,nfft).*fft(arg_b,nfft) ; % FFT of ensemble
    arg_abs = abs(arg_fft) ; % Modulus squared of FFT
    arg_sum = arg_sum + arg_abs ; % Accumulate in summation variable
    n1 = n1+dn ; % Increment ensemble index variables
    n2 = n2+dn ;
end % End of main loop
arg_sum = arg_sum/ensembles ; % Average value of summed spectra
% Compute window function normalization factor
if (wndw ~= 0)
    wndw_sc = sum(hann(nfft).^2) ;
else
    wndw_sc = nfft ;
end
% Power spectrum is symmetric about Nyquist frequency, use lower half and
% multiply by 4. Then divide by 2 to convert peak^2 to rms^2. Thus scale
% factor is 2.
p = 2*arg_sum(1:nfft/2+1);
% Normalize to correct for window
p = p/wndw_sc ;
% Normalize spectral density for sampling units
p = p/fsamp ;
% Create frequency vector
df = fsamp/nfft ;
f = [0:df:fsamp/2]';
