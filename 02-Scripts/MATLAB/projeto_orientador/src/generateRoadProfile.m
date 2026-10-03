function Ub = generateRoadProfile(velocity, roadClass, T, np, nls, seed)
%GENERATEROADPROFILE ISO 8608 profile adapted from perfilestrada.m.
% Plot-only code was removed for batch operation; equations are retained.

classNumber = double(upper(char(roadClass))) - double('A') + 1;
if ~ismember(classNumber, 1:8)
    error('Road class must be between A and H.');
end

oldRng = rng;
cleanup = onCleanup(@() rng(oldRng));
rng(seed, 'twister');

wheelbase = 1.524 + 1.156;
tdef = wheelbase / velocity;
ww = 2.0;
no0 = 0.1;
Gn0 = (4^(classNumber+1))*1e-6;
nmin = 0.01;
nmax = 2.5;
wmin = 2*pi*velocity*nmin;
wmax = 2*pi*velocity*nmax;
w = linspace(wmin,wmax,nls)';
deltaw = (wmax-wmin)/nls;
f = linspace(wmin/(2*pi),wmax/(2*pi),nls)';
ctf = 0.2;
deltat = T/np;
extraPoints = floor(tdef/deltat);

Gw = zeros(nls,1);
Gwc = zeros(nls,1);
for k = 1:nls
    spatialFrequency = w(k)/(2*pi*velocity);
    Gn = Gn0*(spatialFrequency/no0)^(-ww);
    gamma = ctf^2/(ctf^2+(f(k)/velocity)^2);
    Gw(k) = Gn/(2*pi*velocity);
    Gwc(k) = gamma*Gw(k);
end

phase = 2*pi*rand(nls,2);
t = linspace(0,T,np+extraPoints);
n = numel(t);
leftTrack = sum(repmat(sqrt(abs(Gw')*deltaw),n,1)' .* ...
    sin(w*t + repmat(phase(:,1),1,n)),1)';
rightTrack = sum(repmat(sqrt(abs((Gw-Gwc)')*deltaw),n,1)' .* ...
    sin(w*t + repmat(phase(:,1),1,n)),1)' + ...
    sum(repmat(sqrt(abs(Gwc')*deltaw),n,1)' .* ...
    sin(w*t + repmat(phase(:,2),1,n)),1)';

Ub = zeros(4,np);
Ub(1,:) = leftTrack(extraPoints+1:extraPoints+np); % front left
Ub(2,:) = leftTrack(1:np);                        % rear left
Ub(3,:) = rightTrack(extraPoints+1:extraPoints+np);% front right
Ub(4,:) = rightTrack(1:np);                       % rear right
end

