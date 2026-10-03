function result = simulateVehicle20DOF(speedKmh, roadClass, damageFactor, cfg)
%SIMULATEVEHICLE20DOF Full-car + biodynamic driver model from Carro_biod.m.
% damageFactor simultaneously scales front-left stiffness k1 and damping c1.

arguments
    speedKmh (1,1) double {mustBePositive}
    roadClass (1,1) string
    damageFactor (1,1) double {mustBePositive,mustBeLessThanOrEqual(damageFactor,1)}
    cfg struct
end

p = vehicleParameters(damageFactor);
[M,K,C,Ke,Ce,Fg] = assembleMatrices(p);

velocity = speedKmh/3.6;
T = cfg.simulationTime;
nmax = 2.5;
fmax = velocity*nmax;
dt = 1/(10*fmax);
np = round(T/dt);
time = linspace(0,T,np)';
dt = time(2)-time(1); % ensure dynamics and exported time have identical spacing

Ub = generateRoadProfile(velocity, roadClass, T, np, cfg.numSpectralLines, cfg.roadSeed);
Ubp = zeros(size(Ub));
for i = 1:4, Ubp(i,:) = gradient(Ub(i,:),dt); end

n = 20;
Ug = K\Fg;
x = zeros(n,np);
v = zeros(n,np);
acc = zeros(n,np);
x(:,1) = Ug;
acc(:,1) = M\(Fg-C*v(:,1)-K*x(:,1));

newmarkAlpha = 0.25;
newmarkBeta = 0.5;
effectiveInverse = ((1/(newmarkAlpha*dt^2))*M + ...
    (newmarkBeta/(newmarkAlpha*dt))*C + K)\eye(n);

for k = 1:np-1
    force = Fg + Ke*Ub(:,k+1) + Ce*Ubp(:,k+1);
    x(:,k+1) = effectiveInverse*(force + ...
        M*((1/(newmarkAlpha*dt^2))*x(:,k) + (1/(newmarkAlpha*dt))*v(:,k) + ...
        (1/(2*newmarkAlpha)-1)*acc(:,k)) + ...
        C*((newmarkBeta/(newmarkAlpha*dt))*x(:,k) + ...
        (newmarkBeta/newmarkAlpha-1)*v(:,k) + ...
        (newmarkBeta/newmarkAlpha-2)*(dt/2)*acc(:,k)));
    acc(:,k+1) = (1/(newmarkAlpha*dt^2))*(x(:,k+1)-x(:,k)) - ...
        (1/(newmarkAlpha*dt))*v(:,k) - (1/(2*newmarkAlpha)-1)*acc(:,k);
    v(:,k+1) = v(:,k) + (1-newmarkBeta)*dt*acc(:,k) + ...
        newmarkBeta*dt*acc(:,k+1);
end

result.time = time;
result.seatAcceleration = acc(8,:)'; % DOF 8 is the seat in Carro_biod.m
result.sampleRate = 1/dt;
result.roadProfile = Ub;
end

function p = vehicleParameters(factor)
p.ma=25; p.mc=2160; p.m1=85; p.m2=60; p.m3=85; p.m4=60;
p.ka=105000; p.k1=87500*factor; p.k2=51000; p.k3=87500; p.k4=51000;
p.kt1=200000; p.kt2=200000; p.kt3=200000; p.kt4=200000;
p.ca=50; p.c1=1937.5*factor; p.c2=1937.5; p.c3=1937.5; p.c4=1937.5;
p.ct1=0; p.ct2=0; p.ct3=0; p.ct4=0;
p.m9=27.230; p.m10=5.906; p.m11=.454; p.m12=1.362; p.m13=32.697;
p.m14=5.470; p.m15=5.297; p.m16=2.002; p.m17=4.806; p.m18=1.084; p.m19=3.5; p.m20=1.5;
p.k9=25016; p.k10=877; p.k11=877; p.k12=877; p.k13=877; p.k1317=52621;
p.k14=67542; p.k15=67542; p.k16=52621; p.k17=52621; p.k18=52621; p.k19=1800000; p.k20=156000;
p.c9=370.8; p.c10=292.3; p.c11=292.3; p.c12=292.3; p.c13=292.3; p.c1317=3581.6;
p.c14=3581.6; p.c15=3581.6; p.c16=3581.6; p.c17=3581.6; p.c18=3581.6; p.c19=450; p.c20=340;
p.Ix=946; p.Iy=4140; p.a=1.524; p.b=1.156; p.w=1.450/2; p.xa=.234; p.ya=.375; p.g=9.81;
end

function [M,K,C,Ke,Ce,Fg] = assembleMatrices(p)
% Named assignments keep the original matrix equations readable.
fn=fieldnames(p); for ii=1:numel(fn), eval([fn{ii} '=p.(fn{ii});']); end %#ok<EVLDIR>
M=diag([mc,Ix,Iy,m1,m2,m3,m4,ma,m9,m10,m11,m12,m13,m14,m15,m16,m17,m18,m19,m20]);
Kv=[k1+k2+k3+k4+ka, k1*w+k2*w-k3*w-k4*w+ka*ya, -k1*a+k2*b-k3*a+k4*b-ka*xa, -k1,-k2,-k3,-k4,-ka;
 k1*w+k2*w-k3*w-k4*w+ka*ya, k1*w^2+k2*w^2+k3*w^2+k4*w^2+ka*ya^2, -k1*w*a+k2*w*b+k3*w*a-k4*w*b-ka*ya*xa,-k1*w,-k2*w,k3*w,k4*w,-ka*ya;
 -k1*a+k2*b-k3*a+k4*b-ka*xa,-k1*w*a+k2*w*b+k3*w*a-k4*w*b-ka*ya*xa,k1*a^2+k2*b^2+k3*a^2+k4*b^2+ka*xa^2,k1*a,-k2*b,k3*a,-k4*b,ka*xa;
 -k1,-k1*w,k1*a,k1+kt1,0,0,0,0; -k2,-k2*w,-k2*b,0,k2+kt2,0,0,0;
 -k3,k3*w,k3*a,0,0,k3+kt3,0,0; -k4,k4*w,-k4*b,0,0,0,k4+kt4,0;
 -ka,-ka*ya,ka*xa,0,0,0,0,ka+k9];
Kb=chainMatrix(k9,k10,k11,k12,k13,k1317,k14,k15,k16,k17,k18,k19,k20);
K=[Kv zeros(8,12);zeros(12,8) Kb]; K(8,9)=-k9; K(9,8)=-k9;
Cv=[c1+c2+c3+c4+ca,c1*w+c2*w-c3*w-c4*w+ca*ya,-c1*a+c2*b-c3*a+c4*b-ca*xa,-c1,-c2,-c3,-c4,-ca;
 c1*w+c2*w-c3*w-c4*w+ca*ya,c1*w^2+c2*w^2+c3*w^2+c4*w^2+ca*ya^2,-c1*w*a+c2*w*b+c3*w*a-c4*w*b-ca*ya*xa,-c1*w,-c2*w,c3*w,c4*w,-ca*ya;
 -c1*a+c2*b-c3*a+c4*b-ca*xa,-c1*w*a+c2*w*b+c3*w*a-c4*w*b-ca*ya*xa,c1*a^2+c2*b^2+c3*a^2+c4*b^2+ca*xa^2,c1*a,-c2*b,c3*a,-c4*b,ca*xa;
 -c1,-c1*w,c1*a,c1+ct1,0,0,0,0; -c2,-c2*w,-c2*b,0,c2+ct2,0,0,0;
 -c3,c3*w,c3*a,0,0,c3+ct3,0,0; -c4,c4*w,-c4*b,0,0,0,c4+ct4,0;
 -ca,-ca*ya,ca*xa,0,0,0,0,ca+c9];
Cb=chainMatrix(c9,c10,c11,c12,c13,c1317,c14,c15,c16,c17,c18,c19,c20);
C=[Cv zeros(8,12);zeros(12,8) Cb]; C(8,9)=-c9; C(9,8)=-c9;
Ke=zeros(20,4); Ke(4,1)=kt1; Ke(5,2)=kt2; Ke(6,3)=kt3; Ke(7,4)=kt4;
Ce=zeros(20,4); Ce(4,1)=ct1; Ce(5,2)=ct2; Ce(6,3)=ct3; Ce(7,4)=ct4;
Fg=-g*[mc;0;0;m1;m2;m3;m4;ma;m9;m10;m11;m12;m13;m14;m15;m16;m17;m18;m19;m20];
end

function A=chainMatrix(x9,x10,x11,x12,x13,x1317,x14,x15,x16,x17,x18,x19,x20)
A=[x16+x9+x10,-x10,0,0,0,0,0,-x16,0,0,0,0;
-x10,x10+x11,-x11,0,0,0,0,0,0,0,0,0;
0,-x11,x11+x12,-x12,0,0,0,0,0,0,0,0;
0,0,-x12,x12+x13,-x13,0,0,0,0,0,0,0;
0,0,0,-x13,x14+x13+x1317,-x14,0,0,-x1317,0,0,0;
0,0,0,0,-x14,x14+x15,-x15,0,0,0,0,0;
0,0,0,0,0,-x15,x15,0,0,0,0,0;
-x16,0,0,0,0,0,0,x16+x17,-x17,0,0,0;
0,0,0,0,-x1317,0,0,-x17,x1317+x17+x18,-x18,0,0;
0,0,0,0,0,0,0,0,-x18,x18+x19,-x19,0;
0,0,0,0,0,0,0,0,0,-x19,x19+x20,-x20;
0,0,0,0,0,0,0,0,0,0,-x20,x20];
end
