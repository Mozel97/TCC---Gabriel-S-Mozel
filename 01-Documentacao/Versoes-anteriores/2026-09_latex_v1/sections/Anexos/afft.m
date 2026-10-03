function [ff,f] = afft(y,nfft,fsamp,wndw,novlap)
% Estimates average fft() function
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
if mod(round(length(y)*nfft),2)==0
    nfft=round(length(y)*nfft);
else
    nfft=round(length(y)*nfft)+1;
end
novlap=round(novlap*nfft);
% Make sure that input is a column vector
argc = size(y) ;
if (argc(1)==1); y = y' ; end
% Calculate number of available ensembles
npts = length(y) ;
ensembles = floor((npts-nfft)/(nfft-novlap))+1 ;
% Initialize ensemble indexing variables
n1 = 1 ;
n2 = nfft ;
dn = nfft-novlap ;
% Initialize psd summation storage variable
arg_sum = zeros([nfft 1]) ;
% Main program loop
for k=1:ensembles
    arg_y = y(n1:n2) ; % Extract current ensemble points
    arg_y = arg_y - mean(arg_y) ; % Remove mean
    if (wndw ~= 0)
        arg_y = arg_y.*hann(nfft) ; % Apply window if required
    end
    arg_fft = fft(arg_y,nfft); % FFT of ensemble
    arg_abs = abs(arg_fft) ; % Modulus squared of FFT
    arg_sum = arg_sum + arg_abs ; % Accumulate in summation variable
    n1 = n1+dn ; % Increment ensemble index variables
    n2 = n2+dn ;
end % End of main loop
arg_sum = arg_sum/ensembles ; % Average value of summed spectra
% Compute window function normalization factor
if (wndw ~= 0)
    wndw_sc = sum(hann(nfft)) ;
else
    wndw_sc = nfft ;
end

ff=2*arg_sum(1:nfft/2+1)/wndw_sc;
% Create frequency vector
df = fsamp/nfft ;
f = [0:df:fsamp/2]';


% % Criação do sinal
% fs=500;      % Frequência de amostragem
% T=1/fsamp;      % Período da amostra
% L=1000;      % Comprimento do sinal
% t=(0:L-1)*T; % Vetor tempo
% % Soma de duas sinosóides de 20 Hz e 80 Hz + 3 de média
% y=3+sin(2*pi*20*t)+sin(2*pi*80*t);
% % y=y+2*randn(size(t)); % Adicionar "ruído" ao sinal
% %Aplicação da transformada de Fourier
% n=length(y);
% Y=fft(y)/n; % Transformada de Fourier
% ff=2*abs(Y(1:n/2+1));
% f=fsamp/2*linspace(0,1,n/2+1); % Frequência Espectral
% plot(f,ff);
% xlabel('Frequência (Hz)');
% ylabel('Amplitude  (m) ');