"""
=============================================================================
SIMULADOR DO MODELO DE 20 GRAUS DE LIBERDADE — TCC Gabriel S. Mozel
=============================================================================
Modelo de massas concentradas de Fedatto (2019): veiculo completo, assento e
ocupante sentado. Linear, com matrizes constantes:

    M u'' + C u' + K u = F(t),   F(t) = Fg + Ke Ub(t)

Graus de liberdade (GL; indice Python = GL - 1):
    GL 1        translacao vertical do chassi (mc)
    GL 2 e 3    rolagem (Ix) e arfagem (Iy) do chassi
    GL 4 a 7    rodas dianteira esquerda, traseira esquerda, dianteira
                direita e traseira direita (m1 a m4)
    GL 8        assento (ma), onde fica o acelerometro do sistema final
    GL 9 a 20   ocupante, 12 massas da pelve (GL 9) a cabeca (GL 20)

A degradacao reduz rigidez e amortecimento da suspensao dianteira esquerda
pelo mesmo fator: k1 = k1_nom*s/100 e c1 = c1_nom*s/100, com s a saude.

Copia, para a pipeline final rodar sozinha, do que a campanha final usa de
1_simulacao/DoE_Simulacoes.py (parametros e build_matrices, ja com as
correcoes de 10/09/2026 em Kv e m13) e de 2_atributos/gerar_dataset_mfcc.py
(simular). Os calculos sao os mesmos, na mesma ordem. Se o simulador do
projeto for corrigido, esta copia precisa ser corrigida tambem.
=============================================================================
"""
import numpy as np                                    # álgebra linear: matrizes, solve, inv

from perfilestrada import perfilestrada               # gerador do perfil de via desta pasta

# =============================================================================
# 0. Níveis da campanha e parâmetros da simulação
# =============================================================================
pista_classes = ["A", "B", "C", "D"]                  # classes de via ISO 8608 simuladas
pista_cn      = [1, 2, 3, 4]                          # número de cada classe: 1=A, 2=B, 3=C, 4=D
degradacoes   = [100, 90, 80, 70, 60, 50]             # níveis de saúde da suspensão [%]

T     = 30.0                                          # duração de cada simulação [s]
dt    = 0.001                                         # passo de tempo fixo [s]
fs    = 1.0 / dt                                      # taxa de amostragem resultante: 1000 Hz
n_pts = round(T / dt)                                 # 30 000 instantes por simulação
alfa  = 0.25                                          # parâmetro β de Newmark (aceleração média constante)
beta  = 0.5                                           # parâmetro γ de Newmark

no0  = 0.1                                            # frequência espacial de referência n0 da ISO 8608 [ciclo/m]
ww   = 2.0                                            # expoente w da PSD da via
nmin = 0.01                                           # menor frequência espacial sintetizada [ciclo/m]
nmax = 2.5                                            # maior frequência espacial sintetizada [ciclo/m]
nls  = 500                                            # número de senoides (linhas espectrais) de cada perfil

# =============================================================================
# 1. Parâmetros do veículo, do assento e do ocupante (Fedatto, 2019)
# =============================================================================
n_dof = 20                                            # graus de liberdade do modelo

mc = 2160.0                                           # massa suspensa, o chassi [kg]
ma =   25.0                                           # massa do assento [kg]
m1 =   85.0                                           # roda dianteira esquerda, massa não suspensa [kg]
m2 =   60.0                                           # roda traseira esquerda [kg]
m3 =   85.0                                           # roda dianteira direita [kg]
m4 =   60.0                                           # roda traseira direita [kg]

Ix =  946.0                                           # momento de inércia de rolagem do chassi [kg·m²]
Iy = 4140.0                                           # momento de inércia de arfagem do chassi [kg·m²]
a  =  1.524                                           # distância do centro de massa ao eixo dianteiro [m]
b  =  1.156                                           # distância do centro de massa ao eixo traseiro [m]
l  =  1.450                                           # bitola [m]
w_veh = l / 2                                         # meia bitola: braço lateral de cada roda [m]
xa =  0.234                                           # assento: distância à frente do centro de massa [m]
ya =  0.375                                           # assento: distância para o lado esquerdo [m]
g  =  9.810                                           # aceleração da gravidade [m/s²]

ka     = 105000.0                                     # rigidez do assento [N/m]
k1_nom =  87500.0                                     # mola dianteira esquerda nominal, a que degrada [N/m]
k2     =  51000.0                                     # mola traseira esquerda [N/m]
k3     =  87500.0                                     # mola dianteira direita [N/m]
k4     =  51000.0                                     # mola traseira direita [N/m]
kt1 = kt2 = kt3 = kt4 = 200000.0                      # rigidez dos 4 pneus [N/m]

ca     =    50.0                                      # amortecimento do assento [N·s/m]
c1_nom =  1937.5                                      # amortecedor dianteiro esquerdo nominal, o que degrada [N·s/m]
c2 = c3 = c4 = 1937.5                                 # amortecedores das outras três rodas [N·s/m]
ct1 = ct2 = ct3 = ct4 = 0.0                           # pneus sem amortecimento

# ocupante: massas [kg] dos GL 9 a 20, e rigidezes [N/m] e amortecimentos [N·s/m] das ligações entre eles
m9=27.230; m10=5.906;  m11=0.454;  m12=1.362; m13=32.697            # massas dos GL 9 (pelve) a 13; m13 corrigida em 10/09 (era 62,697)
m14=5.470; m15=5.2970; m16=2.002;  m17=4.806; m18=1.084             # massas dos GL 14 a 18
m19=3.500; m20=1.500                                                 # massas dos GL 19 e 20 (cabeça)

k9=25016;  k10=877;    k11=877;    k12=877;   k13=877;    k1317=52621  # k9: assento–GL 9; k10 a k13: cadeia GL 9-10-11-12-13; k1317: GL 13–17
k14=67542; k15=67542;  k16=52621;  k17=52621; k18=52621                # k14 e k15: GL 13-14-15; k16: GL 9–16; k17 e k18: GL 16-17-18
k19=1800000; k20=156000                                                 # k19: GL 18–19; k20: GL 19–20

c9=370.8;  c10=292.3;  c11=292.3;  c12=292.3; c13=292.3;  c1317=3581.6  # amortecimentos nas mesmas ligações de k9 a k13 e k1317
c14=3581.6; c15=3581.6; c16=3581.6; c17=3581.6; c18=3581.6              # amortecimentos nas ligações de k14 a k18
c19=450.0; c20=340.0                                                    # amortecimentos nas ligações de k19 e k20


# =============================================================================
# 2. Matrizes de massa, rigidez e amortecimento
# =============================================================================
def build_matrices(k1, c1):                           # monta M, K e C com a mola k1 e o amortecedor c1 da suspensão degradada
    """Monta M, K e C para os parâmetros de suspensão fornecidos."""
    M_mat = np.diag([mc, Ix, Iy, m1, m2, m3, m4, ma,  # massa diagonal: chassi, rolagem, arfagem, 4 rodas e assento (GL 1 a 8),
                     m9, m10, m11, m12, m13, m14, m15, #   ocupante, GL 9 a 15,
                     m16, m17, m18, m19, m20])         #   e GL 16 a 20

    Kv = np.array([                                   # rigidez do veículo e do assento: bloco 8x8 dos GL 1 a 8
        [k1+k2+k3+k4+ka,           k1*w_veh+k2*w_veh-k3*w_veh-k4*w_veh+ka*ya,   -k1*a+k2*b-k3*a+k4*b-ka*xa,  -k1,     -k2,     -k3,     -k4,     -ka    ],  # GL 1, vertical: soma das 4 molas e do assento; acoplamentos com rolagem e arfagem pelos braços
        [k1*w_veh+k2*w_veh-k3*w_veh-k4*w_veh+ka*ya, k1*w_veh**2+k2*w_veh**2+k3*w_veh**2+k4*w_veh**2+ka*ya**2, -k1*w_veh*a+k2*w_veh*b+k3*w_veh*a-k4*w_veh*b-ka*ya*xa, -k1*w_veh, -k2*w_veh,  k3*w_veh,  k4*w_veh, -ka*ya ],  # GL 2, rolagem: rodas esquerdas no braço +w_veh, direitas em -w_veh, assento em +ya
        [-k1*a+k2*b-k3*a+k4*b-ka*xa, -k1*w_veh*a+k2*w_veh*b+k3*w_veh*a-k4*w_veh*b-ka*ya*xa, k1*a**2+k2*b**2+k3*a**2+k4*b**2+ka*xa**2,  k1*a, -k2*b,  k3*a, -k4*b,  ka*xa ],  # GL 3, arfagem: rodas dianteiras no braço -a, traseiras em +b, assento em -xa
        [-k1, -k1*w_veh,  k1*a,   k1+kt1, 0,       0,       0,       0     ],  # GL 4, roda DE: mola k1 (a degradada) até o chassi e pneu kt1 até a via
        [-k2, -k2*w_veh, -k2*b,   0,       k2+kt2,  0,       0,       0     ],  # GL 5, roda TE: mola k2 e pneu kt2
        [-k3,  k3*w_veh,  k3*a,   0,       0,       k3+kt3,  0,       0     ],  # GL 6, roda DD: mola k3 e pneu kt3
        [-k4,  k4*w_veh, -k4*b,   0,       0,       0,       k4+kt4,  0     ],  # GL 7, roda TD: mola k4 e pneu kt4
        [-ka, -ka*ya,     ka*xa,   0,       0,       0,       0,       ka+k9 ],  # GL 8, assento: mola ka até o chassi e k9 até a pelve (GL 9)
    ])                                                # fim do bloco do veículo

    Kb = np.array([                                   # rigidez do ocupante: bloco 12x12 dos GL 9 a 20
        [ k16+k9+k10, -k10,      0,         0,              0,                0,      0,    -k16,      0,               0,         0,      0    ],  # GL 9, pelve: k9 ao assento, k10 ao GL 10, k16 ao GL 16
        [-k10,         k10+k11,  -k11,       0,              0,                0,      0,     0,        0,               0,         0,      0    ],  # GL 10: k10 ao GL 9, k11 ao GL 11
        [ 0,          -k11,       k11+k12,  -k12,            0,                0,      0,     0,        0,               0,         0,      0    ],  # GL 11: k11 ao GL 10, k12 ao GL 12
        [ 0,           0,        -k12,       k12+k13,       -k13,              0,      0,     0,        0,               0,         0,      0    ],  # GL 12: k12 ao GL 11, k13 ao GL 13
        [ 0,           0,         0,        -k13,            k14+k13+k1317,   -k14,   0,     0,       -k1317,            0,         0,      0    ],  # GL 13: k13 ao GL 12, k14 ao GL 14, k1317 ao GL 17
        [ 0,           0,         0,         0,             -k14,              k14+k15,-k15,  0,        0,               0,         0,      0    ],  # GL 14: k14 ao GL 13, k15 ao GL 15
        [ 0,           0,         0,         0,              0,               -k15,   k15,   0,         0,               0,         0,      0    ],  # GL 15: só k15 ao GL 14 (fim da cadeia)
        [-k16,         0,         0,         0,              0,                0,      0,     k16+k17, -k17,             0,         0,      0    ],  # GL 16: k16 ao GL 9, k17 ao GL 17
        [ 0,           0,         0,         0,             -k1317,            0,      0,    -k17,      k1317+k17+k18,  -k18,      0,      0    ],  # GL 17: k1317 ao GL 13, k17 ao GL 16, k18 ao GL 18
        [ 0,           0,         0,         0,              0,                0,      0,     0,        -k18,            k18+k19,  -k19,   0    ],  # GL 18: k18 ao GL 17, k19 ao GL 19
        [ 0,           0,         0,         0,              0,                0,      0,     0,         0,             -k19,       k19+k20,-k20 ],  # GL 19: k19 ao GL 18, k20 ao GL 20
        [ 0,           0,         0,         0,              0,                0,      0,     0,         0,              0,         -k20,   k20  ],  # GL 20, cabeça: só k20 ao GL 19
    ])                                                # fim do bloco do ocupante

    K_mat = np.block([[Kv, np.zeros((8, 12))],        # rigidez 20x20: veículo e assento no canto superior esquerdo,
                      [np.zeros((12, 8)), Kb]])       #   ocupante no inferior direito
    K_mat[7, 8] = -k9                                 # acopla assento (GL 8) e pelve (GL 9) pela mola k9
    K_mat[8, 7] = -k9                                 # termo simétrico

    Cv = np.array([                                   # amortecimento do veículo e do assento: mesma estrutura de Kv
        [c1+c2+c3+c4+ca,           c1*w_veh+c2*w_veh-c3*w_veh-c4*w_veh+ca*ya,   -c1*a+c2*b-c3*a+c4*b-ca*xa,  -c1,     -c2,     -c3,     -c4,     -ca    ],  # GL 1, vertical
        [c1*w_veh+c2*w_veh-c3*w_veh-c4*w_veh+ca*ya, c1*w_veh**2+c2*w_veh**2+c3*w_veh**2+c4*w_veh**2+ca*ya**2, -c1*w_veh*a+c2*w_veh*b+c3*w_veh*a-c4*w_veh*b-ca*ya*xa, -c1*w_veh, -c2*w_veh,  c3*w_veh,  c4*w_veh, -ca*ya ],  # GL 2, rolagem
        [-c1*a+c2*b-c3*a+c4*b-ca*xa, -c1*w_veh*a+c2*w_veh*b+c3*w_veh*a-c4*w_veh*b-ca*ya*xa, c1*a**2+c2*b**2+c3*a**2+c4*b**2+ca*xa**2,  c1*a, -c2*b,  c3*a, -c4*b,  ca*xa ],  # GL 3, arfagem
        [-c1, -c1*w_veh,  c1*a,   c1+ct1, 0,       0,       0,       0     ],  # GL 4, roda DE: amortecedor c1 (o degradado); ct1 = 0
        [-c2, -c2*w_veh, -c2*b,   0,       c2+ct2,  0,       0,       0     ],  # GL 5, roda TE
        [-c3,  c3*w_veh,  c3*a,   0,       0,       c3+ct3,  0,       0     ],  # GL 6, roda DD
        [-c4,  c4*w_veh, -c4*b,   0,       0,       0,       c4+ct4,  0     ],  # GL 7, roda TD
        [-ca, -ca*ya,     ca*xa,   0,       0,       0,       0,       ca+c9 ],  # GL 8, assento: ca até o chassi e c9 até a pelve
    ])                                                # fim do bloco do veículo

    Cb = np.array([                                   # amortecimento do ocupante: mesma estrutura de Kb
        [ c16+c9+c10, -c10,      0,         0,              0,                0,      0,    -c16,      0,               0,         0,      0    ],  # GL 9, pelve
        [-c10,         c10+c11,  -c11,       0,              0,                0,      0,     0,        0,               0,         0,      0    ],  # GL 10
        [ 0,          -c11,       c11+c12,  -c12,            0,                0,      0,     0,        0,               0,         0,      0    ],  # GL 11
        [ 0,           0,        -c12,       c12+c13,       -c13,              0,      0,     0,        0,               0,         0,      0    ],  # GL 12
        [ 0,           0,         0,        -c13,            c14+c13+c1317,   -c14,   0,     0,       -c1317,            0,         0,      0    ],  # GL 13
        [ 0,           0,         0,         0,             -c14,              c14+c15,-c15,  0,        0,               0,         0,      0    ],  # GL 14
        [ 0,           0,         0,         0,              0,               -c15,   c15,   0,         0,               0,         0,      0    ],  # GL 15
        [-c16,         0,         0,         0,              0,                0,      0,     c16+c17, -c17,             0,         0,      0    ],  # GL 16
        [ 0,           0,         0,         0,             -c1317,            0,      0,    -c17,      c1317+c17+c18,  -c18,      0,      0    ],  # GL 17
        [ 0,           0,         0,         0,              0,                0,      0,     0,        -c18,            c18+c19,  -c19,   0    ],  # GL 18
        [ 0,           0,         0,         0,              0,                0,      0,     0,         0,             -c19,       c19+c20,-c20 ],  # GL 19
        [ 0,           0,         0,         0,              0,                0,      0,     0,         0,              0,         -c20,   c20  ],  # GL 20, cabeça
    ])                                                # fim do bloco do ocupante

    C_mat = np.block([[Cv, np.zeros((8, 12))],        # amortecimento 20x20, montado como K_mat
                      [np.zeros((12, 8)), Cb]])       #   ocupante no bloco inferior
    C_mat[7, 8] = -c9                                 # acopla assento e pelve pelo amortecedor c9
    C_mat[8, 7] = -c9                                 # termo simétrico

    return M_mat, K_mat, C_mat                        # as três matrizes 20x20


# =============================================================================
# 3. Uma simulação: integração de Newmark
# =============================================================================
def simular(pista_idx: int, vel_kmh: float, deg_pct: int, road_seed: int):  # roda 30 s e devolve as acelerações do chassi e do assento
    """Roda uma simulação e devolve (a_chassi, a_assento). Física: mesma de
    DoE_Simulacoes.run_doe — matrizes, Newmark-β e índices de DOF idênticos."""
    cn   = pista_cn[pista_idx]                        # número da classe de via (1 a 4)
    vel  = vel_kmh / 3.6                              # velocidade em m/s
    degf = deg_pct / 100.0                            # saúde como fração (0,5 a 1)

    k1 = k1_nom * degf                                # mola dianteira esquerda degradada
    c1 = c1_nom * degf                                # amortecedor degradado pelo mesmo fator

    wmin_p = 2 * np.pi * vel * nmin                   # menor frequência angular da via nessa velocidade, ω = 2πvn [rad/s]
    wmax_p = 2 * np.pi * vel * nmax                   # maior frequência angular [rad/s]
    Gn0    = (4 ** (cn + 1)) * 1e-6                   # G_d(n0) da classe: a média geométrica da norma (16, 64, 256, 1024 ×10⁻⁶ m³)
    tdef   = (a + b) / vel                            # tempo entre a passagem do eixo dianteiro e a do traseiro pelo mesmo ponto [s]

    M_mat, K_mat, C_mat = build_matrices(k1, c1)      # matrizes com a suspensão degradada

    Fg = -g * np.array([mc, 0.0, 0.0, m1, m2, m3, m4, ma,   # peso de cada GL, para baixo; rolagem e arfagem sem torque
                        m9, m10, m11, m12, m13, m14,         #   ocupante, GL 9 a 14
                        m15, m16, m17, m18, m19, m20])       #   ocupante, GL 15 a 20
    Ug = np.linalg.solve(K_mat, Fg)                   # equilíbrio estático sob o peso: K·u = Fg

    Ke = np.zeros((n_dof, 4))                         # leva o deslocamento da via sob os 4 pneus às forças nas rodas
    Ke[3, 0] = kt1; Ke[4, 1] = kt2; Ke[5, 2] = kt3; Ke[6, 3] = kt4  # cada pneu, de rigidez kt, liga sua roda (GL 4 a 7) à via

    Ub = perfilestrada(vel, ww, no0, Gn0, nls, tdef, T,  # perfil de via sob os pneus (4 x n_pts), na ordem DE, TE, DD, TD,
                       n_pts, wmin_p, wmax_p, seed=road_seed)  #   sorteado com a semente da via desta simulação

    xt = np.zeros((n_dof, n_pts))                     # deslocamento de cada GL em cada instante
    vt = np.zeros((n_dof, n_pts))                     # velocidades
    at = np.zeros((n_dof, n_pts))                     # acelerações
    F  = np.zeros((n_dof, n_pts))                     # forças externas

    xt[:, 0] = Ug                                     # começa no equilíbrio estático
    F[:, 0]  = Fg                                     # força inicial: só o peso
    at[:, 0] = np.linalg.solve(M_mat, F[:, 0] - C_mat @ vt[:, 0] - K_mat @ xt[:, 0])  # aceleração inicial pela equação do movimento (≈ 0 no equilíbrio)

    K_eff = (1.0 / (alfa * dt**2)) * M_mat + (beta / (alfa * dt)) * C_mat + K_mat  # rigidez efetiva de Newmark
    T1    = np.linalg.inv(K_eff)                      # invertida uma vez só, porque o passo é fixo

    cm1 = 1.0 / (alfa * dt**2); cm2 = 1.0 / (alfa * dt); cm3 = 1.0 / (2.0 * alfa) - 1.0     # coeficientes de Newmark que multiplicam M
    cc1 = beta / (alfa * dt);   cc2 = beta / alfa - 1.0; cc3 = (beta / alfa - 2.0) * (dt / 2.0)  # coeficientes que multiplicam C

    for i in range(n_pts - 1):                        # avança um passo de tempo por iteração
        xi = xt[:, i]; vi = vt[:, i]; ai = at[:, i]   # estado no instante i
        F[:, i + 1] = Fg + Ke @ Ub[:, i + 1]          # força em i+1: peso mais a via empurrando os pneus
        rhs = (F[:, i + 1]                            # lado direito de Newmark: a força externa,
               + M_mat @ (cm1 * xi + cm2 * vi + cm3 * ai)   #   mais o termo inercial do estado i
               + C_mat @ (cc1 * xi + cc2 * vi + cc3 * ai))  #   mais o termo de amortecimento
        xt[:, i + 1] = T1 @ rhs                       # deslocamentos em i+1
        at[:, i + 1] = cm1 * (xt[:, i + 1] - xi) - cm2 * vi - cm3 * ai       # acelerações em i+1
        vt[:, i + 1] = vi + (1 - beta) * dt * ai + beta * dt * at[:, i + 1]  # velocidades em i+1

    return at[0, :], at[7, :]                         # aceleração do chassi (GL 1) e do assento (GL 8) [m/s²]
