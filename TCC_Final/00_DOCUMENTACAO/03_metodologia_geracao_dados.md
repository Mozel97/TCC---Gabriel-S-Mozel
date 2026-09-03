# 03 — Metodologia: Plano de Experimentos e Geração de Dados

> Material de base para o capítulo **3. CASO DE ESTUDO** do relatório.
> Implementação: `01_CODIGO/simulacao/DoE_Simulacoes.py`,
> `01_CODIGO/features/gerar_dataset_mfcc.py`.

---

## 3.1 Plano de Experimentos (DoE)

Adota-se um **fatorial completo** de três fatores:

| Fator | Níveis | Valores |
|---|---|---|
| Classe da via (ISO 8608) | 4 | A, B, C, D (*c*n = 1…4) |
| Velocidade do veículo | 6 | 20, 40, 60, 80, 100, 120 km/h |
| Grau de saúde da suspensão | 6 | 100, 90, 80, 70, 60, 50 % |

Total: 4 × 6 × 6 = **144 simulações por campanha**, cada uma de 30 s a 1 kHz
(30 000 amostras × 20 GL). O fatorial completo é viável porque o custo de uma
simulação é baixo (≈2,3 s) e garante balanceamento perfeito das classes — cada
nível de degradação tem exatamente 24 simulações por campanha, o que elimina a
necessidade de reponderação de classes no treinamento.

A ordem dos laços aninhados é **via → velocidade → degradação**, com a degradação
como laço mais interno. Essa ordem não é arbitrária: ela faz com que as 6
simulações consecutivas de um mesmo par (via, velocidade) difiram **somente** no
grau de degradação, o que é explorado na Seção 3.3.

## 3.2 Verificação da conversão MATLAB → Python

O modelo original está em `01_CODIGO/simulacao/DoE_Simulacoes.m` e
`perfilestrada.m`. A conversão para Python foi verificada linha a linha.

### Itens confirmados equivalentes

- Todas as constantes físicas (massas, inércias, geometria, rigidezes,
  amortecimentos, parâmetros do modelo biodinâmico de 13 GL).
- Montagem das submatrizes **K**v, **K**b, **C**v, **C**b, estrutura em blocos e
  termos de acoplamento *K*(8,9) = *K*(9,8) = −*k*9.
- Vetor de gravidade e anulação dos torques de rolagem/arfagem, Equação (2).
- Matriz de excitação dos pneus **K**e e solução do equilíbrio estático.
- Coeficientes e equações de atualização de Newmark, Equações (9)–(12),
  conferidos termo a termo.
- **Mapeamento de graus de liberdade** — ponto de maior risco em uma conversão de
  indexação 1-based (MATLAB) para 0-based (Python) num sistema de 20 GL. Todos
  corretos: chassi `at(1,:)`→`at[0,:]`, assento `at(8,:)`→`at[7,:]`, cabeça
  `at(20,:)`→`at[19,:]`.
- Convenção de curtose: usa-se `scipy.stats.kurtosis(..., fisher=False)`,
  reproduzindo a curtose não-excedente do MATLAB (normal = 3). O padrão do SciPy
  (`fisher=True`) daria curtose excedente (normal = 0) e foi corretamente evitado.

### Divergência identificada — fase do perfil de via

A função `perfilestrada.m` inicia com

```matlab
s = rng;  rng('default');    % ...  phase = 2*pi*rand(nls,2);  ...  rng(s);
```

O comando `rng('default')` **reinicializa o gerador para um estado fixo antes do
sorteio das fases**. Em consequência, embora `DoE_Simulacoes.m` chame
`rng(rng_seed_base + sim_id)` antes de cada simulação, essa semente é descartada:
**todas as 144 simulações do código MATLAB original usam exatamente o mesmo
vetor de fases** *φ*k da Equação (16).

A versão Python (`perfilestrada.py`) foi escrita de modo diferente e deliberado:
recebe a semente como parâmetro e usa um gerador local
(`np.random.default_rng(seed)`), de forma que cada simulação recebe um perfil de
via distinto. É mais realista, porém — como demonstrado a seguir — introduz uma
fonte de variabilidade que mascara o efeito que se deseja medir.

### Anomalia pré-existente (herdada, não introduzida na conversão)

Na linha 2 da submatriz de rigidez **K**v aparecem os coeficientes *c*3 e *c*4
(amortecimento) nas posições onde o padrão da matriz indica *k*3 e *k*4
(rigidez). A inconsistência está **presente de forma idêntica no MATLAB e no
Python**, ou seja, é do modelo original e não da tradução. Como *c*3 e *c*4 são
constantes nominais não afetadas pela degradação (apenas *k*1 e *c*1 variam), o
efeito não enviesa a comparação entre níveis de degradação, mas compromete o
acoplamento de rigidez rolagem/arfagem ↔ heave do eixo traseiro. Registrado para
decisão futura; corrigir exigiria regerar todas as campanhas.

## 3.3 Efeito do sorteio do perfil de via — decisão central de projeto

### Diagnóstico

Nos dados gerados com uma semente diferente por simulação, a correlação entre as
features de janela e o grau de degradação, **isolando o efeito da via**, ficou em
|*r*| < 0,13 — praticamente nula. Isso explica por que todos os modelos de
regressão testados até então estagnavam em *R*² ≈ 0.

A causa: ao comparar duas simulações de mesma via e velocidade, mas graus de
degradação diferentes, comparam-se **duas realizações aleatórias distintas do
perfil de estrada**. A variabilidade entre realizações supera o efeito sutil da
degradação.

### Correção adotada

Introduziu-se o parâmetro opcional `seed_group_size` em `run_doe()`, mantendo o
comportamento padrão (`seed_group_size=1`) **idêntico** ao original para não
invalidar campanhas já geradas. A semente do perfil de via passa a ser

$$\text{road\_seed} = \text{seed\_base} + 1 + \left\lfloor \frac{\text{sim\_id}-1}{\text{seed\_group\_size}} \right\rfloor \tag{19}$$

Com `seed_group_size = 6` (número de níveis de degradação, que é o laço mais
interno), as 6 simulações de cada par (via, velocidade) compartilham o **mesmo
perfil de via**, isolando o efeito da degradação — um delineamento **pareado**,
análogo a medir o mesmo trecho de estrada antes e depois do desgaste.

### Evidência do efeito

Aceleração RMS do assento, via A, 20 km/h, mesmo perfil de estrada:

| deg_pct | 100 % | 90 % | 80 % | 70 % | 60 % | 50 % |
|---|---|---|---|---|---|---|
| RMS assento [m/s²] | 0,1731 | 0,1698 | 0,1652 | 0,1589 | 0,1507 | 0,1408 |

Tendência monotônica e limpa, inexistente nos dados de fase variável. A
correlação dentro de cada velocidade subiu de |*r*| < 0,13 para até |*r*| ≈ 0,31
nas features de amplitude — e, ao agregar a simulação inteira, para |*r*| ≈ 0,88
(ver `04_metodologia_features.md`).

> Curiosamente, a correção **reaproxima** o comportamento efetivo do código MATLAB
> original, no qual todas as simulações compartilhavam as mesmas fases. O que era
> um efeito colateral não documentado no MATLAB revelou-se um delineamento
> experimental adequado ao problema.

## 3.4 Campanhas de dados geradas

| Campanha | Pasta | Sementes | Sims | `seed_group_size` | Dados brutos | Uso |
|---|---|---|---|---|---|---|
| **A** — fase variável | `02_DADOS/brutos/campanha_A_fase_variavel/` | 10, 15, 20, …, 60 (11) | 1584 | 1 | `.npz` (23 GB) | Estágio 1 (via); teste de generalização independente |
| **B** — fase fixa por grupo | `02_DADOS/brutos/campanha_B_fase_fixa/` | 700 | 144 | 6 | `.npz` (2,1 GB) | Validação da correção; classificador Ridge de degradação |
| **C** — MFCC | `02_DADOS/processados/features_mfcc/` | 1000…3900 (30) | 4320 | 6 | apenas CSV | Modelo final PINN |
| **D** — MFCC 5 pp, quadro 5 s | `…/campanha_D_mfcc_5pp/` | 5000…7900 (30) | 7920 | 11 | apenas CSV | Estudo de resolução |
| **E** — MFCC 5 pp, quadro 10 s | `…/campanha_E_mfcc_5pp_quadro10s/` | 5000…7900 (30) | 7920 | 11 | apenas CSV | Estudo de comprimento de quadro |
| **F** — MFCC 5 pp, quadro 15 s | `…/campanha_F_mfcc_5pp_quadro15s/` | 5000…7900 (30) | 7920 | 11 | apenas CSV | Idem |

**Campanhas C e D não armazenam `.npz`.** Os MFCCs são extraídos durante a simulação e
apenas as features agregadas são gravadas. Armazenar as séries temporais das 30
rodadas exigiria ≈63 GB sem benefício, já que o pipeline consome somente os
coeficientes cepstrais. O custo dessa escolha é que reprocessar a Campanha C com
outra parametrização de features exige re-simular (≈2,5 h com 4 processos
paralelos) — decisão consciente, documentada em `07_replicacao.md`.

## 3.5 Custo computacional

| Etapa | Tempo | Observação |
|---|---|---|
| 1 simulação (30 s, 20 GL, 30 000 passos) | ≈2,3 s | CPU, 1 núcleo |
| 1 campanha (144 sims) com gravação de `.npz` | ≈5,8 min | I/O de compressão domina |
| 1 campanha com extração de MFCC, sem `.npz` | ≈4,7 min | |
| Campanha C completa (30 rodadas) | ≈35 min | 4 processos paralelos, `OMP_NUM_THREADS=1` |

Fixar `OMP_NUM_THREADS=1` por processo é importante: as matrizes são pequenas
(20 × 20) e a paralelização interna do BLAS gera contenção, prejudicando o
paralelismo entre processos.

## 3.6 Protocolo de divisão treino/validação/teste

Dois protocolos foram usados, conforme a tarefa:

**(a) Divisão por simulação, estratificada por (via × degradação)** — usada nos
pipelines de via e no classificador Ridge. Para cada um dos 24 grupos
(4 vias × 6 degradações), com 6 simulações (uma por velocidade): 4 para treino,
1 para validação, 1 para teste. Resultado: 96/24/24 simulações. Garante que todas
as classes apareçam nos três conjuntos e que nenhuma simulação seja compartilhada
(sem vazamento entre janelas da mesma série temporal).

**(b) Divisão por campanha (semente)** — usada no modelo final PINN. Das 30
rodadas: 18 para treino, 6 para validação, 6 para teste (60/20/20). Validação e
teste usam **perfis de via que o modelo nunca viu**, o que constitui um teste de
generalização mais rigoroso que (a), pois exclui qualquer possibilidade de o
modelo se apoiar em características da realização específica da estrada.

O protocolo (b) é o recomendado para replicações e para reportar no TCC.
