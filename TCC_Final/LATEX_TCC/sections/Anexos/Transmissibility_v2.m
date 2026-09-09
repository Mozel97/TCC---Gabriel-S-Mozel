function Transmissibility_v2(xfile1, yfile1, zfile1,xfile2, yfile2, zfile2)
% Program for Whole Body Vibration evaluation (Arms, VDV, Dose)
% ex. Transmissibility('','aax1','aay1', 'aaz1','aax2','aay2', 'aaz2')
% Transmissibility('','ax_2','ay_2', 'az_2','ax_1','ay_1', 'az_1')
% path - path for the files
% xfile1, yfile1,zfile1 - INPUT file names for the measured three axis vibration (time x acceleration)
% xfile2, yfile2,zfile2 - OUTPUT file names for the measured three axis vibration (time x acceleration)
% Reading vibration values one axis at time
% close all; 
%% Axis x
if ~isempty(xfile1)
    atemp=xfile1;
    %Pre-allocating arrays and vectors
    n=size(atemp,1);time=zeros(n,1);ax=zeros(n,1);
    %Separation of input time data and measurement data
    time=atemp(:,1); ax=atemp(:,2)-mean(atemp(:,2));fs=round(1.0/(time(2)-time(1)));Tx=time(n,1);
    axrms=rms(ax-mean(ax));
    %Plot and print results
%     figure;
%     plot(time',ax');grid on;
%     xlabel('time (s)');ylabel(strcat('a_x acceleration (m/s²)'));
%     title(['a_{x1} from file ',xfile1,'.txt',' f_s=',num2str(fs,'%4.1f'),'  rms(a_x)=',num2str(axrms,'%4.3f'),'(m/s²)']);
%     legend(['a_{x1} (m/s²)']);
    %
    aax1=ax;
%     clear atemp;clear time; clear ax;
end
%% Y axis file
if ~isempty(yfile1)
    %Axis y
    atemp=yfile1;
    %Pre-allocating arrays and vectors
    n=size(atemp,1);time=zeros(n,1);ay=zeros(n,1);
    %Separation of input time data and measurement data
    time=atemp(:,1); ay=atemp(:,2)-mean(atemp(:,2));fs=round(1.0/(time(2)-time(1)));Ty=time(n,1);
    ayrms=rms(ay-mean(ay));
    %Plot and print results
%     figure;
%     plot(time',ay');grid on;
%     xlabel('time (s)');ylabel(strcat('a_y acceleration (m/s²)'));
%     title(['a_{y1} from file ',yfile1,'.txt',' fs=',num2str(fs,'%4.1f'),'  rms(a_y)=',num2str(ayrms,'%4.3f'),'(m/s²)']);
%     legend(['a_{y1} (m/s²)']);
    %
    aay1=ay;
%     clear atemp;clear time; clear ay;
end
%% Z axis file
if ~isempty(zfile1)
    %Axis z
    atemp=zfile1;
    %Pre-allocating arrays and vectors
    n=size(atemp,1);time=zeros(n,1);az=zeros(n,1);
    %Separation of input time data and measurement data
    time=atemp(:,1); az=atemp(:,2)-mean(atemp(:,2));fs=round(1.0/(time(2)-time(1)));Tz=time(n,1);
    azrms=rms(az-mean(az));
    %Plot and print results
%     figure;
%     plot(time',az');grid on;
%     xlabel('time (s)');ylabel(strcat('a_z acceleration (m/s²)'));
%     title(['a_{z1} from file ',zfile1,'.txt',' fs=',num2str(fs,'%4.1f'),'  rms(a_z)=',num2str(azrms,'%4.3f'),'(m/s²)']);
%     legend(['a_{z1} (m/s²)']);
    %
    aaz1=az;
%     clear atemp;clear time; clear az;
end
%% Axis x2
if ~isempty(xfile2)
    atemp=xfile2;
    %Pre-allocating arrays and vectors
    n=size(atemp,1);time=zeros(n,1);ax=zeros(n,1);
    %Separation of input time data and measurement data
    time=atemp(:,1); ax=atemp(:,2)-mean(atemp(:,2));fs=round(1.0/(time(2)-time(1)));Tx=time(n,1);
    axrms=rms(ax-mean(ax));
    %Plot and print results
%     figure;
%     plot(time',ax');grid on;
%     xlabel('time (s)');ylabel(strcat('a_x acceleration (m/s²)'));
%     title(['a_{x2} from file ',xfile2,'.txt',' f_s=',num2str(fs,'%4.1f'),'  rms(a_x)=',num2str(axrms,'%4.3f'),'(m/s²)']);
%     legend(['a_{x2} (m/s²)']);
    %
    aax2=ax;
%     clear atemp;clear time; clear ax;
end
%% Y axis file
if ~isempty(yfile2)
    %Axis y
    atemp=yfile2;
    %Pre-allocating arrays and vectors
    n=size(atemp,1);time=zeros(n,1);ay=zeros(n,1);
    %Separation of input time data and measurement data
    time=atemp(:,1); ay=atemp(:,2)-mean(atemp(:,2));fs=round(1.0/(time(2)-time(1)));Ty=time(n,1);
    ayrms=rms(ay-mean(ay));
    %Plot and print results
%     figure;
%     plot(time',ay');grid on;
%     xlabel('time (s)');ylabel(strcat('a_y acceleration (m/s²)'));
%     title(['a_{y2} from file ',yfile2,'.txt',' fs=',num2str(fs,'%4.1f'),'  rms(a_y)=',num2str(ayrms,'%4.3f'),'(m/s²)']);
%     legend(['a_{y2} (m/s²)']);
    %
    aay2=ay;
%     clear atemp;clear time; clear ay;
end
%% Z2 axis file
if ~isempty(zfile2)
    %Axis z
    atemp=zfile2;
    %Pre-allocating arrays and vectors
    n=size(atemp,1);time=zeros(n,1);az=zeros(n,1);
    %Separation of input time data and measurement data
    time=atemp(:,1); az=atemp(:,2)-mean(atemp(:,2));fs=round(1.0/(time(2)-time(1)));Tz=time(n,1);
    azrms=rms(az-mean(az));
    %Plot and print results
%     figure;
%     plot(time',az');grid on;
%     xlabel('time (s)');ylabel(strcat('a_z acceleration (m/s²)'));
%     title(['a_{z2} from file ',zfile2,'.txt',' fs=',num2str(fs,'%4.1f'),'  rms(a_z)=',num2str(azrms,'%4.3f'),'(m/s²)']);
%     legend(['a_{z2} (m/s²)']);
    %
    aaz2=az;
%     clear atemp;clear time; clear az;
end

%% Plotting FFT of original signals (averaged over windows of time) *** 1 ***
% nfft=0.1;window=round(0.5*length(time(:,1)));noverlap=round(0.5*window);
nfft=0.3;noverlap=0.8;
[ffawx1,fx] = afft(aax1,nfft,fs,1,noverlap);[ffawy1,fy] = afft(aay1,nfft,fs,1,noverlap);[ffawz1,fz] = afft(aaz1,nfft,fs,1,noverlap);
% figure;plot(fx,ffawx1,fy,ffawy1,fz,ffawz1);xlabel('Frequency [Hz]');ylabel('FFT [m/s²]');grid on;legend('a_{x1}','a_{y1}','a_{z1}');xlim([1,60]);
%
% Plotting PSD of original signals
[pawx1,fawx1,axrms1] = psdfft(aax1,nfft,fs,1,noverlap);[pawy1,fawy1,ayrms1] = psdfft(aay1,nfft,fs,1,noverlap);[pawz1,fawz1,azrms1] = psdfft(aaz1,nfft,fs,1,noverlap);
% figure;semilogy(fawx1,pawx1,fawy1,pawy1,fawz1,pawz1);xlabel('Frequency [Hz]');ylabel('PSD [(m/s²)²/Hz]');grid on;legend('PSD a_{x1}','PSD a_{y1}','PSD a_{z1}');xlim([1,60]);
% 
fprintf('First Signal rms values by the integration of the PSD\n')
fprintf('axrms1=%5.4e\n',axrms1); fprintf('ayrms1=%5.4e\n',ayrms1); fprintf('azrms1=%5.4e\n',azrms1);

% Plotting FFT of original signals (averaged over windows of time) *** 2 ***
[ffawx2,fx] = afft(aax2,nfft,fs,1,noverlap);[ffawy2,fy] = afft(aay2,nfft,fs,1,noverlap);[ffawz2,fz] = afft(aaz2,nfft,fs,1,noverlap);
% figure;semilogy(fx,ffawx2,fy,ffawy2,fz,ffawz2);xlabel('Frequency [Hz]');ylabel('FFT [m/s²]');
% grid on;legend('a_{x2}','a_{y2}','a_{z2}');
% figure;plot(fx,ffawx2,fy,ffawy2,fz,ffawz2);xlabel('Frequency [Hz]');ylabel('FFT [m/s²]');
% grid on;legend('a_{x2}','a_{y2}','a_{z2}');
% xlim([1,60]);
% Plotting PSD of original signals
[pawx2,fawx2,axrms2] = psdfft(aax2,nfft,fs,1,noverlap);[pawy2,fawy2,ayrms2] = psdfft(aay2,nfft,fs,1,noverlap);[pawz2,fawz2,azrms2] = psdfft(aaz2,nfft,fs,1,noverlap);
% figure;semilogy(fawx2,pawx2,fawy2,pawy2,fawz2,pawz2);xlabel('Frequency [Hz]');ylabel('PSD [(m/s²)²/Hz]');grid on;legend('PSD a_{x2}','PSD a_{y2}','PSD a_{z2}');xlim([1,60]);
% 
fprintf('Second Signal rms values by the integration of the PSD\n');
fprintf('axrms2=%5.4e\n',axrms2); fprintf('ayrms2=%5.4e\n',ayrms2); fprintf('azrms2=%5.4e\n',azrms2);

%% Plotting Transmissibility of signals
figure;
subplot(3,1,1),plot(fawx2,pawx2./pawx1,'-k');xlabel('Frequency [Hz]');ylabel('Transmissibility');grid on;
xlim([0,30]);grid minor, grid on;
title('Transmissibility x axis')

subplot(3,1,2),plot(fawx2,pawy2./pawy1,'-k');xlabel('Frequency [Hz]');ylabel('Transmissibility');grid on;
xlim([0,30]);grid minor, grid on;
title('Transmissibility y axis')

subplot(3,1,3),plot(fawx2,pawz2./pawz1,'-k');xlabel('Frequency [Hz]');ylabel('Transmissibility');grid on;
xlim([0,30]);grid minor, grid on;
title('Transmissibility z axis')

%PSD cross
[pcx2x1,fcx2] = psdcross(aax2,aax1,nfft,fs,1,noverlap);
[pcy2y1,fcy2] = psdcross(aay2,aay1,nfft,fs,1,noverlap);
[pcz2z1,fcz2] = psdcross(aaz2,aaz1,nfft,fs,1,noverlap);

% figure;%Coherence functions 
% subplot(3,1,1),semilogy(fcx2,(abs(pcx2x1).^2)./(pawx2.*pawx1));xlabel('Frequency [Hz]');ylabel('Coherence \gamma');grid on;
% title('Coherence x axis')
% axis([1,80,0,1])

% subplot(3,1,2),semilogy(fcx2,(abs(pcy2y1).^2./(pawy2.*pawy1)));xlabel('Frequency [Hz]');ylabel('Coherence \gamma');grid on;
% axis([1,80,0,1])
% title('Coherence y axis')

% subplot(3,1,3),semilogy(fcx2,(abs(pcz2z1).^2./(pawz2.*pawz1)));xlabel('Frequency [Hz]');ylabel('Coherence \gamma');grid on;
% axis([1,80,0,1])
% title('Coherence z axis')

return

