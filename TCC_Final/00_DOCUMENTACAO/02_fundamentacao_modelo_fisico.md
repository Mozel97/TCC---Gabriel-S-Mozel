# 02 — Fundamentação: Modelo Físico, Integração Numérica e Perfil de Via

> Material de base para o capítulo **2. FUNDAMENTAÇÃO** do relatório.
> Equações numeradas de (1) a (18), prontas para transcrição.
> Implementação: `01_CODIGO/simulacao/DoE_Simulacoes.py` e `perfilestrada.py`.

---

## 2.1 Modelo dinâmico de 20 graus de liberdade

Adota-se o modelo biodinâmico veicular de Fedatto (2019), que acopla um modelo
*full car* de 7 GL a um modelo de corpo humano sentado de 13 GL, totalizando 20 GL.
A hipótese fundamental é de **linearidade**: pequenos deslocamentos em torno da
posição de equilíbrio estático, permitindo matrizes de massa, rigidez e
amortecimento constantes.

A equação de movimento do sistema é

$$\mathbf{M}\,\ddot{\mathbf{u}}(t) + \mathbf{C}\,\dot{\mathbf{u}}(t) + \mathbf{K}\,\mathbf{u}(t) = \mathbf{F}(t) \tag{1}$$

sendo **M**, **C** e **K** as matrizes de massa, amortecimento e rigidez
(20 × 20), **u**(*t*) o vetor de deslocamentos generalizados (m) e **F**(*t*) o
vetor de forças externas (N).

### Ordenação dos graus de liberdade

| Índice | GL | Descrição | Massa/Inércia |
|---|---|---|---|
| 1 | *z*c | Deslocamento vertical do chassi (heave) | *m*c = 2160 kg |
| 2 | *φ* | Rolagem (roll) | *I*x = 946 kg·m² |
| 3 | *θ* | Arfagem (pitch) | *I*y = 4140 kg·m² |
| 4–7 | *z*1…*z*4 | Massas não suspensas (DE, TE, DD, TD) | 85 / 60 / 85 / 60 kg |
| 8 | *z*a | Assento | *m*a = 25 kg |
| 9–20 | — | Corpo humano (12 GL: pelve, abdômen, tórax, cabeça, etc.) | 0,454–62,697 kg |

O GL 8 (assento) é o ponto de medição do **acelerômetro do ocupante/celular**, e o
GL 1 (chassi) o do **acelerômetro do veículo**. O GL 20 corresponde à cabeça e é
usado apenas como saída de conforto, **não** como entrada dos modelos, por não ser
mensurável em campo.

### Parâmetros nominais

| Grandeza | Símbolo | Valor | Unidade |
|---|---|---|---|
| Massa suspensa | *m*c | 2160 | kg |
| Massa do assento | *m*a | 25 | kg |
| Massas não suspensas | *m*1…*m*4 | 85 / 60 / 85 / 60 | kg |
| Distância CG–eixo dianteiro | *a* | 1,524 | m |
| Distância CG–eixo traseiro | *b* | 1,156 | m |
| Bitola | *l* | 1,450 | m |
| Posição do assento (x, y) | *x*a, *y*a | 0,234 / 0,375 | m |
| Rigidez da suspensão DE (nominal) | *k*1,nom | 87 500 | N/m |
| Rigidez das demais suspensões | *k*2, *k*3, *k*4 | 51 000 / 87 500 / 51 000 | N/m |
| Rigidez do assento | *k*a | 105 000 | N/m |
| Rigidez dos pneus | *k*t1…*k*t4 | 200 000 | N/m |
| Amortecimento DE (nominal) | *c*1,nom | 1937,5 | N·s/m |
| Amortecimento do assento | *c*a | 50 | N·s/m |
| Amortecimento dos pneus | *c*t1…*c*t4 | 0 | N·s/m |

A montagem completa das submatrizes **K**v (veículo, 8 × 8), **K**b (corpo
humano, 12 × 12) e análogas de amortecimento está em `build_matrices()`. O
acoplamento entre assento e corpo é feito pelos termos fora da diagonal
*K*(8,9) = *K*(9,8) = −*k*9.

### Condição inicial: equilíbrio estático

O vetor de força gravitacional é

$$\mathbf{F}_g = -g\,[\,m_c,\;0,\;0,\;m_1,\;m_2,\;m_3,\;m_4,\;m_a,\;m_9,\;\dots,\;m_{20}\,]^{\mathsf T} \tag{2}$$

com os termos de rolagem e arfagem nulos (torques gravitacionais nulos na posição
de referência). O deslocamento inicial resolve o equilíbrio estático:

$$\mathbf{u}(0) = \mathbf{K}^{-1}\mathbf{F}_g \tag{3}$$

e a aceleração inicial decorre de (1) com **u̇**(0) = **0**:

$$\ddot{\mathbf{u}}(0) = \mathbf{M}^{-1}\left[\mathbf{F}(0) - \mathbf{C}\,\dot{\mathbf{u}}(0) - \mathbf{K}\,\mathbf{u}(0)\right] \tag{4}$$

### Excitação pelos pneus

A via entra no sistema pelos quatro contatos pneu–solo:

$$\mathbf{F}(t) = \mathbf{F}_g + \mathbf{K}_e\,\mathbf{U}_b(t) + \mathbf{C}_e\,\dot{\mathbf{U}}_b(t) \tag{5}$$

sendo **U**b(*t*) ∈ ℝ⁴ os deslocamentos verticais impostos aos quatro pneus e
**K**e ∈ ℝ²⁰ˣ⁴ a matriz de acoplamento, com **K**e(3+*i*, *i*) = *k*t*i*. Como
neste trabalho *c*t*i* = 0, o termo **C**e**U̇**b é identicamente nulo.

---

## 2.2 Modelagem da degradação

A degradação é modelada como perda **proporcional e simultânea** de rigidez e
amortecimento da suspensão dianteira esquerda, parametrizada pelo fator de saúde
*d* = deg_pct/100 ∈ [0,5; 1,0]:

$$k_1 = d \cdot k_{1,\text{nom}} \qquad\text{e}\qquad c_1 = d \cdot c_{1,\text{nom}} \tag{6}$$

Essa escolha tem consequência analítica importante, que é a base física de todo o
trabalho. Aproximando o modo de corpo por um sistema de 1 GL equivalente, a
frequência natural não amortecida é

$$\omega_n = \sqrt{\frac{k_1}{m}} = \sqrt{\frac{d\,k_{1,\text{nom}}}{m}} = \sqrt{d}\;\omega_{n,\text{nom}} \tag{7}$$

e a razão de amortecimento é

$$\zeta = \frac{c_1}{2\sqrt{k_1 m}} = \frac{d\,c_{1,\text{nom}}}{2\sqrt{d\,k_{1,\text{nom}}\,m}} = \sqrt{d}\;\zeta_{\text{nom}} \tag{8}$$

**Ambas escalam com √*d***. Portanto, degradar a suspensão produz dois efeitos
espectrais acoplados e previsíveis:

1. **Deslocamento** do pico de ressonância para frequências mais baixas — de
   ≈1,5 Hz em *d* = 1,0 para ≈1,5·√0,5 ≈ 1,06 Hz em *d* = 0,5;
2. **Estreitamento e elevação** do pico, pela queda de *ζ* (menor amortecimento
   ⇒ maior fator de qualidade *Q* = 1/2*ζ*).

> **Consequência metodológica.** O efeito da degradação é **espectral** — desloca
> e afina uma ressonância. Descritores puramente estatísticos no domínio do tempo
> (RMS, curtose, fator de crista) não representam a *forma* do espectro e, por
> isso, são pouco sensíveis a ele. Essa previsão teórica é confirmada
> experimentalmente em `04_metodologia_features.md` e é a justificativa para a
> adoção de MFCC.

---

## 2.3 Integração numérica — método de Newmark-β

A resposta é obtida por integração direta pelo método de Newmark, com aceleração
média constante. Adotam-se os parâmetros clássicos *α* = 0,25 e *β* = 0,5, que
tornam o esquema **incondicionalmente estável** e de segunda ordem.

A matriz de rigidez efetiva, constante ao longo da simulação, é

$$\mathbf{K}_{\text{ef}} = \frac{1}{\alpha\,\Delta t^{2}}\mathbf{M} + \frac{\beta}{\alpha\,\Delta t}\mathbf{C} + \mathbf{K} \tag{9}$$

e o deslocamento no passo *i*+1 resolve

$$\mathbf{K}_{\text{ef}}\,\mathbf{u}_{i+1} = \mathbf{F}_{i+1}
+ \mathbf{M}\!\left[\frac{\mathbf{u}_i}{\alpha\Delta t^{2}} + \frac{\dot{\mathbf{u}}_i}{\alpha\Delta t} + \left(\frac{1}{2\alpha}-1\right)\ddot{\mathbf{u}}_i\right]
+ \mathbf{C}\!\left[\frac{\beta\,\mathbf{u}_i}{\alpha\Delta t} + \left(\frac{\beta}{\alpha}-1\right)\dot{\mathbf{u}}_i + \left(\frac{\beta}{\alpha}-2\right)\frac{\Delta t}{2}\ddot{\mathbf{u}}_i\right] \tag{10}$$

Aceleração e velocidade são então atualizadas por

$$\ddot{\mathbf{u}}_{i+1} = \frac{1}{\alpha\Delta t^{2}}\left(\mathbf{u}_{i+1}-\mathbf{u}_i\right) - \frac{1}{\alpha\Delta t}\dot{\mathbf{u}}_i - \left(\frac{1}{2\alpha}-1\right)\ddot{\mathbf{u}}_i \tag{11}$$

$$\dot{\mathbf{u}}_{i+1} = \dot{\mathbf{u}}_i + (1-\beta)\,\Delta t\,\ddot{\mathbf{u}}_i + \beta\,\Delta t\,\ddot{\mathbf{u}}_{i+1} \tag{12}$$

Como **K**ef é constante, sua inversa é calculada **uma única vez** por simulação,
reduzindo cada passo a um produto matriz-vetor.

### Parâmetros de discretização

| Parâmetro | Símbolo | Valor |
|---|---|---|
| Duração da simulação | *T* | 30 s |
| Passo de tempo | Δ*t* | 0,001 s |
| Frequência de amostragem | *f*s | 1000 Hz |
| Número de pontos | *n* | 30 000 |
| Newmark | *α*, *β* | 0,25 / 0,50 |

A frequência de amostragem de 1 kHz é muito superior à banda de interesse da
dinâmica veicular (< 50 Hz), o que garante representação adequada dos modos de
corpo (≈1,5 Hz) e de roda (≈10–12 Hz).

---

## 2.4 Perfil de via segundo a ISO 8608

### Densidade espectral de potência

A norma ISO 8608 descreve a irregularidade longitudinal por sua densidade
espectral de potência (PSD) de deslocamento em função da frequência espacial *n*
(ciclos/m):

$$G_d(n) = G_d(n_0)\left(\frac{n}{n_0}\right)^{-w} \tag{13}$$

com *n*₀ = 0,1 ciclo/m e expoente *w* = 2,0. A classe da via é definida pelo valor
de referência *G*d(*n*₀), que neste trabalho segue a progressão geométrica

$$G_d(n_0) = 4^{(c_n+1)} \times 10^{-6}\ \ [\text{m}^3] \tag{14}$$

sendo *c*n = 1, 2, 3, 4 para as classes A, B, C e D.

| Classe | *c*n | *G*d(*n*₀) [m³] | Qualidade |
|---|---|---|---|
| A | 1 | 16 × 10⁻⁶ | Muito boa |
| B | 2 | 64 × 10⁻⁶ | Boa |
| C | 3 | 256 × 10⁻⁶ | Média |
| D | 4 | 1024 × 10⁻⁶ | Ruim |

Cada classe tem PSD **4 vezes maior** que a anterior, o que corresponde a um fator
2 em amplitude RMS — comportamento verificado nos dados gerados
(`04_metodologia_features.md`, Tabela de separabilidade).

### Conversão espaço → tempo

Um veículo a velocidade constante *V* converte frequência espacial em temporal por
*f* = *V·n*, e a PSD temporal fica

$$G(\omega) = \frac{G_d(n)}{2\pi V},\qquad n = \frac{\omega}{2\pi V} \tag{15}$$

### Síntese por soma de senoides

O perfil no tempo é sintetizado somando *N*ls = 500 componentes espectrais de fase
aleatória:

$$u_b(t) = \sum_{k=1}^{N_{ls}} \sqrt{2\,G(\omega_k)\,\Delta\omega}\;\sin\!\left(\omega_k t + \varphi_k\right),\qquad \varphi_k \sim \mathcal{U}(0,\,2\pi) \tag{16}$$

com *ω*k distribuídas uniformemente entre *ω*min = 2π*V n*min e
*ω*max = 2π*V n*max, sendo *n*min = 0,01 e *n*max = 2,5 ciclos/m.

### Correlação entre trilhas e defasagem entre eixos

As trilhas esquerda e direita são parcialmente correlacionadas por uma função de
coerência com frequência de corte *c*tf = 0,2 m⁻¹:

$$\gamma(f) = \frac{c_{tf}^{2}}{c_{tf}^{2} + (f/V)^{2}} \tag{17}$$

A trilha direita é composta por uma parcela correlacionada (fase idêntica à
esquerda) e uma independente. O eixo traseiro percorre o mesmo perfil do dianteiro
com atraso puro

$$t_{\text{def}} = \frac{a+b}{V} \tag{18}$$

implementado por deslocamento de índice no vetor de tempo estendido.

---

## 2.5 Grandezas de saída

De cada simulação extraem-se as séries temporais completas dos 20 GL
(deslocamento, velocidade e aceleração). Para o pipeline de diagnóstico usam-se
apenas:

| Sinal | GL | Disponível em campo? |
|---|---|---|
| Aceleração do chassi *ẍ*c | 1 | Sim — sensor do ESC |
| Aceleração do assento *ẍ*a | 8 | Sim — celular do ocupante |
| Aceleração da cabeça | 20 | **Não** — usado apenas como saída de conforto |

---

## 2.6 Fontes de aleatoriedade e ausência de ruído de medição

Verificação realizada no código (`grep` por `rand`, `randn`, `noise` em todos os
fontes, MATLAB e Python): a **única** fonte estocástica do modelo são as fases
*φ*k da Equação (16). A cadeia é inteiramente determinística a partir delas:
integração de Newmark, extração de features e cálculo de métricas.

Em consequência:

- O sinal **parece** ruidoso porque a excitação da via é um processo aleatório de
  banda larga — mas isso é o **sinal físico da estrada**, não ruído de
  instrumentação.
- Não há ruído de sensor, quantização de conversor A/D, deriva térmica, offset de
  montagem nem ressonância de fixação.
- A variabilidade observada entre janelas curtas de um mesmo ensaio é a
  **variância amostral do processo estocástico**, e por isso diminui ao integrar
  janelas mais longas (efeito explorado em `04_metodologia_features.md`).

**Implicação para a leitura dos resultados:** os desempenhos reportados
constituem um limite superior otimista frente a hardware real. A inclusão de
ruído sintético é a primeira recomendação de trabalho futuro (`07_replicacao.md`).
