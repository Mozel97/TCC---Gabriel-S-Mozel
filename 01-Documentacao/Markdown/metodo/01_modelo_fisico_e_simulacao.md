# 01. Modelo físico e simulação

Condensa os antigos `02_fundamentacao_modelo_fisico.md` e `03_metodologia_geracao_dados.md`
(Seção 3.2) com as correções de 10/09/2026. Código: `02-Scripts/Python/1_simulacao/`
(`DoE_Simulacoes.py`, `perfilestrada.py`); versão MATLAB em `02-Scripts/MATLAB/simulacao/`;
base validada em `02-Scripts/MATLAB/base_Fedatto/Carro_biod.m`.

## 1.1 Modelo de 20 graus de liberdade

Modelo de massas concentradas de Fedatto (2019): veículo completo de 7 GL acoplado a assento
e ocupante (13 GL). Hipótese de linearidade (pequenos deslocamentos em torno do equilíbrio
estático), com matrizes constantes:

$$\mathbf{M}\ddot{\mathbf{u}} + \mathbf{C}\dot{\mathbf{u}} + \mathbf{K}\mathbf{u} = \mathbf{F}(t)$$

| Índice (MATLAB) | `at[...]` (Python) | Grau de liberdade | Massa ou inércia |
|---|---|---|---|
| 1 | `at[0]` | translação vertical da carroceria (chassi) | *m*c = 2160 kg |
| 2 | `at[1]` | rolagem | *I*x = 946 kg·m² |
| 3 | `at[2]` | arfagem | *I*y = 4140 kg·m² |
| 4 a 7 | `at[3]` a `at[6]` | massas não suspensas (DE, TE, DD, TD) | 85 / 60 / 85 / 60 kg |
| 8 | `at[7]` | assento (ponto do acelerômetro do sistema final) | *m*a = 25 kg |
| 9 a 20 | `at[8]` a `at[19]` | ocupante, 12 massas da pelve à cabeça (GL 20) | 91,308 kg no total |

Massas do ocupante (`m9` a `m20`): 27,230; 5,906; 0,454; 1,362; **32,697**; 5,470; 5,297;
2,002; 4,806; 1,084; 3,500; 1,500 kg. O valor de `m13` foi corrigido em 10/09 (ver 1.6).

Parâmetros nominais: *a* = 1,524 m, *b* = 1,156 m, bitola *l* = 1,450 m, assento em
(*x*a, *y*a) = (0,234; 0,375) m; *k*1,nom = *k*3 = 87 500 N/m, *k*2 = *k*4 = 51 000 N/m,
*k*a = 105 000 N/m, pneus *k*t = 200 000 N/m; *c*1,nom = *c*2 = *c*3 = *c*4 = 1937,5 N·s/m,
*c*a = 50 N·s/m, pneus sem amortecimento (*c*t = 0). A matriz **C** é montada a partir dos
amortecedores discretos e **não é proporcional** a **M** e **K**: os modos são complexos.

Condição inicial: equilíbrio estático, **u**(0) = **K**⁻¹**F**g, com **F**g o peso próprio
(torques de rolagem e arfagem nulos) e **u̇**(0) = 0. A via entra pelos pneus:
**F**(t) = **F**g + **K**e **U**b(t), com **K**e(3+*i*, *i*) = *k*t*i*.

Sinais usados: chassi `at[0]` (acelerômetro do veículo, só na configuração de referência) e
assento `at[7]` (sistema final). A cabeça `at[19]` existe no modelo, mas não é medível em
campo e nunca entra nos modelos.

## 1.2 Degradação

Defeito idealizado: rigidez e amortecimento da suspensão dianteira esquerda caem juntos,

$$k_1 = k_{1,\mathrm{nom}}\,\frac{s}{100}, \qquad c_1 = c_{1,\mathrm{nom}}\,\frac{s}{100}, \qquad s \in [50, 100]\ \%$$

com *s* a saúde (100 menos a degradação). É hipótese de modelagem: vazamento de óleo reduz
sobretudo o amortecimento, fadiga de mola sobretudo a rigidez, e folgas são não lineares.

Num oscilador isolado a frequência variaria com √*s* (29 % entre 100 e 50 %). No modelo
completo o efeito é menor, porque a suspensão degradada é só uma das rigidezes de cada modo.
Análise modal (`4_avaliacao/Analise_Modal.py`, `03-QA/metricas/modos_20gl.csv` e
`analise_modal.csv`):

| Modo | Natureza | *f* a 100 % | *f* a 50 % | Variação | ζ a 100 e 50 % |
|---|---|---|---|---|---|
| 2 | rolagem e arfagem da carroceria | 1,603 Hz | 1,362 Hz | −15,0 % | 0,105 e 0,093 |
| 4 | vertical, acoplado ao ocupante | 1,964 Hz | 1,911 Hz | −2,7 % | não unívoca (modo fortemente complexo) |
| 8 | salto da roda degradada | 9,297 Hz | 8,541 Hz | −8,1 % | 0,206 e 0,111 |

Nos outros 17 modos a variação não passa de 0,2 %. A aproximação de 1 GL
*f*roda ≈ (1/2π)√((*k*1 + *k*t)/*m*1) dá 9,26 e 8,52 Hz.

> Histórico: documentos anteriores a 02/10 citavam um modo de corpo de "1,50 → 1,06 Hz",
> obtido pela raiz de um oscilador isolado e não pela solução do problema de autovalores.
> Esses valores foram retirados.

As perdas de rigidez e de amortecimento agem em sentidos opostos sobre o valor eficaz do
assento (só amortecimento a 50 %: +16 %; só rigidez a 50 %: −14 %), de modo que a degradação
conjunta muda pouco a amplitude (−7,5 % na via C a 80 km/h) e redistribui a energia em
frequência. Daí a escolha de descritores espectrais.

## 1.3 Integração numérica

Newmark com aceleração média (*α* = 0,25, *β* = 0,5), incondicionalmente estável. A matriz
efetiva **K**ef = **M**/(*α*Δ*t*²) + *β***C**/(*α*Δ*t*) + **K** é invertida uma vez por
simulação. Duração 30 s, passo fixo Δ*t* = 1 ms (*f*s = 1 kHz, 30 000 pontos).

O passo dá 20 pontos por período a 50 Hz, limite da banda de análise. O modo de 237 Hz dos GL
18 e 19 do ocupante recebe só 4,2 pontos por período e aparece com período 16 % mais longo.
Efeito medido (`4_avaliacao/Sensibilidade_Passo.py`, `03-QA/metricas/sensibilidade_passo.csv`):
dez casos com Δ*t* = 1 e 0,1 ms, vias B, C e D, 20 a 120 km/h. A saúde estimada pelo sistema
final variou no máximo 0,54 p.p. (média 0,25), e a classe de via não mudou.

A base MATLAB usa Δ*t* = 1/(10 *v* *n*max), que depende da velocidade (139 a 833 Hz). O passo
fixo é uma diferença deliberada: mantém a mesma taxa de amostragem em todas as velocidades.

## 1.4 Perfil de via (ISO 8608)

$$G_d(n) = G_d(n_0)\,(n/n_0)^{-w}, \qquad n_0 = 0{,}1 \text{ ciclo/m}, \quad w = 2$$

$$G_d(n_0) = 4^{(c_n+1)}\times 10^{-6}\ \mathrm{m^3}, \qquad c_n = 1, 2, 3, 4 \text{ para as classes A, B, C, D}$$

Cada classe tem o quádruplo da densidade espectral da anterior, ou seja, o dobro da amplitude
eficaz. A velocidade converte frequência espacial em temporal (*f* = *v n*): é um fator de
escala do eixo de frequência da excitação e por isso entra nos modelos.

Síntese (`perfilestrada.py`): soma de *N*ls = 500 senoides com fases sorteadas, na banda de
0,01 a 2,5 ciclos/m. Trilhas esquerda e direita parcialmente correlacionadas (coerência
γ(*f*) = *c*tf²/(*c*tf² + (*f*/*v*)²), *c*tf = 0,2 m⁻¹). O eixo traseiro repete o dianteiro com
atraso (*a* + *b*)/*v*.

## 1.5 Aleatoriedade

A única fonte aleatória são as fases das senoides. Não há ruído de sensor no simulador: os
estudos de ruído foram feitos à parte (`4_avaliacao/Robustez_Aquisicao.py`).

Semente do perfil:

$$\text{road\_seed} = \text{seed\_base} + 1 + \lfloor (\text{sim\_id}-1)/\text{seed\_group\_size} \rfloor$$

Com `seed_group_size` igual ao número de níveis de saúde (laço mais interno), as simulações de
um mesmo par (via, velocidade) compartilham a realização de via. É um delineamento **pareado**,
que isola o efeito da degradação (Seção 2.3 de `02_dados_e_campanhas.md`).

Na base MATLAB, `perfilestrada.m` chama `rng('default')` antes de sortear as fases, e por isso
todas as simulações usavam o mesmo perfil. A versão Python recebe a semente explicitamente.

## 1.6 Verificação e correção do simulador

O simulador Python foi conferido parâmetro a parâmetro e matriz a matriz contra
`Carro_biod.m` (`03-QA/verificacao/conferir_base.py`). Comparou-se o código, não as séries
temporais das duas implementações.

Em 10/09/2026 foram corrigidas duas divergências:

1. **`Kv`, linha 2** (`DoE_Simulacoes.py`, linha 141): constavam `c3*w`/`c4*w` (amortecimentos)
   onde a base tem `k3*w`/`k4*w`. A divergência foi **introduzida na conversão**; o MATLAB
   sempre esteve correto. O diário de 01/09 afirmava o contrário e foi corrigido no de 10/09.
2. **`m13`** (linha 113): 62,697 kg passou a 32,697 kg. Só esse valor fecha a massa declarada
   do ocupante (~90 kg); a base tinha o valor errado ativo e o certo comentado.

Juntas, as correções mudaram o valor eficaz do assento em cerca de 15 % (+10,8 %, +4,7 % e
+15,2 % em três condições conferidas). Todas as simulações e todos os modelos foram refeitos.
A versão anterior do simulador está em
`02-Scripts/Python/versoes_antigas/DoE_Simulacoes_antes_da_correcao_2026-09-10.py`.

Diferenças deliberadas em relação à base: o passo fixo de 1 ms e o valor de `m13`.
