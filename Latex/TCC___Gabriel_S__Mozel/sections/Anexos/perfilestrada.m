%--------------------------------------------------------------------------
% GERAÇÃO DO SINAL DOS DESLOCAMENTOS NO TEMPO
function [Ub]=perfilestrada(vel,ww,no0,Gn0,nls,tdef,T,np,wmin,wmax)
    s=rng;rng('default');
    ctf=0.2;%Cut-off frequency (1/m) 
    w=linspace(wmin,wmax,nls)';deltaw=(wmax-wmin)/nls;
    f=(linspace(wmin/(2*pi),wmax/(2*pi),nls))';
    deltat=T/np;z=1*sqrt(-1);
    nmin=wmin/(2*pi*vel);nmax=wmax/(2*pi*vel);fmax=vel*nmax;dt=(1/(10*fmax));fs=1/dt; 
    Ub=zeros(4,np);Gw=zeros(1,nls);Gw1=zeros(1,nls);Gw2=zeros(1,nls);Gw3=zeros(1,nls);Gw4=zeros(1,nls);
    pontosextras=floor(tdef/deltat); 
    for k=1:nls %laço das frequencias
        no=w(k)/(2*pi*vel);         %número de onda
        Gn=Gn0*((no/no0))^(-ww);    %valor de Gn
        gamma=((ctf^2)/(ctf^2+(f(k)/vel).^2));
        Gw(k)=Gn*(1.0/(2.0*pi*vel));        %Primeira trilha
        Gwc(k)=gamma.*Gw(k);                %Trilha correlacionada ao lado
        Gwt(k)=Gw(k)*exp(z*w(k)*tdef);     %Strilha defasada pela distancia
        Gwct(k)=gamma.*Gwt(k);
        Gw1(k)=Gw(k);                       %Front Left
        Gw2(k)=Gwt(k);                      %Rear Left  
        Gw3(k)=Gwc(k);                      %Front Rigth
        Gw4(k)=Gwc(k)*exp(z*w(k)*tdef);     %Rear Rigth
    end
    phase=2.0*pi*rand(nls,2);
    t=linspace(0,T,np+pontosextras);
    %Versão Otimizada do Laço de geração de pista 
    n=np+pontosextras;
    trilha(:,1)=sum(repmat(sqrt(abs(Gw')*deltaw),1,n).*sin((w*t)+repmat(phase(:,1),1,n)),1)';
    trilha(:,2)=sum(repmat(sqrt(abs((Gw-Gwc)')*deltaw),1,n).*sin((w*t)+repmat(phase(:,1),1,n)),1)' + sum( repmat(sqrt(abs(Gwc')*deltaw),1,n).*sin((w*t)+repmat(phase(:,2),1,n)),1)';

    Ub(1,:)=trilha(pontosextras+1:pontosextras+np,1);       %Trilha do pneu dianteiro esquerdo
    Ub(2,:)=trilha(1:np,1);                                 %Trilha do pneu traseiro  esquerdo
    Ub(3,:)=trilha(pontosextras+1:pontosextras+np,2);       %Trilha do pneu dianteiro direito
    Ub(4,:)=trilha(1:np,2);                                 %Trilha do pneu traseiro  direito
    
    %Standard graph for road profile
    %Densidade Espectral unicaudal pelo periodograma
    df=1/(t(np));
    nfft=round(np/2+1);window=round(0.1*length(Ub(1,:)));noverlap=round(0.5*window);
    [hh ff]=pwelch(Ub(1,:),window,noverlap,nfft,fs,'onesided');
    hh=(2*hh.*df*(np/2+1)/nfft);
    nesp2=ff./vel; hh=(vel/df)*(hh);
    nesp=linspace(nmin,nmax,np/2+1); nesp=nesp';      %número de onda conforme a velocidade do veículo
    Gn=Gn0*(nesp.*(1/no0)).^(-ww);
    i=find(nesp2>nmin,1,'first');j=find(nesp2>nmax,1,'first');
    nespn=logspace(log(0.004),1,50); nespn=nespn';      %número de onda conforme a velocidade do veículo
    GnA=(4^(1+1))*10^-6*(nespn.*(1/no0)).^(-ww);
    GnB=(4^(2+1))*10^-6*(nespn.*(1/no0)).^(-ww);
    GnC=(4^(3+1))*10^-6*(nespn.*(1/no0)).^(-ww);
    GnD=(4^(4+1))*10^-6*(nespn.*(1/no0)).^(-ww);
    GnE=(4^(5+1))*10^-6*(nespn.*(1/no0)).^(-ww);
    GnF=(4^(6+1))*10^-6*(nespn.*(1/no0)).^(-ww);
    GnG=(4^(7+1))*10^-6*(nespn.*(1/no0)).^(-ww);
    GnH=(4^(8+1))*10^-6*(nespn.*(1/no0)).^(-ww);

    loglog(nespn,GnA,'k','LineWidth',2);hold on;
    loglog(nespn,GnB,'k','LineWidth',2);
    loglog(nespn,GnC,'k','LineWidth',2);
    loglog(nespn,GnD,'k','LineWidth',2);
    loglog(nespn,GnE,'k','LineWidth',2);
    loglog(nespn,GnF,'k','LineWidth',2);
    loglog(nespn,GnG,'k','LineWidth',2);
    loglog(nespn,GnH,'k','LineWidth',2);
    loglog(nesp2(i:j),hh(i:j),'b','LineWidth',2);

    title('Road Class');xlabel('Spatial Frequency \itn\rm [cycles/m]');ylabel('\itGn\rm(\itn\rm) Displacement Power Spectral Density  [m³]');  
    grid on;% grid minor;
    ylim([1E-8 1.1]);xlim([0.005 10]);
    text(10^(nespn(length(nespn)/2)),0.000012*(GnA(length(nespn)/2)),'\bfA');
    text(10^(nespn(length(nespn)/2)),0.000012*(GnB(length(nespn)/2)),'\bfB');
    text(10^(nespn(length(nespn)/2)),0.000012*(GnC(length(nespn)/2)),'\bfC');
    text(10^(nespn(length(nespn)/2)),0.000012*(GnD(length(nespn)/2)),'\bfD');
    text(10^(nespn(length(nespn)/2)),0.000012*(GnE(length(nespn)/2)),'\bfE');
    text(10^(nespn(length(nespn)/2)),0.000012*(GnF(length(nespn)/2)),'\bfF');
    text(10^(nespn(length(nespn)/2)),0.000012*(GnG(length(nespn)/2)),'\bfG');
    text(10^(nespn(length(nespn)/2)),0.000012*(GnH(length(nespn)/2)),'\bfH');
    hold on;
    set(gca, 'XColor', [0.05 0.05 0.05]);
    %----
    rng(s);
end