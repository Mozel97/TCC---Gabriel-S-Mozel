%--------------------------------------------------------------------------
%Full car vertical dynamics vehicle with driver biodynamic body (20 DOF)
%--------------------------------------------------------------------------
clc;
clear all; close all;
iflag=1;
rng(1);          %Fixando a semente do gerador de números aleatórios
n=8+12;          %Número de Graus de Liberdade do Modelo Completo
T=30;            %Tempo de simulação [s]
vel=40/3.6;      %Velocidade do veículo [m/s]
%--------------------------------------------------------------------------
%Suspension mass
ma=  25.0;       % Massa do Assento [kg] Corrigida para levar em conta o biodinâmico de 90 kg
mc=  2160.0;     % Massa da Carroceria (suspensa) [kg]
m1=  85.0;       % Massa da Suspensão Dianteira Esquerda(não suspensa) [kg]
m2=  60.0;       % Massa da Suspensão Traseira Esquerda (não suspensa) [kg]
m3=  85.0;       % Massa da Suspensão Dianteira Direita (não suspensa) [kg]
m4=  60.0;       % Massa da Suspensão Traseira Direita (não suspensa) [kg]
%--------------------------------------------------------------------------
%Suspension Stiffness
ka= 105000.0;    % Rigidez do Assento [N/m]
k1=  87500.0;    % Rigidez da Suspensão Dianteira Esquerda [N/m]
k2=  51000.0;    % Rigidez da Suspensão Traseira Direita [N/m]
k3=  87500.0;    % Rigidez da Suspensão Dianteira Direita [N/m]
k4=  51000.0;    % Rigidez da Suspensão Traseira Direita [N/m]
%--------------------------------------------------------------------------
%Rigidezes dos Pneus
kt1=200000.0;   %Rigidez do Pneu Dianteiro Esquerado [N/m]
kt2=200000.0;   %Rigidez do Pneu Traseiro  Esquerdo [N/m]
kt3=200000.0;   %Rigidez do Pneu Dianteiro Direito  [N/m]
kt4=200000.0;   %Rigidez do Pneu Traseiro  Direito  [N/m]
%--------------------------------------------------------------------------
%Suspension Damping
ca=50.0;       % Amortecimento do Assento [Ns/m]
c1=1937.5;     % Amortecimento da Suspensão Dianteira Esquerda [Ns/m]
c2=1937.5;     % Amortecimento da Suspensão Traseira  Esquerda [Ns/m]
c3=1937.5;     % Amortecimento da Suspensão Dianteira Direita  [Ns/m]
c4=1937.5;     % Amortecimento da Suspensão Traseira  Direita  [Ns/m]
ct1=0;         % Amortecimento do pneu1 [Ns/m]
ct2=0;         % Amortecimento do pneu2 [Ns/m]
ct3=0;         % Amortecimento do pneu3 [Ns/m]
ct4=0;         % Amortecimento do pneu4 [Ns/m]
%--------------------------------------------------------------------------
%Biodynamic model parameters (Total mass ~90kg)
m9 =27.230;  % Pelvis mass [kg]
m10=5.906;   % Abdomem mass[kg]
m11=0.454;   % Diaphragma mass[kg]
m12=1.362;   % Thorax mass[kg]
m13=62.697;  % Torso mass[kg]   %32.697
m14=5.470;   % Upper arm mass[kg]
m15=5.2970;  % Lower arm mass[kg]
m16=2.002;   % Lumbar spine mass[kg]
m17=4.806;   % Thoracic spine mass[kg]
m18=1.084;   % Neck mass[kg]
m19=3.5000;  % Skull mass[kg]
m20=1.500;   % Brain mass[kg]
%Biodynamic stiffness [N/m]
k9=25016.0; k10=877.0; k11=877.0; k12=877.0; k13=877.0; k1317=52621.0;
k14=67542.0; k15=67542.0; k16=52621.0; k17=52621.0; k18=52621.0;
k19=1800000.0; k20=156000.0;
%Biodynamic damping [Ns/m]
c9=370.8; c10=292.3; c11=292.3; c12=292.3;c13=292.3; c1317=3581.6;
c14=3581.6; c15=3581.6; c16=3581.6; c17= 3581.6; c18=3581.6;
c19=450.0; c20=340.0;
%--------------------------------------------------------------------------
% Geomatric and inertial parameters for car body
Ix= 946.0;      % Momento de Inércia de Massa em Rolagem [kgm^2]
Iy=4140.0;      % Momento de Inércia de Massa em Arfagem [kgm^2]
a=  1.524;      % Distância Entre Eixos Dianteiro [m]
b=  1.156;      % Distância Entre Eixos Traseiro [m]
l=  1.450;      % Largura da carroceria [m]
w=l/2;          % Metade da largura da carroceria [m]
xa= 0.234;      % X entre o cg da carroceria e a posição do assento [m]
ya= 0.375;      % Y entre o cg da carroceria e a posição do assento [m]
g=  9.810;      % Aceleração da gravidade local [m/s^2]
% --------------------------------------------------------------------------
% Mass matrix
M(n,n)=0;
namedof={'car body' 'pitch /phi' 'roll /theta' 'left front susp' 'right front susp.' 'rigth back susp.'  'left back susp' 'seat' 'pelvis' 'abdomen' 'diaphragma' 'thorax'  'torso'  'upper arm'  'lower arm'  'lumbar spine'  'throracic spine'  'neck'  'skull'  'brain'};
M = [mc  0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 ;%zc
     0.0 Ix	 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 ;%phi
     0.0 0.0 Iy	 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 ;%theta
     0.0 0.0 0.0 m1 0.0 0.0 0.0 0.0  0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 ;%z1
     0.0 0.0 0.0 0.0 m2  0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 ;%z2
     0.0 0.0 0.0 0.0 0.0 m3	 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 ;%z3
     0.0 0.0 0.0 0.0 0.0 0.0 m4  0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 ;%z4
     0.0 0.0 0.0 0.0 0.0 0.0 0.0 ma  0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 ;%za
     0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 m9  0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 ;%z9
     0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 m10 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 ;%z10
     0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 m11 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 ;%z11
     0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 m12 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 ;%z13
     0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 m13 0.0 0.0 0.0 0.0 0.0 0.0 0.0 ;%z13
     0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 m14 0.0 0.0 0.0 0.0 0.0 0.0 ;%z14
     0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 m15 0.0 0.0 0.0 0.0 0.0 ;%z15
     0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 m16 0.0 0.0 0.0 0.0 ;%z16
     0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 m17 0.0 0.0 0.0 ;%z17
     0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 m18 0.0 0.0 ;%z18
     0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 m19 0.0 ;%z19
     0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 0.0 m20];%z20
%--------------------------------------------------------------------------
% Stiffness Matrix
K(n,n)=0;
%       zc                        phi                                      theta                              z1      z2       z3    z4     za
Kv=[k1+k2+k3+k4+ka	           +k1*w+k2*w-k3*w-k4*w+ka*ya              -k1*a+k2*b-k3*a+k4*b-ka*xa            -k1	 -k2	  -k3	 -k4      -ka   ;
    k1*w+k2*w-k3*w-k4*w+ka*ya  +k1*w^2+k2*w^2+k3*w^2+k4*w^2+ka*ya^2	   -k1*w*a+k2*w*b+k3*w*a-k4*w*b-ka*ya*xa -k1*w	 -k2*w	  +k3*w	 +k4*w    -ka*ya;
   -k1*a+k2*b-k3*a+k4*b-ka*xa -k1*w*a+k2*w*b+k3*w*a-k4*w*b-ka*ya*xa    +k1*a^2+k2*b^2+k3*a^2+k4*b^2+ka*xa^2  +k1*a	 -k2*b	  +k3*a	 -k4*b    +ka*xa;
    -k1                        -k1*w                                       +k1*a                             k1+kt1   0.0	  0.0	  0.0      0.0  ;
    -k2	                       -k2*w                                       -k2*b                               0.0	  k2+kt2  0.0	  0.0      0.0  ;
 	-k3	                       +k3*w                                       +k3*a                               0.0	  0.0     k3+kt3  0.0      0.0  ;
    -k4	                       +k4*w                                       -k4*b                               0.0	  0.0     0.0	 +k4+kt4   0.0  ;
    -ka                        -ka*ya                                      +ka*xa                              0.0	  0.0	  0.0	  0.0     +ka+k9 ];
    
 Kb=[k16+k9+k10 -k10          0          0          0            0         0    -k16       0              0          0        0;
      -k10      +k10+k11     -k11        0          0            0         0      0        0              0          0        0;                                                      
      0         -k11         +k11+k12  -k12         0            0         0      0        0              0          0        0;
      0          0           -k12      +k12+k13  -k13            0         0      0        0              0          0        0;
      0          0            0        -k13      +k14+k13+k1317  -k14      0      0        -k1317         0          0        0;
      0          0            0          0          -k14         +k14+k15  -k15   0        0              0          0        0;
      0          0            0          0          0            -k15      +k15   0        0              0          0        0;
      -k16       0            0          0          0              0         0   +k16+k17 -k17            0          0        0;
      0          0            0          0          -k1317         0         0   -k17     +k1317+k17+k18 -k18        0        0;
      0          0            0          0          0              0         0     0       -k18           +k18+k19  -k19      0;
      0          0            0          0          0              0         0     0        0             -k19      +k19+k20  -k20;
      0          0            0          0          0              0         0     0        0             0         -k20      +k20];
  K=[Kv zeros(8,12);
    zeros(12,8) Kb];
  K(8,9)=-k9;K(9,8)=-k9;
%--------------------------------------------------------------------------
% Damping Matrix
C(n,n)=0; 
Cv=[c1+c2+c3+c4+ca	           +c1*w+c2*w-c3*w-c4*w+ca*ya               -c1*a+c2*b-c3*a+c4*b-ca*xa            -c1	-c2	     -c3	-c4     -ca    ;
   c1*w+c2*w-c3*w-c4*w+ca*ya   +c1*w^2+c2*w^2+c3*w^2+c4*w^2+ca*ya^2	   -c1*w*a+c2*w*b+c3*w*a-c4*w*b-ca*ya*xa -c1*w	-c2*w	 +c3*w	+c4*w   -ca*ya ;
	-c1*a+c2*b-c3*a+c4*b-ca*xa -c1*w*a+c2*w*b+c3*w*a-c4*w*b-ca*ya*xa	+c1*a^2+c2*b^2+c3*a^2+c4*b^2+ca*xa^2  +c1*a	-c2*b	 +c3*a	-c4*b  +ca*xa  ;
    -c1                        -c1*w                                       +c1*a                             c1+ct1   0.0	  0.0	 0.0     0.0   ;
    -c2	                       -c2*w                                       -c2*b                               0.0	  c2+ct2  0.0	 0.0     0.0   ;
 	-c3	                       +c3*w                                       +c3*a                               0.0	  0.0     c3+ct3 0.0     0.0   ;
    -c4	                       +c4*w                                       -c4*b                               0.0	  0.0     0.0	c4+ct4   0.0   ;
    -ca                        -ca*ya                                      +ca*xa                              0.0	 0.0	 0.0	0.0      ca+c9 ];
    
Cb=[c16+c9+c10 -c10          0          0          0            0          0     -c16      0              0          0        0;
     -c10      +c10+c11     -c11        0          0            0          0      0        0              0          0        0;                                                      
     0         -c11         +c11+c12  -c12         0            0          0      0        0              0          0        0;
     0          0           -c12      +c12+c13  -c13            0          0      0        0              0          0        0;
     0          0            0        -c13      +c14+c13+c1317  -c14       0      0        -c1317         0          0        0;
     0          0            0          0            -c14       +c14+c15  -c15    0        0              0          0        0;
     0          0            0          0          0            -c15      +c15    0        0              0          0        0;
     -c16       0            0          0          0              0         0    +c16+c17 -c17            0          0        0;
     0          0            0          0          -c1317         0         0    -c17     +c1317+c17+c18 -c18        0        0;
     0          0            0          0          0              0         0     0       -c18           +c18+c19  -c19       0;
     0          0            0          0          0              0         0     0        0             -c19      +c19+c20  -c20;
     0          0            0          0          0              0         0     0        0              0        -c20      +c20];
 C=[Cv zeros(8,12);
    zeros(12,8) Cb];
 C(8,9)=-c9;C(9,8)=-c9;
%--------------------------------------------------------------------------
% Peso próprio inicial
Fg=[-mc*g; 0.0; 0.0;-m1*g;-m2*g;-m3*g;-m4*g;-ma*g;-m9*g;-m10*g;-m11*g;-m12*g;-m13*g;-m14*g;-m15*g;-m16*g;-m17*g;-m18*g;-m19*g;-m20*g;];
%Deslocamentos estáticos iniciais
Ug=K\Fg; 
%--------------------------------------------------------------------------
% Tire stiffness [F(t)=Ke*ub]
Ke=[0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    kt1 0.0 0.0 0.0;
    0.0 kt2 0.0 0.0;
    0.0 0.0 kt3 0.0;
    0.0 0.0 0.0 kt4;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0];
% Tire damping [F(t)=Ce*deriv(ub)]
Ce=[0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    ct1 0.0 0.0 0.0;
    0.0 ct2 0.0 0.0;
    0.0 0.0 ct3 0.0;
    0.0 0.0 0.0 ct4;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0;
    0.0 0.0 0.0 0.0];
%--------------------------------------------------------------------------
% modal Analysis
[Phi,Lambda]=eig(K,M); 
eigv=diag(Lambda);
Omega=diag(sqrt(eigv(:))); freq=zeros(1,length(eigv));

[X,e,s]=polyeig(K,C,M);   %Polynomial eigenvalue problem
fn=abs(e)/(2*pi);   
[~,Ix]=sort(fn);
fn=fn(Ix);
freq=fn(1:2:length(fn)-1); %Natural frequencies
%-------------
zet=-real(e)./abs(e);     
zet=zet(Ix);
zeta=zet(1:2:length(zet)-1);%Damping ratio
%--------------------------------------------------------------------------
%Road profile generation according to ISO 8608
tdef=(a+b)/vel;       %tempo gasto para percorer a distância entre eixos do veículo
n0=0.1;               %Ferquência espacial definida pela ISO8608 [ciclo/m]
no0=n0;
cn=4;                  %Número da classe 1,2,3,4,5,6,7 => A,B,C,D,E,F,G (mais ondulada)
Gn0=(4^(cn+1))*10^-6; %Constante do número de onda obtido por norma [m^3]
% Gn0=0;
ww=2.0;               %Expoente da densidade espectral da pista     [-]
nmin=0.01;             %frequencia espacial mínima [ciclo/m]
nmax=2.5;             %frequencia espacial máxima [ciclo/m]
wmin=2*pi*vel*nmin;   %frequência angular mínima[rad/s]
wmax=2*pi*vel*nmax;   %frequência angular máxima[rad/s]
fmin=vel*nmin;        %frequência mínima [Hz]
fmax=vel*nmax;        %frequência máxima [Hz]
nls=500;              %número de linhas espectrais
w=linspace(wmin,wmax,nls); %frequencias discretas [rad/s]
nwave=linspace(nmin,nmax,nls);
deltaw=(wmax-wmin)/nls;deltaf=(fmax-fmin)/nls;deltan=(nmax-nmin)/nls;
f=linspace(fmin,fmax,nls);
dt=(1/(10*fmax));%Intervalo de integração máximo para poder representar o perfil do terreno [s]
fs=1/dt;df=1/T;dn=df/vel;
np=round(T/dt); %número de pontos da simulação no tempo
tempo=linspace(0,T,np);
%--------------------------------------------------------------------------
ub1=zeros(1,np);ub2=zeros(1,np);ub3=zeros(1,np);ub4=zeros(1,np);
% % Road Profile according to ISO
[Ub] =perfilestrada(vel,ww,no0,Gn0,nls,tdef,T,np,wmin,wmax);
ub1=Ub(1,:);ub2=Ub(2,:);ub3=Ub(3,:);ub4=Ub(4,:);

% Sinusoidal Bump (3 cm)
% %Dianteiro
% fdt=1;ti=0.5;tf=ti+(40)/vel;A=0.03;
% %Dianteiro esquerdo
% ub1(1,1:round(tf/dt))=A*sin(2*pi*fdt*heaviside(tempo(1:round(tf/dt))-ti).*(tempo(1:round(tf/dt))-ti));
% %Traseiro esquerdo
% ub2(1,1:round((tf+tdef)/dt))=A*sin(2*pi*fdt*heaviside(tempo(1:round((tf+tdef)/dt))-ti-tdef).*(tempo(1:round((tf+tdef)/dt))-ti-tdef));
% %Dianteiro direito
% ub3(1,1:round(tf/dt))=A*sin(2*pi*fdt*heaviside(tempo(1:round(tf/dt))-ti).*(tempo(1:round(tf/dt))-ti));
% %Traseiro direito
% ub4(1,1:round((tf+tdef)/dt))=A*sin(2*pi*fdt*heaviside(tempo(1:round((tf+tdef)/dt))-ti-tdef).*(tempo(1:round((tf+tdef)/dt))-ti-tdef));
% Ub(1,:)=ub1;Ub(2,:)=ub2;Ub(3,:)=ub3;Ub(4,:)=ub4;

% % trapezoidal Bump (10 cm)
% LL1=1.4;LL2=0.6;LL3=1.4;H=0.10;
% ti=0.5;tf=ti+(LL1+LL2+LL3)/vel;
% %Dianteiro esquerdo
% ub1(1,round(ti/dt):(round(ti/dt)+round(LL1/vel/dt)+round(LL2/vel/dt)+round(LL3/vel/dt))-1)=[linspace(0,H,round(LL1/vel/dt)) linspace(H,H,round(LL2/vel/dt)) linspace(H,0,round(LL3/vel/dt))];
% %Traseiro direito
% ub2(1,round(ti/dt)+round(tdef/dt):(round(ti/dt)+round(tdef/dt)+round(LL1/vel/dt)+round(LL2/vel/dt)+round(LL3/vel/dt))-1)=[linspace(0,H,round(LL1/vel/dt)) linspace(H,H,round(LL2/vel/dt)) linspace(H,0,round(LL3/vel/dt))];
% %Dianteiro esquerdo
% ub3(1,round(ti/dt):(round(ti/dt)+round(LL1/vel/dt)+round(LL2/vel/dt)+round(LL3/vel/dt))-1)=[linspace(0,H,round(LL1/vel/dt)) linspace(H,H,round(LL2/vel/dt)) linspace(H,0,round(LL3/vel/dt))];
% %Traseiro direito
% ub4(1,round(ti/dt)+round(tdef/dt):(round(ti/dt)+round(tdef/dt)+round(LL1/vel/dt)+round(LL2/vel/dt)+round(LL3/vel/dt))-1)=[linspace(0,H,round(LL1/vel/dt)) linspace(H,H,round(LL2/vel/dt)) linspace(H,0,round(LL3/vel/dt))];
% Ub(1,:)=ub1;Ub(2,:)=ub2;Ub(3,:)=ub3;Ub(4,:)=ub4;

%Derivadas dos perfis de pista
% ubp1=[0.0 diff(ub1)/dt];ubp2=[0.0 diff(ub2)/dt];ubp3=[0.0 diff(ub3)/dt];ubp4=[0.0 diff(ub4)/dt];
ubp1=gradient(ub1,dt);ubp2=gradient(ub2,dt);ubp3=gradient(ub3,dt);ubp4=gradient(ub4,dt);
Ubp=[ubp1;ubp2;ubp3;ubp4];

%valores rms do perfil dde pista
for i=1:4
    ubrms(i)=sqrt(mean((Ub(i,:)).^2));
end

%% ------------------------------------------------------------------------
% Método Newmark de Integração no tempo
alfa=0.25;beta=0.5;
%Condições iniciais para análise Definir deslocamento e velocidades iniciais e calcular acelerações iniciai
xt=zeros(n,np);vt=zeros(n,np);at=zeros(n,np);F=zeros(n,np);Fp=zeros(4,np);
xt(:,1)=Ug;F(:,1)=Fg;
at(:,1)=(M)\(F(:,1)-C*vt(:,1)-K*xt(:,1));
T1=((1.0/(alfa*dt^2))*M+(beta/(alfa*dt))*C + K)\eye(n);
for i=1:(np-1) %Loop principal
    t(i+1)=i*dt;
    %Avaliar forcas aplicadas pela pista nos gdl efetivos neste instante de tempo
    F(:,i+1)=Fg+Ke*Ub(:,i+1)+Ce*Ubp(:,i+1);
    xt(:,i+1)=T1* ( F(:,i+1) + M*((1.0/(alfa*dt^2)) *xt(:,i)+(1.0/(alfa*dt))*vt(:,i) +(1.0/(2.0*alfa) -1.0)*at(:,i) )+ ...
                  C*( (beta/(alfa*dt))*xt(:,i)+ ((beta/alfa) -1.0)*vt(:,i) + ((beta/alfa) -2.0)*(dt/2)*at(:,i))  );
    at(:,i+1)=(1.0/(alfa*dt^2))*(xt(:,i+1)-xt(:,i)) - (1.0/(alfa*dt))*vt(:,i) - ((1.0/(2.0*alfa))-1.0)*at(:,i);
    vt(:,i+1)=vt(:,i) + (1.0-beta)*dt*at(:,i) + beta*dt*at(:,i+1);
end
%------------------------------------------------------------------------

%% Forças de reação no solo
Fp(1:4,:)=-Ke(4:7,1:4)*(xt(4:7,:)-Ub(1:4,:))-Ce(4:7,1:4)*(vt(4:7,:)-Ubp(1:4,:)); 
% Working Space between car body and suspension
% z12 = [zc + (l/2)*phi - a*theta] - x4
% z22 = [zc - (l/2)*phi + a*theta] - x5
% z32 = [zc + (l/2)*phi - b*theta] - x6
% z42 = [zc - (l/2)*phi + b*theta] - x7
workspace4 =(xt(1,:)'+(l/2)*xt(3,:)' -a*xt(2,:)'-xt(4,:)')';%Front left
workspace5 =(xt(1,:)'+(l/2)*xt(3,:)' +b*xt(2,:)'-xt(5,:)')';%rear left
workspace6 =(xt(1,:)'-(l/2)*xt(3,:)' -a*xt(2,:)'-xt(6,:)')';%front right
workspace7 =(xt(1,:)'-(l/2)*xt(3,:)' +b*xt(2,:)'-xt(7,:)')';%rear right

%Displacements, velocities and acceleration at passenger floor in 'z' in z direction only
xflop1(1,:)=(xt(1,:)'+( ya)*xt(3,:)'-xa*xt(2,:)');  %Displacements z at passenger 1 floor
vflop1(1,:)=gradient(xflop1(1,:),dt);               %Veolcity z at passenger 1 floor
aflop1(1,:)=gradient(vflop1(1,:),dt);               %Acceleration z at passenger 1 floor

% Deslocamentos Relativos (Road Holding) dos Pneus e Pista
% se roadhold < 0, ok, não houve descolamento do pneu
roadhold4=(Ub(1,:)-xt(4,:)-Ug(4)); 
roadhold5=(Ub(2,:)-xt(5,:)-Ug(5));
roadhold6=(Ub(3,:)-xt(6,:)-Ug(6));
roadhold7=(Ub(4,:)-xt(7,:)-Ug(7));

%--------------------------------------------------------------------------

% Imprssão dos resultados
if iflag == 1 
    %perfil da pista
    figure;pistlab={'front left profile' 'rear left profile' 'front rigth profile' 'rear rigth profile'};    
    for i=1:4
       subplot(2,2,i),plot(tempo(:)',Ub(i,:),'-k');xlabel('tempo [s]');ylabel(['\zeta_{', num2str(i), '}(t)']);
       title(pistlab{i});legend(['\zeta_{', num2str(i), '}(t)']);grid minor;grid on;
    end
    %Forcas no piso
    figure;forclab={'front left GRF '  'rear left GRF ' 'front rigth GRF ' 'rear rigth GRF '};
    for i=1:4
       subplot(2,2,i), plot(tempo,Fp(i,:),'-k');ylim([0 inf]);grid minor;grid on;xlabel('time [s]');ylabel('F [N]');
       title(forclab{i});legend(['F_{',num2str(i),'}(t)']); 
       frms(i)=sqrt(mean(Fp(i,:).^2));
    end
    %Plotar resultados de históricos no tempo e das PSD 
    gdlvnx={'z_{car} [m]','z_{\phi} [rad]','z_{\theta} [rad]','z_{1} [m]','z_{2} [m]','z_{3} [m]','z_{4} [m]','z_{seat} [m]','z_{pelvis} [m]','z_{abdo} [m]','z_{diaph} [m]','z_{thorax} [m]','z_{torso} [m]','z_{arm} [m]','z_{lowarm} [m]','z_{splumb} [m]','z_{spthor} [m]','z_{neck} [m]','z_{skull} [m]','z_{brain} [m]'};
    gdlvnv={'v_{car} [m/s]','v_{\phi} [rad/s]','v_{\theta} [rad/s]','v_{1} [m/s]','v_{2} [m/s]','v_{3} [m/s]','v_{4} [m/s]','v_{seat} [m/s]','v_{pelvis} [m/s]','v_{abdo} [m/s]','v_{diaph} [m/s]','v_{thorax} [m/s]','v_{torso} [m/s]','v_{arm} [m/s]','v_{lowarm} [m/s]','v_{splumb} [m/s]','v_{spthor} [m/s]','v_{neck} [m/s]','v_{skull} [m/s]','v_{brain} [m/s]'};
    gdlvna={'a_{car} [m/s²]','a_{\phi} [rad/s²]','a_{\theta} [rad/s²]','a_{1} [m/s²]','a_{2} [m/s²]','a_{3} [m/s²]','a_{4} [m/s²]','a_{seat} [m/s²]','a_{pelvis} [m/s²]','a_{abdo} [m/s²]','a_{diaph} [m/s²]','a_{thorax} [m/s²]','a_{torso} [m/s²]','a_{arm} [m/s²]','a_{lowarm} [m/s²]','a_{splumb} [m/s²]','a_{spthor} [m/s²]','a_{neck} [m/s²]','a_{skull} [m/s²]','a_{brain} [m/s²]'};
    
    %Variáveis da dinâmica Vertical
    gdlV=[1 8 9 20];  %Graus de Liberdade de interesse
    f=linspace(0,1/(2*dt),floor(np/2));df=f(2)-f(1);
    for i=1:length(gdlV)
      figure;gdl=gdlV(i);
      %deslocamentos
      urms(gdl)=sqrt(mean(xt(gdl,:).^2));
      subplot(3,2,1),plot(t,xt(gdl,:),'-k');title('Displacements');xlabel('time [s]');ylabel(gdlvnx(gdl));grid minor; grid on;legend(gdlvnx(gdl));
      ft=fft(xt(gdl,:)-mean(xt(gdl,:)))/floor(np/2);fft1=ft(1:floor(np/2));
      subplot(3,2,2),plot(f,abs(2*fft1.*conj(fft1)/df),'-k');title('PSD Displacement');xlabel('Frequency [Hz]');ylabel(strcat(gdlvnx(gdl),'²/Hz'));xlim([0.0 20.0]);grid minor; grid on;legend(strcat(gdlvnx(gdl),'²/Hz'));
      %velocidades
      vrms(gdl)=sqrt(mean(vt(gdl,:).^2));
      subplot(3,2,3),plot(t,vt(gdl,:),'-k');title('Velocities');xlabel('time [s]');ylabel(gdlvnv(gdl));grid minor; grid on;legend(gdlvnv(gdl));
      ft=fft(vt(gdl,:)-mean(vt(gdl,:)))/floor(np/2);fft1=ft(1:floor(np/2));
      subplot(3,2,4),plot(f,abs((2*fft1.*conj(fft1)/df)),'-k');title('PSD Velcity');xlabel('Frequency [Hz]');ylabel(strcat(gdlvnv(gdl),'²/Hz'));xlim([0.0 20.0]);grid minor; grid on;legend(strcat(gdlvnv(gdl),'²/Hz'));
      %acelerações
      arms(gdl)=sqrt(mean(at(gdl,:).^2));
      subplot(3,2,5),plot(t,at(gdl,:),'-k');title('Acceleration');xlabel('time [s]');ylabel(gdlvna(gdl));grid minor; grid on;legend(gdlvna(gdl));
      ft=fft(at(gdl,:)-mean(at(gdl,:)))/floor(np/2);fft1=ft(1:floor(np/2));
      subplot(3,2,6),plot(f,abs((2*fft1.*conj(fft1)/df)),'-k');title('PSD Acceleration');xlabel('Frequency [Hz]');ylabel(strcat(gdlvna(gdl),'²/Hz'));xlim([0.0 20.0]);grid minor; grid on;legend(strcat(gdlvna(gdl),'²/Hz'));
      drawnow;
    end
    figure;gdl=1;
    
    %deslocamentos
    ufloprms(gdl)=sqrt(mean(xflop1(gdl,:).^2));
    subplot(3,2,1),plot(t,xflop1(gdl,:),'-k');title('Displacements');xlabel('time [s]');ylabel('Floor');grid minor; grid on;legend('Floor');
    ft=fft(xflop1(gdl,:)-mean(xflop1(gdl,:)))/floor(np/2);fft1=ft(1:floor(np/2));
    subplot(3,2,2),plot(f,abs(2*fft1.*conj(fft1)/df),'-k');title('PSD Displacement');xlabel('Frequency [Hz]');ylabel(strcat('Floor','²/Hz'));xlim([0.0 20.0]);grid minor; grid on;
    %velocidades
    vfloprms(gdl)=sqrt(mean(vflop1(gdl,:).^2));
    subplot(3,2,3),plot(t,vflop1(gdl,:),'-k');title('Velocities');xlabel('time [s]');ylabel('Floor');grid minor; grid on;legend('Floor');
    ft=fft(vflop1(gdl,:)-mean(vflop1(gdl,:)))/floor(np/2);fft1=ft(1:floor(np/2));
    subplot(3,2,4),plot(f,abs((2*fft1.*conj(fft1)/df)),'-k');title('PSD Velcity');xlabel('Frequency [Hz]');ylabel(strcat('Floor','²/Hz'));xlim([0.0 20.0]);grid minor; grid on;
    %acelerações
    afloprms(gdl)=sqrt(mean(aflop1(gdl,:).^2));
    subplot(3,2,5),plot(t,aflop1(gdl,:),'-k');title('Acceleration');xlabel('time [s]');ylabel('Floor');grid minor; grid on;legend('Floor');
    ft=fft(aflop1(gdl,:)-mean(aflop1(gdl,:)))/floor(np/2);fft1=ft(1:floor(np/2));
    subplot(3,2,6),plot(f,abs((2*fft1.*conj(fft1)/df)),'-k');title('PSD Acceleration');xlabel('Frequency [Hz]');ylabel(strcat('Floor','²/Hz'));xlim([0.0 20.0]);grid minor; grid on;
    drawnow;
    
    fprintf('\n');
    fprintf('Natural Frequency (Hz)\n');
    fprintf('%+12.6e ',freq);
    fprintf('\n');
    fprintf('damping Ratio\n');
    fprintf('%+12.6e ',zeta);
    fprintf('\n');
    
    %Impressão dos valores RMS
    fprintf('RMS values for selected dof\n');fprintf('gdl      rms u        rms v       rms a \n');
    for igdl=1:length(gdlV)
       i=gdlV(igdl);fprintf(      '%4i %+5.4e %+5.4e %+5.4e \n', i,urms(i),vrms(i),arms(i));
    end
     fprintf('RMS values for GRF and profile\n');fprintf('gdl      rms F        rms ub\n');
     for i=1:4
        fprintf(      '%4i %+5.4e %+5.4e \n', i,frms(i),ubrms(i));
     end
     
     %% Transmissibilidade 
     %Trasmissbility between two DOF (car body (GDL 1) and seat(GDL8))
     Transmissibility_v2([t', zeros(1,length(at(1,:)))' ],[t', zeros(1,length(at(1,:)))'],[t', at(1,:)'] ,[t', zeros(1,length(at(1,:)))'],[t', zeros(1,length(at(1,:)))'], [t', at(8,:)']);
     %Trasmissbility between two DOF (floor and seat (GDL 8))
     Transmissibility_v2([t', zeros(1,length(at(1,:)))' ],[t', zeros(1,length(at(1,:)))'],[t', aflop1(1,:)'] ,[t', zeros(1,length(at(1,:)))'],[t', zeros(1,length(at(1,:)))'], [t', at(8,:)']);
     %Trasmissbility between two DOF (seat (GDL 8) and brain (GDL 20))
     Transmissibility_v2([t', zeros(1,length(at(1,:)))' ],[t', zeros(1,length(at(1,:)))'],[t', at(8,:)'] ,[t', zeros(1,length(at(1,:)))'],[t', zeros(1,length(at(1,:)))'], [t', at(20,:)']);
     %Animação do modelos do veículo
     figure;
     z_pis_susp=0.3; z_susp_carr=0.3;z_pis_carr= z_pis_susp+z_susp_carr;
     z_ass_carr=0.3;z_pis_ass=z_pis_carr+z_ass_carr;
     dd=0.15; %perturbação para plotagem dos No. dos gld
     utn=1.5*xt;ubtn=8.0*Ub; %Amplificação dos sinais
     for i=1:np-1
        %pista
        plot3(a,l/2,0+ubtn(1,i),'g.', -b,l/2,0+ubtn(2,i),'g.',a,-l/2,0+ubtn(3,i),'g.',-b,-l/2,0+ubtn(4,i),'g.');hold on; 
        text(a+dd,l/2+dd,0+ubtn(1,i),['ub1'],'Color','blue','HorizontalAlignment','left','Margin',5,'FontSize',9);
        text(-b+dd,l/2+dd,0+ubtn(2,i),['ub2'],'Color','blue','HorizontalAlignment','left','Margin',5,'FontSize',9);
        text(a+dd,-l/2+dd,0+ubtn(3,i),['ub3'],'Color','blue','HorizontalAlignment','left','Margin',5,'FontSize',9);
        text(-b+dd,-l/2+dd,0+ubtn(4,i),['ub4'],'Color','blue','HorizontalAlignment','left','Margin',5,'FontSize',9);
        %Suspensão
        plot3(a,l/2,z_pis_susp+utn(4,i),'ro',-b,l/2,z_pis_susp+utn(5,i),'ro',a,-l/2,z_pis_susp+utn(6,i),'ro',-b,-l/2,z_pis_susp+utn(7,i),'ro'); 
        text(a+dd,l/2+dd,z_pis_susp+utn(4,i),['u4'],'Color','red','HorizontalAlignment','left','Margin',5,'FontSize',9);
        text(-b+dd,l/2+dd,z_pis_susp+utn(5,i),['u5'],'Color','red','HorizontalAlignment','left','Margin',5,'FontSize',9);
        text(a+dd,-l/2+dd,z_pis_susp+utn(6,i),['u6'],'Color','red','HorizontalAlignment','left','Margin',5,'FontSize',9);
        text(-b+dd,-l/2+dd,z_pis_susp+utn(7,i),['u7'],'Color','red','HorizontalAlignment','left','Margin',5,'FontSize',9);
        %Assento
        plot3(0+xa,0+ya,z_pis_ass+utn(8,i),'ks'); 
        text(0+xa+dd,0+ya+dd,z_pis_ass+utn(8,i),['u8'],'Color','black','HorizontalAlignment','left','Margin',5,'FontSize',9);
        %carroceria
        plot3(0,0,z_pis_carr+utn(1,i),'bs'); %centro da carroceria
        text(0+dd,0+dd,z_pis_carr+utn(1,i),['u1'],'Color','blue','HorizontalAlignment','left','Margin',5,'FontSize',9);
        % z12 = zc + (l/2)*phi - a*theta =carroceria dianteira esq.
        % z22 = zc - (l/2)*phi + a*theta =carroceria traseira esq.
        % z32 = zc + (l/2)*phi - b*theta =carroceria diat. dir.
        % z42 = zc - (l/2)*phi + b*theta =carroceria tras. dir.
        xx=[a -b -b a];yy=[l/2 l/2 -l/2 -l/2];zz=[z_pis_carr+utn(1,i)+(l/2)*utn(2,i)-a*utn(3,i)   z_pis_carr+utn(1,i)-(l/2)*utn(2,i)+a*utn(3,i)    z_pis_carr+utn(1,i)-(l/2)*utn(2,i)+b*utn(3,i)  z_pis_carr+utn(1,i)+(l/2)*utn(2,i)-b*utn(3,i)    ];
        C=[0 1 0];
        fill3(xx,yy,zz,'r');alpha(0.1);
        text(a,0,z_pis_carr,['Frente'],'Color','blue','HorizontalAlignment','left','Margin',5,'FontSize',9);
        %track
        if tempo(i)>tdef
            fprintf('');
        end
        ndef=1+round(tdef/dt);
        plot3(linspace(a,a-vel*min(tempo(i),tdef),min(1+round(tempo(i)/dt),ndef)),repmat(+l/2,1,min(1+round(tempo(i)/dt),ndef)),ubtn(1,1+round(tempo(i)/dt):-1:max(1,(1+round(tempo(i)/dt))-ndef+1)  ));%left
        plot3(linspace(a,a-vel*min(tempo(i),tdef),min(1+round(tempo(i)/dt),ndef)),repmat(-l/2,1,min(1+round(tempo(i)/dt),ndef)),ubtn(3,1+round(tempo(i)/dt):-1:max(1,(1+round(tempo(i)/dt))-ndef+1)  ));%rigth
        grid on;axis equal;zlim([-0.2 0.7]);view([130.0,20.0]);drawnow;hold off;
     end
end