%==========================================================================
% PLANO DE EXPERIMENTOS (DoE) - 144 SIMULAÇÕES
% TCC - Análises de Vibrações com Machine Learning e Big Data
% Dinâmica Vertical Veicular com Biodinâmica (20 GL)
%
% Variáveis do DoE:
%   - Classe da Pista ISO 8608: A, B, C, D  (4 níveis)
%   - Velocidade do Veículo:    20, 40, 60, 80, 100, 120 km/h (6 níveis)
%   - Degradação (K e C):       100, 90, 80, 70, 60, 50 %  (6 níveis)
%   TOTAL: 4 x 6 x 6 = 144 simulações
%
% Saída:
%   - Um arquivo .mat por simulação em /resultados/
%   - Um arquivo .parquet consolidado para uso no Databricks
%   - Um log .csv com metadados de todas as simulações
%==========================================================================
clc; clear all; close all;

%% =========================================================================
% 0. CONFIGURAÇÕES DO DoE
%==========================================================================
output_dir = 'resultados';
if ~exist(output_dir, 'dir'); mkdir(output_dir); end

% --- Níveis do DoE ---
pista_classes  = {'A','B','C','D'};           % Classe ISO 8608
pista_cn       = [1, 2, 3, 4];               % cn: 1=A, 2=B, 3=C, 4=D
velocidades_kmh = [20, 40, 60, 80, 100, 120]; % km/h
degradacoes     = [100, 90, 80, 70, 60, 50];  % % de saúde (100% = nominal)

% --- Parâmetros fixos da simulação ---
T     = 30;      % Tempo de simulação [s]
dt    = 0.001;   % Passo de tempo FIXO [s]  =>  fs = 1000 Hz (ISO / TCC)
fs    = 1/dt;    % Taxa de amostragem [Hz]
np    = round(T/dt); % Número de pontos por simulação (= 30 000)
alfa  = 0.25;    % Newmark beta
beta  = 0.5;     % Newmark gamma

% Semente fixa para reprodutibilidade
rng_seed_base = 1;

% Parâmetros da pista ISO 8608
n0   = 0.1;     % Frequência espacial de referência [ciclo/m]
no0  = n0;
ww   = 2.0;     % Expoente da PSD
nmin = 0.01;    % Frequência espacial mínima [ciclo/m]
nmax = 2.5;     % Frequência espacial máxima [ciclo/m]
nls  = 500;     % Número de linhas espectrais

%% =========================================================================
% 1. PARÂMETROS FIXOS DO VEÍCULO (Fedatto, 2019)
%==========================================================================
n_dof = 20;

% --- Massas ---
mc = 2160.0;  % Carroceria suspensa [kg]
ma =   25.0;  % Assento [kg]
m1 =   85.0;  % Susp. dianteira esquerda [kg]
m2 =   60.0;  % Susp. traseira esquerda [kg]
m3 =   85.0;  % Susp. dianteira direita [kg]
m4 =   60.0;  % Susp. traseira direita [kg]

% --- Inércias e Geometria ---
Ix =  946.0;   % Rolagem [kg.m²]
Iy = 4140.0;   % Arfagem [kg.m²]
a  =  1.524;   % Dist. CG - eixo dianteiro [m]
b  =  1.156;   % Dist. CG - eixo traseiro [m]
l  =  1.450;   % Largura [m]
w  =  l/2;
xa =  0.234;   % Posição assento - CG em x [m]
ya =  0.375;   % Posição assento - CG em y [m]
g  =  9.810;   % Gravidade [m/s²]

% --- Rigidez nominal da suspensão (FL = dianteira esquerda; os outros fixos) ---
ka  = 105000.0;  % Assento [N/m]
k1_nom = 87500.0;  % Dianteira esquerda (VARIA no DoE)
k2  =  51000.0;  % Traseira esquerda
k3  =  87500.0;  % Dianteira direita
k4  =  51000.0;  % Traseira direita
kt1 = 200000.0;  % Pneu 1
kt2 = 200000.0;  % Pneu 2
kt3 = 200000.0;  % Pneu 3
kt4 = 200000.0;  % Pneu 4

% --- Amortecimento nominal ---
ca   =   50.0;    % Assento
c1_nom = 1937.5;  % Dianteira esquerda (VARIA no DoE)
c2   = 1937.5;
c3   = 1937.5;
c4   = 1937.5;
ct1  = 0; ct2 = 0; ct3 = 0; ct4 = 0;

% --- Modelo Biodinâmico (13 GL) ---
m9=27.230; m10=5.906; m11=0.454; m12=1.362; m13=62.697;
m14=5.470; m15=5.2970; m16=2.002; m17=4.806; m18=1.084;
m19=3.5000; m20=1.500;

k9=25016; k10=877; k11=877; k12=877; k13=877; k1317=52621;
k14=67542; k15=67542; k16=52621; k17=52621; k18=52621;
k19=1800000; k20=156000;

c9=370.8; c10=292.3; c11=292.3; c12=292.3; c13=292.3; c1317=3581.6;
c14=3581.6; c15=3581.6; c16=3581.6; c17=3581.6; c18=3581.6;
c19=450; c20=340;

%% =========================================================================
% 2. MONTAGEM DO LOOP DoE
%==========================================================================
sim_id       = 0;
log_header   = {'sim_id','pista','velocidade_kmh','degradacao_pct',...
                'k1_Nm','c1_Nsm','cn','Gn0','rms_acc_chassi',...
                'rms_acc_assento','rms_acc_cerebro','n_pontos','dt','fs_efetiva'};
log_data     = {};

total_sims   = length(pista_classes)*length(velocidades_kmh)*length(degradacoes);
fprintf('=== DoE: %d simulações programadas ===\n', total_sims);
t_inicio_total = tic;

for ip = 1:length(pista_classes)
for iv = 1:length(velocidades_kmh)
for id = 1:length(degradacoes)

    sim_id   = sim_id + 1;
    pista    = pista_classes{ip};
    cn       = pista_cn(ip);
    vel      = velocidades_kmh(iv) / 3.6;   % converter para m/s
    deg_pct  = degradacoes(id);
    degf     = deg_pct / 100.0;             % fator de degradação [0..1]

    fprintf('[%3d/%d] Pista=%s | vel=%3.0f km/h | Degr=%3d%%  ... ', ...
            sim_id, total_sims, pista, velocidades_kmh(iv), deg_pct);
    t_sim = tic;

    %----------------------------------------------------------------------
    % 2a. Parâmetros degradados (APENAS suspensão dianteira esquerda - FL)
    %----------------------------------------------------------------------
    k1 = k1_nom * degf;   % Rigidez FL degradada
    c1 = c1_nom * degf;   % Amortecimento FL degradado

    %----------------------------------------------------------------------
    % 2b. Parâmetros de tempo (dt fixo em 0.001 s => fs = 1000 Hz)
    %----------------------------------------------------------------------
    % dt, fs e np são globais (fixados acima do loop)
    tempo  = linspace(0, T, np);

    % Parâmetros angulares da pista para esta velocidade
    wmin_p = 2*pi*vel*nmin;
    wmax_p = 2*pi*vel*nmax;
    Gn0    = (4^(cn+1)) * 1e-6;
    tdef   = (a + b) / vel;

    % Aviso se dt não satisfaz critério de Nyquist da pista (apenas informativo)
    fmax_pista = vel * nmax;
    if dt > 1/(10*fmax_pista)
        fprintf('[AVISO] dt=%.4f s pode ser insuficiente para vel=%d km/h (fmax_pista=%.1f Hz). Considere verificar.\n', ...
                dt, velocidades_kmh(iv), fmax_pista);
    end

    %----------------------------------------------------------------------
    % 2c. Matrizes de Massa, Rigidez e Amortecimento
    %----------------------------------------------------------------------
    M_mat = diag([mc, Ix, Iy, m1, m2, m3, m4, ma, ...
                  m9, m10, m11, m12, m13, m14, m15, ...
                  m16, m17, m18, m19, m20]);

    % Submatriz veicular (8x8)
    Kv = [ k1+k2+k3+k4+ka,    k1*w+k2*w-k3*w-k4*w+ka*ya,   -k1*a+k2*b-k3*a+k4*b-ka*xa,  -k1,    -k2,    -k3,    -k4,    -ka;
           k1*w+k2*w-k3*w-k4*w+ka*ya, k1*w^2+k2*w^2+k3*w^2+k4*w^2+ka*ya^2, -k1*w*a+k2*w*b+k3*w*a-k4*w*b-ka*ya*xa, -k1*w, -k2*w, k3*w, k4*w, -ka*ya;
          -k1*a+k2*b-k3*a+k4*b-ka*xa, -k1*w*a+k2*w*b+k3*w*a-k4*w*b-ka*ya*xa, k1*a^2+k2*b^2+k3*a^2+k4*b^2+ka*xa^2, k1*a, -k2*b, k3*a, -k4*b, ka*xa;
          -k1, -k1*w,  k1*a,  k1+kt1, 0,      0,      0,      0;
          -k2, -k2*w, -k2*b,  0,      k2+kt2, 0,      0,      0;
          -k3,  k3*w,  k3*a,  0,      0,      k3+kt3, 0,      0;
          -k4,  k4*w, -k4*b,  0,      0,      0,      k4+kt4, 0;
          -ka, -ka*ya, ka*xa,  0,      0,      0,      0,      ka+k9];

    Kb = [k16+k9+k10, -k10,      0,         0,          0,               0,       0,     -k16,       0,              0,         0,      0;
          -k10,        k10+k11,  -k11,       0,          0,               0,       0,      0,         0,              0,         0,      0;
           0,         -k11,       k11+k12,  -k12,        0,               0,       0,      0,         0,              0,         0,      0;
           0,          0,        -k12,       k12+k13,   -k13,             0,       0,      0,         0,              0,         0,      0;
           0,          0,         0,        -k13,        k14+k13+k1317,  -k14,    0,      0,        -k1317,           0,         0,      0;
           0,          0,         0,         0,          -k14,            k14+k15,-k15,   0,         0,              0,         0,      0;
           0,          0,         0,         0,           0,             -k15,    k15,    0,         0,              0,         0,      0;
          -k16,        0,         0,         0,           0,               0,      0,     k16+k17,  -k17,            0,         0,      0;
           0,          0,         0,         0,          -k1317,           0,      0,    -k17,       k1317+k17+k18,  -k18,      0,      0;
           0,          0,         0,         0,           0,               0,      0,     0,        -k18,            k18+k19,  -k19,   0;
           0,          0,         0,         0,           0,               0,      0,     0,         0,             -k19,       k19+k20,-k20;
           0,          0,         0,         0,           0,               0,      0,     0,         0,              0,        -k20,    k20];

    K_mat = [Kv, zeros(8,12); zeros(12,8), Kb];
    K_mat(8,9) = -k9; K_mat(9,8) = -k9;

    % Submatriz de amortecimento veicular (8x8)
    Cv = [ c1+c2+c3+c4+ca,    c1*w+c2*w-c3*w-c4*w+ca*ya,   -c1*a+c2*b-c3*a+c4*b-ca*xa,  -c1,    -c2,    -c3,    -c4,    -ca;
           c1*w+c2*w-c3*w-c4*w+ca*ya, c1*w^2+c2*w^2+c3*w^2+c4*w^2+ca*ya^2, -c1*w*a+c2*w*b+c3*w*a-c4*w*b-ca*ya*xa, -c1*w, -c2*w, c3*w, c4*w, -ca*ya;
          -c1*a+c2*b-c3*a+c4*b-ca*xa, -c1*w*a+c2*w*b+c3*w*a-c4*w*b-ca*ya*xa, c1*a^2+c2*b^2+c3*a^2+c4*b^2+ca*xa^2, c1*a, -c2*b, c3*a, -c4*b, ca*xa;
          -c1, -c1*w,  c1*a,  c1+ct1, 0,      0,      0,      0;
          -c2, -c2*w, -c2*b,  0,      c2+ct2, 0,      0,      0;
          -c3,  c3*w,  c3*a,  0,      0,      c3+ct3, 0,      0;
          -c4,  c4*w, -c4*b,  0,      0,      0,      c4+ct4, 0;
          -ca, -ca*ya, ca*xa,  0,      0,      0,      0,      ca+c9];

    Cb = [c16+c9+c10, -c10,     0,        0,         0,               0,      0,    -c16,      0,              0,        0,     0;
          -c10,        c10+c11, -c11,      0,         0,               0,      0,     0,        0,              0,        0,     0;
           0,         -c11,      c11+c12, -c12,       0,               0,      0,     0,        0,              0,        0,     0;
           0,          0,       -c12,      c12+c13,  -c13,             0,      0,     0,        0,              0,        0,     0;
           0,          0,        0,       -c13,       c14+c13+c1317,  -c14,   0,     0,       -c1317,           0,        0,     0;
           0,          0,        0,        0,         -c14,            c14+c15,-c15,  0,        0,              0,        0,     0;
           0,          0,        0,        0,          0,             -c15,   c15,   0,         0,              0,        0,     0;
          -c16,        0,        0,        0,          0,               0,     0,    c16+c17,  -c17,            0,        0,     0;
           0,          0,        0,        0,         -c1317,           0,     0,   -c17,       c1317+c17+c18, -c18,     0,     0;
           0,          0,        0,        0,          0,               0,     0,    0,         -c18,           c18+c19, -c19,  0;
           0,          0,        0,        0,          0,               0,     0,    0,          0,            -c19,      c19+c20,-c20;
           0,          0,        0,        0,          0,               0,     0,    0,          0,             0,        -c20,   c20];

    C_mat = [Cv, zeros(8,12); zeros(12,8), Cb];
    C_mat(8,9) = -c9; C_mat(9,8) = -c9;

    %----------------------------------------------------------------------
    % 2d. Condições iniciais (equilíbrio estático)
    %----------------------------------------------------------------------
    Fg = -g * [mc; Ix*0; Iy*0; m1; m2; m3; m4; ma; ...
               m9; m10; m11; m12; m13; m14; m15; m16; m17; m18; m19; m20];
    Fg(2) = 0; Fg(3) = 0;  % torques nulos
    Ug = K_mat \ Fg;

    %----------------------------------------------------------------------
    % 2e. Matrizes de excitação dos pneus
    %----------------------------------------------------------------------
    Ke = zeros(n_dof, 4);
    Ke(4,1)=kt1; Ke(5,2)=kt2; Ke(6,3)=kt3; Ke(7,4)=kt4;
    Ce = zeros(n_dof, 4);
    Ce(4,1)=ct1; Ce(5,2)=ct2; Ce(6,3)=ct3; Ce(7,4)=ct4;

    %----------------------------------------------------------------------
    % 2f. Geração do perfil de pista (semente por simulação)
    %----------------------------------------------------------------------
    rng(rng_seed_base + sim_id);  % semente única por ensaio
    Ub  = perfilestrada(vel, ww, no0, Gn0, nls, tdef, T, np, wmin_p, wmax_p);
    Ubp = [gradient(Ub(1,:),dt); gradient(Ub(2,:),dt); ...
           gradient(Ub(3,:),dt); gradient(Ub(4,:),dt)];

    %----------------------------------------------------------------------
    % 2g. Integração de Newmark
    %----------------------------------------------------------------------
    xt = zeros(n_dof, np);
    vt = zeros(n_dof, np);
    at = zeros(n_dof, np);
    F  = zeros(n_dof, np);

    xt(:,1) = Ug;
    F(:,1)  = Fg;
    at(:,1) = M_mat \ (F(:,1) - C_mat*vt(:,1) - K_mat*xt(:,1));

    T1 = ((1/(alfa*dt^2))*M_mat + (beta/(alfa*dt))*C_mat + K_mat) \ eye(n_dof);

    for i = 1:(np-1)
        F(:,i+1) = Fg + Ke*Ub(:,i+1) + Ce*Ubp(:,i+1);
        xt(:,i+1) = T1 * ( F(:,i+1) ...
            + M_mat*( (1/(alfa*dt^2))*xt(:,i) + (1/(alfa*dt))*vt(:,i) + (1/(2*alfa)-1)*at(:,i) ) ...
            + C_mat*( (beta/(alfa*dt))*xt(:,i) + (beta/alfa-1)*vt(:,i) + (beta/alfa-2)*(dt/2)*at(:,i) ) );
        at(:,i+1) = (1/(alfa*dt^2))*(xt(:,i+1)-xt(:,i)) - (1/(alfa*dt))*vt(:,i) - (1/(2*alfa)-1)*at(:,i);
        vt(:,i+1) = vt(:,i) + (1-beta)*dt*at(:,i) + beta*dt*at(:,i+1);
    end

    %----------------------------------------------------------------------
    % 2h. Aceleração no piso do passageiro
    %----------------------------------------------------------------------
    xfloor = xt(1,:) + ya*xt(3,:) - xa*xt(2,:);
    afloor  = gradient(gradient(xfloor, dt), dt);

    %----------------------------------------------------------------------
    % 2i. Métricas RMS
    %----------------------------------------------------------------------
    rms_chassi  = rms(at(1,:));
    rms_assento = rms(at(8,:));
    rms_cerebro = rms(at(20,:));

    %----------------------------------------------------------------------
    % 2j. Salvar resultados em .mat
    %----------------------------------------------------------------------
    fname = sprintf('%s/sim_%03d_pista%s_vel%03d_deg%03d.mat', ...
                    output_dir, sim_id, pista, velocidades_kmh(iv), deg_pct);
    save(fname, ...
        'sim_id','pista','cn','velocidades_kmh','iv','deg_pct','degf', ...
        'k1','c1','k1_nom','c1_nom','vel', ...
        'tempo','dt','fs','np','T', ...
        'at','vt','xt','Ub','Ubp','afloor', ...
        'rms_chassi','rms_assento','rms_cerebro', ...
        '-v7.3');

    %----------------------------------------------------------------------
    % 2k. Log
    %----------------------------------------------------------------------
    log_data{end+1} = {sim_id, pista, velocidades_kmh(iv), deg_pct, ...
                       k1, c1, cn, Gn0, ...
                       rms_chassi, rms_assento, rms_cerebro, ...
                       np, dt, fs};

    t_elapsed = toc(t_sim);
    fprintf('OK (%.1f s) | rms_chass=%.4f | rms_seat=%.4f\n', ...
            t_elapsed, rms_chassi, rms_assento);

end % degradação
end % velocidade
end % pista

%% =========================================================================
% 3. SALVAR LOG CSV
%==========================================================================
log_file = fullfile(output_dir, 'doe_log.csv');
fid = fopen(log_file, 'w');
fprintf(fid, '%s,', log_header{1:end-1});
fprintf(fid, '%s\n', log_header{end});
for i = 1:length(log_data)
    row = log_data{i};
    fprintf(fid, '%d,%s,%d,%d,%.2f,%.2f,%d,%.6e,%.6e,%.6e,%.6e,%d,%.6e,%.2f\n', ...
        row{1}, row{2}, row{3}, row{4}, row{5}, row{6}, row{7}, row{8}, ...
        row{9}, row{10}, row{11}, row{12}, row{13}, row{14});
end
fclose(fid);
fprintf('\nLog salvo em: %s\n', log_file);

%% =========================================================================
% 4. EXPORTAR DATASET CONSOLIDADO (.mat) PARA DATABRICKS
%    (estrutura tabular: cada linha = uma janela de tempo de uma simulação)
%==========================================================================
fprintf('\nConsolidando dataset para exportação...\n');

% Parâmetros de janelamento para o dataset de ML
win_s   = 1.0;   % duração da janela [s]
stride_s = 0.5;  % passo do janelamento [s]

feature_names = {'sim_id','pista_cn','vel_kmh','deg_pct','k1_Nm','c1_Nsm', ...
                 'rms_acc_chassi_win','rms_acc_assento_win','rms_acc_cerebro_win', ...
                 'peak_acc_assento','kurtosis_assento','crest_assento'};

all_rows = [];

for i = 1:length(log_data)
    row = log_data{i};
    sid  = row{1};
    pit  = row{7};   % cn
    vel_k = row{3};
    dgp  = row{4};
    k1v  = row{5};
    c1v  = row{6};

    % Carregar arquivo .mat correspondente
    fname = sprintf('%s/sim_%03d_pista%s_vel%03d_deg%03d.mat', ...
                    output_dir, sid, row{2}, vel_k, dgp);
    d = load(fname, 'at');

    a_chass  = d.at(1,:);
    a_seat   = d.at(8,:);
    a_brain  = d.at(20,:);
    % dt é fixo (0.001 s) — não precisa recarregar do arquivo

    win_pts    = round(win_s / dt);
    stride_pts = round(stride_s / dt);
    npts = length(a_seat);

    idx = 1;
    while (idx + win_pts - 1) <= npts
        seg_chass = a_chass(idx:idx+win_pts-1);
        seg_seat  = a_seat(idx:idx+win_pts-1);
        seg_brain = a_brain(idx:idx+win_pts-1);

        rms_c = rms(seg_chass);
        rms_s = rms(seg_seat);
        rms_b = rms(seg_brain);
        pk_s  = max(abs(seg_seat));
        kurt_s = kurtosis(seg_seat);
        crest_s = pk_s / (rms_s + 1e-12);

        all_rows = [all_rows; sid, pit, vel_k, dgp, k1v, c1v, ...
                    rms_c, rms_s, rms_b, pk_s, kurt_s, crest_s];
        idx = idx + stride_pts;
    end
end

% Salvar como tabela MATLAB e CSV
T_dataset = array2table(all_rows, 'VariableNames', feature_names);
save(fullfile(output_dir, 'dataset_ML.mat'), 'T_dataset', 'feature_names');
writetable(T_dataset, fullfile(output_dir, 'dataset_ML.csv'));

t_total = toc(t_inicio_total);
fprintf('\n=== CONCLUÍDO ===\n');
fprintf('Total de simulações: %d\n', sim_id);
fprintf('Total de janelas (amostras ML): %d\n', height(T_dataset));
fprintf('Tempo total: %.1f min\n', t_total/60);
fprintf('Arquivos salvos em: %s/\n', output_dir);
fprintf('  -> doe_log.csv        (metadados de cada simulação)\n');
fprintf('  -> dataset_ML.csv     (features janeladas para ML)\n');
fprintf('  -> dataset_ML.mat     (tabela MATLAB - T_dataset)\n');
fprintf('  -> sim_XXX_*.mat      (séries temporais completas - 20 DOFs)\n');
fprintf('\nParâmetros fixos: dt=%.3f s | fs=%d Hz | np=%d pts/sim\n', dt, round(fs), np);
